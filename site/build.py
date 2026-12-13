#!/usr/bin/env python3
"""Build the static guide site into site/_out.

Works locally (python site/build.py) and in GitHub Actions.
Only requires the `markdown` package.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

import markdown
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "_out"

REPO = "https://github.com/rahimira2/ethereum-smart-contract-guide"

LANGS = [
    {
        "code": "en",
        "native": "English",
        "dir": "ltr",
        "title": "Reading Ethereum Smart Contracts",
        "subtitle": "A complete practical guide",
        "toc": "On this page",
        "source": ROOT / "docs" / "en" / "reading-ethereum-smart-contracts.md",
        "read": "Read the guide",
    },
    {
        "code": "fa",
        "native": "فارسی",
        "dir": "rtl",
        "title": "خواندن قراردادهای هوشمند اتریوم",
        "subtitle": "راهنمای کامل کاربردی",
        "toc": "در این صفحه",
        "source": ROOT / "docs" / "fa" / "reading-ethereum-smart-contracts.md",
        "read": "مطالعه راهنما",
    },
    {
        "code": "zh",
        "native": "中文",
        "dir": "ltr",
        "title": "阅读以太坊智能合约",
        "subtitle": "完整实用指南",
        "toc": "本页内容",
        "source": ROOT / "docs" / "zh" / "reading-ethereum-smart-contracts.md",
        "read": "阅读指南",
    },
]

TOC_HEADING = re.compile(r"## (Table of contents|فهرست مطالب|目录)\n.*?\n---\n", re.S)

PAGE = """<!doctype html>
<html lang="{lang}" dir="{dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{title} — {subtitle}">
<title>{title}</title>
<link rel="stylesheet" href="../assets/style.css">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📖</text></svg>">
</head>
<body>
<header class="topbar">
  <a class="brand" href="../index.html"><span class="brand-mark">◇</span> ethereum-smart-contract-guide</a>
  <nav class="langs">{lang_links}</nav>
  <button class="theme" id="theme" type="button" title="Toggle theme">◐</button>
</header>
<main class="layout">
  <article class="content">
    <h1>{title}</h1>
    <p class="lead">{subtitle}</p>
    {body}
  </article>
  <aside class="toc">
    <p class="toc-title">{toc}</p>
    {toc_html}
    <div class="toc-links">
      <a href="{repo}" rel="noopener">GitHub ↗</a>
      <a href="../pdf/{lang}.pdf">PDF ↓</a>
      <a href="../diagrams/layers.svg">Diagrams ↗</a>
    </div>
  </aside>
</main>
<footer>
  <span>MIT · <a href="{repo}" rel="noopener">source</a></span>
  <span>{lang_name} · <a href="../index.html">all languages</a></span>
</footer>
<script>
(function () {{
  var root = document.documentElement;
  var saved = localStorage.getItem("theme");
  if (saved) root.setAttribute("data-theme", saved);
  document.getElementById("theme").addEventListener("click", function () {{
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    localStorage.setItem("theme", next);
  }});
}})();
</script>
</body>
</html>
"""

INDEX = """<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reading Ethereum Smart Contracts — multilingual guide</title>
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📖</text></svg>">
</head>
<body class="landing">
<header class="topbar">
  <a class="brand" href="index.html"><span class="brand-mark">◇</span> ethereum-smart-contract-guide</a>
  <button class="theme" id="theme" type="button" title="Toggle theme">◐</button>
</header>
<main class="hero">
  <p class="kicker">Multilingual guide · 3 languages · MIT</p>
  <h1>Reading Ethereum<br>smart contracts</h1>
  <p class="hero-lead">Source code, ABI, bytecode and raw storage — learn to read the chain instead of trusting a website.</p>
  <div class="cards">{cards}</div>
  <div class="hero-links">
    <a class="button" href="{repo}" rel="noopener">Repository ↗</a>
    <a class="button ghost" href="diagrams/layers.svg">Architecture diagram ↗</a>
  </div>
  <section class="facts">
    <div><span>4</span><p>layers of reading</p></div>
    <div><span>10</span><p>step checklist</p></div>
    <div><span>3</span><p>languages</p></div>
    <div><span>4</span><p>runnable examples</p></div>
  </section>
