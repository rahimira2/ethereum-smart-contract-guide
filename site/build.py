#!/usr/bin/env python3
"""Build the static guide site into site/_out.

Works locally (python site/build.py) and in GitHub Actions.
Only requires the `markdown` package.
"""
from __future__ import annotations

import hashlib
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
        "toc": "On this page",
        "read": "Read the guide",
        "all_langs": "all languages",
        "chapters": "Chapters",
        "diagrams": "Diagrams",
    },
    {
        "code": "fa",
        "native": "فارسی",
        "dir": "rtl",
        "toc": "در این صفحه",
        "read": "مطالعه راهنما",
        "all_langs": "همه زبان‌ها",
        "chapters": "فصل‌ها",
        "diagrams": "دیاگرام‌ها",
    },
    {
        "code": "zh",
        "native": "中文",
        "dir": "ltr",
        "toc": "本页内容",
        "read": "阅读指南",
        "all_langs": "所有语言",
        "chapters": "章节",
        "diagrams": "图解",
    },
]

CHAPTERS = [
    {
        "slug": "index.html",
        "source": "reading-ethereum-smart-contracts.md",
        "labels": {
            "en": {
                "nav": "Reading guide",
                "title": "Reading Ethereum Smart Contracts",
                "subtitle": "A complete practical guide — source, ABI, bytecode and storage",
            },
            "fa": {
                "nav": "راهنمای خواندن",
                "title": "خواندن قراردادهای هوشمند اتریوم",
                "subtitle": "راهنمای کامل کاربردی — سورس، ABI، بایت‌کد و storage",
            },
            "zh": {
                "nav": "阅读指南",
                "title": "阅读以太坊智能合约",
                "subtitle": "完整实用指南 — 源代码、ABI、字节码与存储",
            },
        },
    },
    {
        "slug": "standard-contracts.html",
        "source": "standard-contracts.md",
        "labels": {
            "en": {
                "nav": "Standard contracts",
                "title": "Ethereum's Standard Contracts",
                "subtitle": "ERC-20, NFTs, vaults, DEXs, lending and Safe — a field guide",
            },
            "fa": {
                "nav": "قراردادهای استاندارد",
                "title": "قراردادهای استاندارد اتریوم",
                "subtitle": "ERC-20، NFT، Vault، صرافی، وام‌دهی و Safe — یک راهنمای میدانی",
            },
            "zh": {
                "nav": "标准合约",
                "title": "以太坊标准合约",
                "subtitle": "ERC-20、NFT、金库、交易所、借贷与 Safe — 实战手册",
            },
        },
    },
]

TOC_HEADING = re.compile(r"## (Table of contents|فهرست مطالب|目录)\n.*?\n---\n", re.S)

PAGE = """<!doctype html>
<html lang="{lang}" dir="{dir}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{title} — {subtitle}">
<title>{title} · ethereum-smart-contract-guide</title>
<link rel="stylesheet" href="../assets/style.css?v={cssv}">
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
    <nav class="chapters">{chapter_links}<a class="chapter-pdf" href="../pdf/{lang}.pdf">PDF ↓</a></nav>
    <h1>{title}</h1>
    <p class="lead">{subtitle}</p>
    {body}
  </article>
  <aside class="toc" aria-label="{toc}">
    <div class="toc-scroll">
      <p class="toc-title">{toc}</p>
      {toc_html}
    </div>
  </aside>
</main>
<footer>
  <span>MIT · <a href="{repo}" rel="noopener">GitHub ↗</a> · <a href="../pdf/{lang}.pdf">PDF ↓</a> · <a href="../diagrams/">{diagrams} ↗</a></span>
  <span>{lang_name} · <a href="../index.html">{all_langs}</a></span>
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
<script>
(function () {{
  var box = document.querySelector(".toc-scroll");
  if (!box) return;
  var toc = box.parentNode;
  var links = [].slice.call(box.querySelectorAll('a[href^="#"]'));
  var heads = [].slice.call(document.querySelectorAll(".content h2[id], .content h3[id]"));
  if (!links.length || !heads.length) return;
  var byHash = {{}};
  links.forEach(function (a) {{ byHash[a.getAttribute("href")] = a; }});
  var active = null;
  function clampScroll() {{
    toc.classList.toggle(
      "is-scrollable",
      box.scrollHeight > box.clientHeight + 4
    );
    toc.classList.toggle(
      "at-bottom",
      box.scrollTop + box.clientHeight >= box.scrollHeight - 4
    );
  }}
  function spy() {{
    var current = heads[0];
    for (var i = 0; i < heads.length; i++) {{
      if (heads[i].getBoundingClientRect().top <= 116) current = heads[i];
    }}
    var link = byHash["#" + current.id];
    if (link && link !== active) {{
      if (active) active.classList.remove("active");
      link.classList.add("active");
      active = link;
      var top =
        link.getBoundingClientRect().top -
        box.getBoundingClientRect().top +
        box.scrollTop;
      var smooth = window.matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "auto"
        : "smooth";
      box.scrollTo({{ top: Math.max(0, top - box.clientHeight / 2), behavior: smooth }});
    }}
    clampScroll();
  }}
  box.addEventListener("scroll", clampScroll, {{ passive: true }});
  window.addEventListener("scroll", spy, {{ passive: true }});
  window.addEventListener("resize", spy);
  spy();
}})();
</script>
</body>
</html>
"""

