#!/usr/bin/env bash
# Cast cheatsheet — the commands used in the guide.
# Requires Foundry: https://book.getfoundry.sh/
set -euo pipefail

RPC="${RPC_URL:-https://ethereum-rpc.publicnode.com}"
USDC=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
WETH=0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2
ME=0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045

echo "== chain =="
cast chain-id --rpc-url "$RPC"
cast block-number --rpc-url "$RPC"

echo "== token metadata =="
cast call "$USDC" "name()(string)" --rpc-url "$RPC"
cast call "$USDC" "symbol()(string)" --rpc-url "$RPC"
cast call "$USDC" "decimals()(uint8)" --rpc-url "$RPC"

echo "== balances =="
cast call "$USDC" "balanceOf(address)(uint256)" "$ME" --rpc-url "$RPC"

echo "== proxy internals (EIP-1967) =="
cast implementation "$USDC" --rpc-url "$RPC"
cast admin "$USDC" --rpc-url "$RPC" || true

echo "== raw storage: WETH balanceOf slot (3) =="
SLOT=$(cast index address "$ME" 3)
cast storage "$WETH" "$SLOT" --rpc-url "$RPC"

echo "== bytecode =="
cast code "$USDC" --rpc-url "$RPC" | head -c 80; echo

echo "== selectors =="
cast sig "balanceOf(address)"
cast sig "transfer(address,uint256)"
cast 4byte 0x70a08231

echo "== events =="
cast keccak "Transfer(address,address,uint256)"

echo "== logs (last 1000 blocks) =="
LATEST=$(cast block-number --rpc-url "$RPC")
FROM=$((LATEST - 1000))
cast logs --address "$USDC" "Transfer(address,address,uint256)" \
  --from-block "$FROM" --to-block "$LATEST" --rpc-url "$RPC" | head -n 20 || true

echo "== simulate a transfer =="
cast call "$USDC" "transfer(address,uint256)(bool)" "$ME" 1000000 \
  --from "$ME" --rpc-url "$RPC"
