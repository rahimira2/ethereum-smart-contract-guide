"""Read USDC on Ethereum mainnet with web3.py.

Run: python examples/web3py-read.py
"""
import os

from web3 import Web3

RPC = os.environ.get("RPC_URL", "https://ethereum-rpc.publicnode.com")
USDC = Web3.to_checksum_address("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")
VITALIK = Web3.to_checksum_address("0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045")

ABI = [
    {
        "constant": True,
        "inputs": [],
        "name": "name",
        "outputs": [{"name": "", "type": "string"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "constant": True,
        "inputs": [{"name": "account", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function",
    },
]

w3 = Web3(Web3.HTTPProvider(RPC))
if not w3.is_connected():
    raise SystemExit(f"cannot connect to {RPC}")

block = w3.eth.block_number
token = w3.eth.contract(address=USDC, abi=ABI)

decimals = token.functions.decimals().call()
raw_balance = token.functions.balanceOf(VITALIK).call()

print(
    {
        "block": block,
        "address": USDC,
        "name": token.functions.name().call(),
        "symbol": token.functions.symbol().call(),
        "decimals": decimals,
        "balance": raw_balance / 10**decimals,
    }
)