PRINT = """<!doctype html>
<html lang="{lang}" dir="{dir}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<link rel="stylesheet" href="../assets/style.css">
</head>
<body class="print-book">
{chapters}
</body>
</html>
"""

INDEX = """<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reading Ethereum Smart Contracts — multilingual guide</title>
<link rel="stylesheet" href="assets/style.css?v={cssv}">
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
  <p class="hero-lead">Source code, ABI, bytecode and raw storage — plus a field guide to the standard contracts everyone builds on. Read the chain instead of trusting a website.</p>
  <div class="cards">{cards}</div>
  <div class="hero-links">
    <a class="button" href="{repo}" rel="noopener">Repository ↗</a>
    <a class="button ghost" href="diagrams/layers.svg">Architecture diagram ↗</a>
    <a class="button ghost" href="pdf/en.pdf">PDF ↓</a>
  </div>
  <section class="facts">
    <div><span>2</span><p>chapters</p></div>
    <div><span>11</span><p>standard contracts</p></div>
    <div><span>3</span><p>languages</p></div>
    <div><span>4</span><p>architecture diagrams</p></div>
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

CARD = """<div class="card">
  <span class="card-lang">{native}</span>
  <span class="card-title">{title}</span>
  <span class="card-sub">{subtitle}</span>
  <div class="card-links">
    <a href="{code}/index.html">{nav_reading} →</a>
    <a href="{code}/standard-contracts.html">{nav_standards} →</a>
  </div>
</div>"""

DIAGRAM_ITEM = """<figure class="diagram">
  <img src="{file}" alt="{alt}">
  <figcaption><strong>{title}</strong> — {caption}</figcaption>
</figure>"""

DIAGRAMS_PAGE = """<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Architecture diagrams · ethereum-smart-contract-guide</title>
<link rel="stylesheet" href="../assets/style.css?v={cssv}">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📖</text></svg>">
</head>
<body>
<header class="topbar">
  <a class="brand" href="../index.html"><span class="brand-mark">◇</span> ethereum-smart-contract-guide</a>
  <nav class="langs"><a href="../en/index.html">English</a><a href="../fa/index.html">فارسی</a><a href="../zh/index.html">中文</a></nav>
  <button class="theme" id="theme" type="button" title="Toggle theme">◐</button>
</header>
<main class="layout single">
  <article class="content">
    <h1>Architecture diagrams</h1>
    <p class="lead">Four hand-written SVGs. They work on GitHub, on the site and in the PDF.</p>
    {items}
    <p><a href="{repo}/tree/main/diagrams" rel="noopener">Source SVGs on GitHub ↗</a></p>
  </article>
</main>
<footer>
  <span>MIT · <a href="{repo}" rel="noopener">source</a></span>
  <span><a href="../index.html">all languages</a></span>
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

DIAGRAMS = [
    (
        "layers.svg",
        "Four layers of reading a contract: source code, ABI and calls, bytecode, state and logs",
        "The four reading layers",
        "when to use source, ABI, bytecode or raw state.",
    ),
    (
        "proxy.svg",
        "Proxy delegates execution to an implementation while storage stays at the proxy address",
        "Proxy architecture",
        "delegatecall, implementation slots and where state actually lives.",
    ),
    (
        "storage.svg",
        "Solidity storage slots, packing and keccak-derived mapping keys",
        "Storage layout",
        "slots, packing and how mapping keys are derived.",
    ),
    (
        "call-flow.svg",
        "eth_call reads without changing state; transactions change state permanently",
        "eth_call vs a transaction",
        "simulation, gas, block context and finality.",
    ),
]


