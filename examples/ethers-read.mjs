/**
 * Read USDC on Ethereum mainnet with ethers v6.
 * Run: node examples/ethers-read.mjs
 */
import { JsonRpcProvider, Contract, formatUnits } from "ethers";

const RPC = process.env.RPC_URL ?? "https://ethereum-rpc.publicnode.com";
const USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48";
const VITALIK = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045";

const abi = [
  "function name() view returns (string)",
  "function symbol() view returns (string)",
  "function decimals() view returns (uint8)",
  "function totalSupply() view returns (uint256)",
  "function balanceOf(address) view returns (uint256)",
];

const provider = new JsonRpcProvider(RPC);
const usdc = new Contract(USDC, abi, provider);

const block = await provider.getBlockNumber();
const [name, symbol, decimals, supply, balance] = await Promise.all([
  usdc.name(),
  usdc.symbol(),
  usdc.decimals(),
  usdc.totalSupply(),
  usdc.balanceOf(VITALIK),
]);

console.log({
  block,
  address: USDC,
  name,
  symbol,
  decimals: Number(decimals),
  totalSupply: formatUnits(supply, decimals),
  balance: formatUnits(balance, decimals),
});