</main>
<footer>
  <span>MIT · <a href="{repo}" rel="noopener">source</a></span>
  <span>Built with Python-Markdown · deployed on GitHub Pages</span>
</footer>
<script>
(function () {{
  var root = document.documentElement;
  var saved = localStorage.getItem("theme");
  if (saved) root.setAttribute("data-theme", saved);
  document.getElementById("theme").addEventListener("click", function () {{
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    localStorage.setItem("theme", next);
  }});
}})();
</script>
</body>
</html>
"""

CARD = """<a class="card" href="{code}/index.html" lang="{code}" dir="{dir}">
  <span class="card-lang">{native}</span>
  <span class="card-title">{title}</span>
  <span class="card-sub">{subtitle}</span>
  <span class="card-cta">{read} →</span>
</a>"""


def render_article(source: Path) -> tuple[str, str]:
    text = source.read_text(encoding="utf-8")
    # The markdown lives in docs/<lang>/, the site page lives in <lang>/.
    text = text.replace("../../diagrams/", "../diagrams/")
    text = TOC_HEADING.sub("", text, count=1)
    text = re.sub(r"^# .*\n+", "", text, count=1)

    md = markdown.Markdown(
        extensions=[
            "extra",
            "toc",
            "sane_lists",
            "attr_list",
            "md_in_html",
            "admonition",
        ],
        extension_configs={
            "toc": {
                "toc_depth": "2-3",
                "slugify": slugify_unicode,
                "permalink": False,
            }
        },
    )
    body = md.convert(text)
    # Drop empty anchors produced by separators.
    return body, md.toc


def lang_links(current: str) -> str:
    parts = []
    for lang in LANGS:
        cls = ' class="active"' if lang["code"] == current else ""
        parts.append(
            f'<a href="../{lang["code"]}/index.html"{cls}>{lang["native"]}</a>'
        )
    return "".join(parts)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "assets").mkdir()
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    shutil.copy2(ROOT / "site" / "style.css", OUT / "assets" / "style.css")

    has_pdf = (ROOT / "pdf").exists() and any((ROOT / "pdf").glob("*.pdf"))
    if (ROOT / "pdf").exists():
        shutil.copytree(ROOT / "pdf", OUT / "pdf")
    if not has_pdf:
        # Placeholder so the sidebar link never 404s.
        (OUT / "pdf").mkdir(exist_ok=True)
        for lang in LANGS:
            (OUT / "pdf" / f"{lang['code']}.pdf").write_bytes(b"")

    if (ROOT / "diagrams").exists():
        shutil.copytree(
            ROOT / "diagrams",
            OUT / "diagrams",
            ignore=shutil.ignore_patterns("README.md"),
        )

    for lang in LANGS:
        body, toc_html = render_article(lang["source"])
        page = PAGE.format(
            lang=lang["code"],
            dir=lang["dir"],
            lang_name=lang["native"],
            title=lang["title"],
            subtitle=lang["subtitle"],
            toc=lang["toc"],
            body=body,
            toc_html=toc_html,
            lang_links=lang_links(lang["code"]),
            repo=REPO,
        )
        folder = OUT / lang["code"]
        folder.mkdir()
        (folder / "index.html").write_text(page, encoding="utf-8")
        print(f"built {lang['code']}/index.html")

    cards = "".join(
        CARD.format(
            code=lang["code"],
            dir=lang["dir"],
            native=lang["native"],
            title=lang["title"],
            subtitle=lang["subtitle"],
            read=lang["read"],
        )
        for lang in LANGS
    )
    (OUT / "index.html").write_text(
        INDEX.format(cards=cards, repo=REPO), encoding="utf-8"
    )
    print("built index.html")


if __name__ == "__main__":
    main()
