# Examples

Small, runnable snippets that accompany the guide. All of them read **USDC** on Ethereum mainnet — a proxy, so it is also a good test of everything the article describes.

| File | Stack | Run |
|---|---|---|
| `viem-read.ts` | TypeScript + viem | `npx tsx examples/viem-read.ts` |
| `ethers-read.mjs` | Node.js + ethers v6 | `node examples/ethers-read.mjs` |
| `web3py-read.py` | Python + web3.py | `python examples/web3py-read.py` |
| `cast-cheatsheet.sh` | Foundry `cast` | `bash examples/cast-cheatsheet.sh` |

## Setup

```bash
# TypeScript
npm i viem tsx

# Node
npm i ethers

# Python
pip install web3

# Foundry
curl -L https://foundry.paradigm.xyz | bash && foundryup
```

Every script accepts an `RPC_URL` environment variable. The default is a public endpoint — fine for learning, **not** for production accounting.

## Reminder

Public RPC providers are untrusted. For anything involving money, compare results across at least two independent providers, and pin the block number you read at.
