<div align="center">

# 📖 Ethereum Smart Contract Guide

**Learn to read the chain, not the website.**

A trilingual field guide to reading Ethereum smart contracts — source code, ABI, bytecode, storage, logs — plus the standard contracts that power DeFi.

[![Live site](https://img.shields.io/badge/live%20site-rahimira2.github.io-0969da?style=flat-square)](https://rahimira2.github.io/ethereum-smart-contract-guide/)
[![License: MIT](https://img.shields.io/badge/license-MIT-1a7f37?style=flat-square)](LICENSE)
[![Languages](https://img.shields.io/badge/languages-EN%20%7C%20FA%20%7C%20ZH-8250df?style=flat-square)](#-languages)
[![PDF](https://img.shields.io/badge/download-PDF-bc4c00?style=flat-square)](#-pdf)

[Live site](https://rahimira2.github.io/ethereum-smart-contract-guide/) · [English](docs/en/reading-ethereum-smart-contracts.md) · [فارسی](docs/fa/reading-ethereum-smart-contracts.md) · [中文](docs/zh/reading-ethereum-smart-contracts.md)

</div>

---

## Why this guide

Most people interact with Ethereum through a website. That website decides what you see, which contract it calls, and which numbers it shows you. This guide teaches you to **verify all of it yourself**:

- What code is actually deployed at an address, and whether it is a proxy.
- What a transaction really did, decoded from calldata and logs.
- What state lives in storage — even when there is no verified source.
- Which **standard** you are looking at, and what its traps are.

Every address and call in the guide was checked against Ethereum mainnet. Nothing here is theoretical.

---

## 🌐 Languages

| Language | Guide | Standard contracts | PDF |
|---|---|---|---|
| 🇬🇧 English | [Read](docs/en/reading-ethereum-smart-contracts.md) | [Read](docs/en/standard-contracts.md) | [en.pdf](pdf/en.pdf) |
| 🇮🇷 فارسی (RTL) | [بخوانید](docs/fa/reading-ethereum-smart-contracts.md) | [بخوانید](docs/fa/standard-contracts.md) | [fa.pdf](pdf/fa.pdf) |
| 🇨🇳 中文 | [阅读](docs/zh/reading-ethereum-smart-contracts.md) | [阅读](docs/zh/standard-contracts.md) | [zh.pdf](pdf/zh.pdf) |

The same two chapters exist in all three languages. The live site has language switching, dark mode, a generated table of contents and full RTL support.

---

## 📚 Chapters

### 1. Reading Ethereum smart contracts

A four-layer method, from the most convenient view to the most raw:

| Layer | What you read | Tools |
|---|---|---|
| **Source** | Verified Solidity | Etherscan, Blockscout, Sourcify |
| **ABI & calls** | Selectors, calldata, return values | `cast`, viem, ethers, web3.py |
| **Bytecode** | Disassembly, decompilation, proxies | `cast disassemble`, Dedaub, Panoramix |
| **State** | Storage slots, mappings, logs | `eth_getStorageAt`, `eth_getLogs` |

It also covers upgradeable contracts (Transparent, UUPS, Beacon, Diamond), event decoding, `eth_call` vs transactions, security pitfalls, and a 10-step reading checklist.

### 2. Ethereum's standard contracts

Once you recognise a standard, you can read almost any DeFi contract — the functions, events and traps repeat.

| Standard | What it is | Read first |
|---|---|---|
| **ERC-20** | Fungible tokens | `decimals`, `balanceOf`, `allowance` |
| **ERC-721** | NFTs | `ownerOf`, `tokenURI`, `isApprovedForAll` |
| **ERC-1155** | Multi-token | `balanceOf(address,uint256)`, `uri` |
| **ERC-2612** | Permit / gasless approvals | `nonces`, `DOMAIN_SEPARATOR` |
| **WETH** | Wrapped ether | `deposit`, `withdraw`, storage slot 3 |
| **ERC-4626** | Tokenized vaults | `asset`, `totalAssets`, `convertToAssets` |
| **Uniswap V2** | Constant-product pairs | `token0`, `getReserves` |
| **Uniswap V3** | Concentrated liquidity | `fee`, `slot0`, `liquidity` |
| **Aave V3** | Lending market | `getUserAccountData`, `getReservesList` |
| **Safe** | Multisig smart account | `getOwners`, `getThreshold`, `nonce` |
| **ENS** | Name registry | `resolver`, `addr`, `namehash` |

Each section ends with the specific traps: fee-on-transfer and rebasing tokens, USDT's missing return value, NFT metadata that can change, ERC-4626 inflation attacks, `slot0` as a manipulable oracle, Safe modules that bypass the threshold, and ENS homoglyphs.

---

## ✅ Verified address book

All addresses below were checked on mainnet: code present, calls succeed.

| Contract | Address |
|---|---|
| WETH9 | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` |
| DAI | `0x6B175474E89094C44Da98b954EedeAC495271d0F` |
| USDC (proxy) | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` |
| USDT | `0xdAC17F958D2ee523a2206206994597C13D831ec7` |
| Uniswap V2 Router02 | `0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D` |
| Uniswap V2 USDC/WETH pair | `0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc` |
| Uniswap V3 USDC/WETH 0.05% pool | `0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640` |
| Aave V3 Pool | `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2` |
| Safe singleton v1.3.0 | `0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552` |
| Safe proxy factory | `0xa6B71E26C5e0845f74c812102Ca7114b6a896AB2` |
| ENS Registry | `0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e` |
| Multicall3 | `0xcA11bde05977b3631167028862bE2a173976CA11` |
| Spark sDAI (ERC-4626) | `0x83F20F44975D03b1b09e64809B757c47f942BEeA` |

> Addresses are code, not promises. Re-check them before use, and read the implementation behind every proxy.

---

## 📊 Architecture diagrams

Hand-written SVG — no Mermaid, no build step. They render on GitHub, on the site and in the PDF.

| Diagram | Shows |
|---|---|
| [![Four layers](diagrams/layers.svg)](diagrams/layers.svg) | The four reading layers |
| [`proxy.svg`](diagrams/proxy.svg) | Proxy architecture, `delegatecall`, where state lives |
| [`storage.svg`](diagrams/storage.svg) | Storage slots, packing, mapping key derivation |
| [`call-flow.svg`](diagrams/call-flow.svg) | `eth_call` vs a transaction |

---

## ⚡ Quick start

```bash
# Read a token balance
cast call 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  "balanceOf(address)(uint256)" 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 \
  --rpc-url https://ethereum-rpc.publicnode.com

# Find the implementation behind a proxy
cast implementation 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  --rpc-url https://ethereum-rpc.publicnode.com

# Decode a selector, a call, or an event
cast 4byte 0x70a08231
cast 4byte-calldata 0x70a08231000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045
cast logs --address 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  "Transfer(address,address,uint256)" --from-block 21000000 \
  --rpc-url https://ethereum-rpc.publicnode.com
```

More runnable snippets — viem, ethers v6, web3.py, `cast` — live in [`examples/`](examples/).

---

## 📄 PDF

Print-ready editions of the **full book** (both chapters, ~40 pages, diagrams included):

| Language | PDF |
|---|---|
| English | [pdf/en.pdf](pdf/en.pdf) |
| فارسی | [pdf/fa.pdf](pdf/fa.pdf) |
| 中文 | [pdf/zh.pdf](pdf/zh.pdf) |

Generated from the same HTML as the site with a headless browser, so the PDF and the web version never drift apart.

---

## 🗂 Repository layout

```
.
├── docs/
│   ├── en/  reading-ethereum-smart-contracts.md · standard-contracts.md
│   ├── fa/  reading-ethereum-smart-contracts.md · standard-contracts.md
│   └── zh/  reading-ethereum-smart-contracts.md · standard-contracts.md
├── diagrams/        layers · proxy · storage · call-flow  (SVG)
├── examples/        viem · ethers · web3.py · cast
├── pdf/             en · fa · zh  (generated)
├── site/
│   ├── build.py     Markdown → static site
│   └── style.css    light/dark, RTL, print rules
└── .github/workflows/pages.yml
```

---

## 🛠 Local build

```bash
pip install markdown
python site/build.py        # writes site/_out
```

The site is plain HTML/CSS — no JavaScript framework. `site/build.py` renders each chapter, generates the table of contents, and emits printable `print.html` pages used for the PDFs.

The workflow in [`.github/workflows/pages.yml`](.github/workflows/pages.yml) rebuilds and deploys to GitHub Pages on every push to `main`.

---

## 🤝 Contributing

Corrections, new standards and better examples are welcome.

1. Open an issue describing what is wrong or missing.
2. Or send a PR touching one language and note that the other two need the same change.
3. Keep every Solidity snippet compilable and every address checksummed.

---

## 📜 License

MIT — see [LICENSE](LICENSE). Use it, share it, teach with it.
