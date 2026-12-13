# Reading Ethereum Smart Contracts

A complete, practical guide to **reading** Ethereum smart contracts — source code, ABI, bytecode, and raw storage — with runnable examples.

> Read the chain, not the website.

**🌐 Live site:** <https://rahimira2.github.io/ethereum-smart-contract-guide/>

---

## Languages

| Language | Article | PDF |
|---|---|---|
| 🇬🇧 English | [docs/en/reading-ethereum-smart-contracts.md](docs/en/reading-ethereum-smart-contracts.md) | [pdf/en.pdf](pdf/en.pdf) |
| 🇮🇷 فارسی | [docs/fa/reading-ethereum-smart-contracts.md](docs/fa/reading-ethereum-smart-contracts.md) | [pdf/fa.pdf](pdf/fa.pdf) |
| 🇨🇳 中文 | [docs/zh/reading-ethereum-smart-contracts.md](docs/zh/reading-ethereum-smart-contracts.md) | [pdf/zh.pdf](pdf/zh.pdf) |

---

## Diagrams

| Diagram | Shows |
|---|---|
| [![Four layers](diagrams/layers.svg)](diagrams/layers.svg) | The four reading layers |
| [proxy.svg](diagrams/proxy.svg) | Proxy architecture and where state lives |
| [storage.svg](diagrams/storage.svg) | Storage slots, packing and mapping keys |
| [call-flow.svg](diagrams/call-flow.svg) | `eth_call` vs a transaction |

---

## What is inside

The guide is organized in four layers, from the most convenient to the most raw:

1. **Source code** — verified Solidity on Etherscan, Blockscout, Sourcify.
2. **ABI & calls** — `eth_call`, function selectors, calldata, return values.
3. **Bytecode** — disassembly, decompilation, proxy detection (EIP-1167, EIP-1967).
4. **State** — storage slots, mappings, arrays, logs and events.

Plus:

- Upgradeable contracts and proxy storage (Transparent, UUPS, Beacon, Diamond).
- Events and `eth_getLogs` decoding (ERC-20 vs ERC-721 `Transfer`).
- Tools: Foundry `cast`, viem, ethers v6, web3.py, Tenderly, Dedaub.
- Practical recipes: ERC-20 balances, allowances, NFTs, Uniswap pools, Multicall3.
- Security pitfalls: fake tokens, honeypots, address poisoning, upgradeable rugs.
- A 10-step reading checklist and a glossary.

---

## Examples

```bash
# Read a token balance from the CLI
cast call 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  "balanceOf(address)(uint256)" 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 \
  --rpc-url https://ethereum-rpc.publicnode.com

# Find the implementation behind a proxy
cast implementation 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  --rpc-url https://ethereum-rpc.publicnode.com

# Decode a function selector
cast 4byte 0x70a08231
```

Runnable snippets live in [`examples/`](examples/).

---

## Quick facts

| Item | Value |
|---|---|
| ABI location | off-chain (JSON) |
| Function selector | first 4 bytes of `keccak256(signature)` |
| EIP-1967 implementation slot | `0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc` |
| ERC-20 `Transfer` topic | `0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef` |
| Read-only execution | `eth_call` |

---

## Local build

```bash
pip install markdown
python site/build.py        # outputs the site to site/_out
```

The GitHub Actions workflow in [`.github/workflows/pages.yml`](.github/workflows/pages.yml) builds the site and deploys it to GitHub Pages on every push to `main`. PDFs are generated from the same HTML with a headless browser and committed under [`pdf/`](pdf/).

---

## License

MIT — see [LICENSE](LICENSE).