def make_markdown() -> markdown.Markdown:
    return markdown.Markdown(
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
                "toc_depth": "2",
                "slugify": slugify_unicode,
                "permalink": False,
            }
        },
    )


def prepare(source: Path, *, keep_h1: bool = False) -> str:
    text = source.read_text(encoding="utf-8")
    # The markdown lives in docs/<lang>/, the site page lives in <lang>/.
    text = text.replace("../../diagrams/", "../diagrams/")
    # Examples are code, not site pages — send readers to the repository.
    text = text.replace("../../examples/", f"{REPO}/tree/main/examples/")
    # Chapter cross-links: .md on GitHub, .html on the site.
    text = text.replace("](standard-contracts.md)", "](standard-contracts.html)")
    text = text.replace("](reading-ethereum-smart-contracts.md)", "](index.html)")
    text = TOC_HEADING.sub("", text, count=1)
    if not keep_h1:
        text = re.sub(r"^# .*\n+", "", text, count=1)
    return text


def render_article(source: Path) -> tuple[str, str]:
    md = make_markdown()
    body = md.convert(prepare(source))
    return body, md.toc


def render_print(source: Path) -> str:
    md = make_markdown()
    return md.convert(prepare(source, keep_h1=True))


def lang_links(current: str) -> str:
    parts = []
    for lang in LANGS:
        cls = ' class="active"' if lang["code"] == current else ""
        parts.append(f'<a href="../{lang["code"]}/index.html"{cls}>{lang["native"]}</a>')
    return "".join(parts)


def chapter_links(current: str, lang_code: str) -> str:
    parts = []
    for chapter in CHAPTERS:
        cls = ' class="active"' if chapter["slug"] == current else ""
        label = chapter["labels"][lang_code]["nav"]
        parts.append(f'<a href="{chapter["slug"]}"{cls}>{label}</a>')
    return "".join(parts)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    (OUT / "assets").mkdir()
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    shutil.copy2(ROOT / "site" / "style.css", OUT / "assets" / "style.css")
    cssv = hashlib.sha256((ROOT / "site" / "style.css").read_bytes()).hexdigest()[:8]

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
        items = "".join(
            DIAGRAM_ITEM.format(file=file, alt=alt, title=title, caption=caption)
            for file, alt, title, caption in DIAGRAMS
        )
        (OUT / "diagrams" / "index.html").write_text(
            DIAGRAMS_PAGE.format(items=items, repo=REPO, cssv=cssv), encoding="utf-8"
        )

    for lang in LANGS:
        folder = OUT / lang["code"]
        folder.mkdir()
        print_chapters = []

        for chapter in CHAPTERS:
            meta = chapter["labels"][lang["code"]]
            source = ROOT / "docs" / lang["code"] / chapter["source"]
            body, toc_html = render_article(source)
            page = PAGE.format(
                lang=lang["code"],
                dir=lang["dir"],
                lang_name=lang["native"],
                title=meta["title"],
                subtitle=meta["subtitle"],
                toc=lang["toc"],
                body=body,
                toc_html=toc_html,
                lang_links=lang_links(lang["code"]),
                chapter_links=chapter_links(chapter["slug"], lang["code"]),
                diagrams=lang["diagrams"],
                all_langs=lang["all_langs"],
                repo=REPO,
                cssv=cssv,
            )
            (folder / chapter["slug"]).write_text(page, encoding="utf-8")
            print(f"built {lang['code']}/{chapter['slug']}")

            print_chapters.append(
                f'<section class="chapter">\n{render_print(source)}\n</section>'
            )

        # Printable book: both chapters, one PDF per language.
        (folder / "print.html").write_text(
            PRINT.format(
                lang=lang["code"],
                dir=lang["dir"],
                title=f"Ethereum smart contracts — {lang['native']}",
                chapters="\n".join(print_chapters),
            ),
            encoding="utf-8",
        )
        print(f"built {lang['code']}/print.html")

    cards = "".join(
        CARD.format(
            code=lang["code"],
            native=lang["native"],
            title=CHAPTERS[0]["labels"][lang["code"]]["title"],
            subtitle=CHAPTERS[0]["labels"][lang["code"]]["subtitle"],
            nav_reading=CHAPTERS[0]["labels"][lang["code"]]["nav"],
            nav_standards=CHAPTERS[1]["labels"][lang["code"]]["nav"],
        )
        for lang in LANGS
    )
    (OUT / "index.html").write_text(
        INDEX.format(cards=cards, repo=REPO, cssv=cssv), encoding="utf-8"
    )
    print("built index.html")


if __name__ == "__main__":
    main()
