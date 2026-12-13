# Diagrams

Hand-drawn SVG diagrams used across the guide. They have no external dependencies, render on GitHub, in the HTML site and in the PDF.

| File | What it shows |
|---|---|
| [`layers.svg`](layers.svg) | The four layers of reading a contract: source → ABI → bytecode → state |
| [`proxy.svg`](proxy.svg) | Proxy architecture: `delegatecall`, storage location, upgradeability |
| [`storage.svg`](storage.svg) | Solidity storage layout: slot order, packing, mapping key derivation |
| [`call-flow.svg`](call-flow.svg) | `eth_call` vs a transaction: what each one actually does |

## Editing

The SVGs are plain text. Keep the palette consistent:

| Role | Hex |
|---|---|
| Text | `#1f2328` |
| Muted text | `#57606a` |
| Border | `#d0d7de` |
| Surface | `#f6f8fa` |
| Blue (source / reads) | `#0969da` |
| Green (ABI / success) | `#1a7f37` |
| Purple (bytecode / proxies) | `#8250df` |
| Orange (state / writes) | `#bc4c00` |

Font stack: `Segoe UI, -apple-system, Helvetica, Arial, sans-serif`.
