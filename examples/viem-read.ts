/**
 * Read USDC (0xA0b8...eB48) on Ethereum mainnet with viem.
 *
 * USDC is an upgradeable proxy: the address below is the PROXY.
 * Balances and decimals live in the proxy's storage; the logic lives
 * in the implementation found via the EIP-1967 slot.
 *
 * Run: npx tsx examples/viem-read.ts
 */
import { createPublicClient, http, parseAbi, formatUnits } from "viem";
import { mainnet } from "viem/chains";

const RPC = process.env.RPC_URL ?? "https://ethereum-rpc.publicnode.com";

const USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48" as const;
const VITALIK = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045" as const;

const erc20 = parseAbi([
  "function name() view returns (string)",
  "function symbol() view returns (string)",
  "function decimals() view returns (uint8)",
  "function totalSupply() view returns (uint256)",
  "function balanceOf(address) view returns (uint256)",
]);

const client = createPublicClient({
  chain: mainnet,
  transport: http(RPC),
});

const blockNumber = await client.getBlockNumber();

const [name, symbol, decimals, totalSupply, balance] = await Promise.all([
  client.readContract({ address: USDC, abi: erc20, functionName: "name" }),
  client.readContract({ address: USDC, abi: erc20, functionName: "symbol" }),
  client.readContract({ address: USDC, abi: erc20, functionName: "decimals" }),
  client.readContract({ address: USDC, abi: erc20, functionName: "totalSupply" }),
  client.readContract({
    address: USDC,
    abi: erc20,
    functionName: "balanceOf",
    args: [VITALIK],
  }),
]);

console.log({
  block: blockNumber.toString(),
  address: USDC,
  name,
  symbol,
  decimals,
  totalSupply: formatUnits(totalSupply, decimals),
  balance: formatUnits(balance, decimals),
});

// --- Proxy internals -------------------------------------------------------
// The EIP-1967 implementation slot. Read it with eth_getStorageAt; the last
// 20 bytes are the implementation address.
const EIP1967_IMPLEMENTATION =
  "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc" as const;

const word = await client.getStorageAt({
  address: USDC,
  slot: EIP1967_IMPLEMENTATION,
});

if (word && word !== `0x${"0".repeat(64)}`) {
  console.log("implementation:", `0x${word.slice(-40)}`);
} else {
  console.log("not a standard EIP-1967 proxy (or slot empty)");
}
