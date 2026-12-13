# Ethereum's Standard Contracts — ERC-20, NFTs, Vaults, DEXs, Lending and Safes

> **Level:** intermediate · **Chain:** Ethereum mainnet · **Companion to:** [Reading Ethereum Smart Contracts](reading-ethereum-smart-contracts.md)

Ethereum became popular not because of one contract, but because of a small set of **standards** that every wallet, explorer and protocol agrees on. Once you can recognise a standard, you can read almost any contract in DeFi: the function names repeat, the events repeat, and the traps repeat.

This chapter is a field guide to the contracts you will actually meet: tokens, NFTs, vaults, exchanges, lending markets, multisigs and naming.

---

## Table of contents

1. [Why standards exist](#1-why-standards-exist)
2. [How to identify what you are looking at](#2-how-to-identify-what-you-are-looking-at)
3. [ERC-20 — fungible tokens](#3-erc-20--fungible-tokens)
4. [ERC-721 — NFTs](#4-erc-721--nfts)
5. [ERC-1155 — multi-token](#5-erc-1155--multi-token)
6. [ERC-2612 — permit (gasless approvals)](#6-erc-2612--permit-gasless-approvals)
7. [WETH — wrapped ether](#7-weth--wrapped-ether)
8. [ERC-4626 — tokenized vaults](#8-erc-4626--tokenized-vaults)
9. [Uniswap — pairs and pools](#9-uniswap--pairs-and-pools)
10. [Aave — lending markets](#10-aave--lending-markets)
11. [Safe — multisig wallets](#11-safe--multisig-wallets)
12. [ENS — names, not addresses](#12-ens--names-not-addresses)
13. [Access control patterns](#13-access-control-patterns)
14. [Verified address book](#14-verified-address-book)
15. [Reading checklist per standard](#15-reading-checklist-per-standard)

---

## 1. Why standards exist

A standard is a contract **interface**: a fixed set of function signatures and events. It says nothing about how the contract works inside, only what it exposes.

That single idea gives Ethereum its composability:

- A wallet can display any ERC-20 without knowing the token.
- A DEX can trade any ERC-20 pair.
- A lending market can accept any ERC-20 as collateral.
- A block explorer can decode events it has never seen before.

Two contracts implementing the same standard can still behave completely differently. **The interface tells you what you can call; it never tells you whether it is safe.** That is exactly why you read the implementation.

---

## 2. How to identify what you are looking at

### 2.1 ERC-165 interface detection

Some standards implement `supportsInterface(bytes4)` (ERC-165):

```bash
NFT=0x...   # any contract
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd   # ERC-721
cast call $NFT "supportsInterface(bytes4)(bool)" 0x5b5e139f   # ERC-721 metadata
cast call $NFT "supportsInterface(bytes4)(bool)" 0xd9b67a26   # ERC-1155
cast call $NFT "supportsInterface(bytes4)(bool)" 0x0e89341c   # ERC-1155 metadata URI
```

ERC-20 predates ERC-165, so tokens **cannot** be detected this way. ERC-4626 does not require it either.

### 2.2 Probe the selectors

If a contract answers these calls, it is probably the matching standard:

| Call | Probable standard |
|---|---|
| `totalSupply()` + `balanceOf(address)` + `transfer(address,uint256)` | ERC-20 |
| `ownerOf(uint256)` + `tokenURI(uint256)` | ERC-721 |
| `balanceOf(address,uint256)` | ERC-1155 |
| `asset()` + `totalAssets()` + `convertToAssets(uint256)` | ERC-4626 vault |
| `getReserves()` + `token0()` + `token1()` | Uniswap V2 pair |
| `slot0()` + `liquidity()` + `fee()` | Uniswap V3 pool |
| `getUserAccountData(address)` | Aave V3 pool |
| `getOwners()` + `getThreshold()` + `nonce()` | Safe multisig |
| `resolver(bytes32)` + `owner(bytes32)` | ENS registry |

```bash
cast call $TOKEN "totalSupply()(uint256)"
cast call $CONTRACT "asset()(address)"      # reverts if it is not a vault
```

Probing is a heuristic, not proof. A malicious contract can fake any selector. Confirm with events and source code.

### 2.3 Events are the strongest fingerprint

Event signatures are hashed into `topic[0]` and cannot be faked into a different meaning:

| Event | topic0 |
|---|---|
| `Transfer(address,address,uint256)` | `0xddf252ad…b3ef` (ERC-20 / ERC-721) |
| `Approval(address,address,uint256)` | `0x8c5be1e5…9256` |
| `TransferSingle(address,address,address,uint256,uint256)` | ERC-1155 |
| `Deposit(address,address,uint256,uint256)` | ERC-4626 |
| `Swap(address,uint256,uint256,uint256,uint256,address)` | Uniswap V2 |
| `ExecutionSuccess(bytes32,uint256)` | Safe |

---

## 3. ERC-20 — fungible tokens

The most copied interface in crypto. Every stablecoin, governance token and LP token is ERC-20.

### 3.1 The interface

| Function | Meaning |
|---|---|
| `totalSupply()` | units in existence |
| `balanceOf(address)` | units held by an address |
| `transfer(address,uint256)` | send units |
| `allowance(address owner, address spender)` | remaining approval |
| `approve(address,uint256)` | set an approval |
| `transferFrom(address,address,uint256)` | spend an approval |

Plus the events `Transfer` and `Approval`.

Optional metadata (almost always present, but not guaranteed): `name()`, `symbol()`, `decimals()`.

### 3.2 Reading a token correctly

```bash
RPC=https://ethereum-rpc.publicnode.com
cast call $TOKEN "name()(string)"      --rpc-url $RPC
cast call $TOKEN "symbol()(string)"    --rpc-url $RPC
cast call $TOKEN "decimals()(uint8)"   --rpc-url $RPC
cast call $TOKEN "totalSupply()(uint256)" --rpc-url $RPC
cast call $TOKEN "balanceOf(address)(uint256)" $YOU --rpc-url $RPC
```

Divide by `10^decimals`. The verified mainnet values:

| Token | Address | Symbol | Decimals |
|---|---|---|---|
| WETH | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` | WETH | 18 |
| DAI | `0x6B175474E89094C44Da98b954EedeAC495271d0F` | DAI | 18 |
| USDC | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` | USDC | 6 |
| USDT | `0xdAC17F958D2ee523a2206206994597C13D831ec7` | USDT | 6 |

### 3.3 The traps that make ERC-20 hard

**1. USDT does not return a value.** Its `transfer` and `approve` have no return value, which breaks naive `require(token.transfer(...))`. This is why libraries have `safeTransfer`.

**2. Fee-on-transfer tokens.** You send 100, the recipient gets 97. Never assume `amountIn == amountOut`; measure balances before and after.

**3. Rebasing tokens.** `balanceOf` changes without transfers (stETH, AMPL). Indexers based on `Transfer` events will be wrong.

**4. Blacklists and pauses.** USDC and USDT can freeze addresses. A balance is not a guarantee of transferability.

**5. Approvals are forever (until revoked).** An infinite approval lets the spender move everything at any time:

```bash
cast call $TOKEN "allowance(address,address)(uint256)" $YOU $SPENDER --rpc-url $RPC
```

**6. Fake tokens.** Anyone can deploy a token with the symbol `USDC`. Compare the full address.

### 3.4 Reading a token's history

```bash
cast logs --address $TOKEN "Transfer(address,address,uint256)" \
  --from-block 21000000 --to-block latest --rpc-url $RPC
```

Reconstruct balances by summing incoming and outgoing transfers. For tokens with fees or rebasing, prefer `balanceOf` at specific block heights.

---

## 4. ERC-721 — NFTs

### 4.1 The interface

| Function | Meaning |
|---|---|
| `balanceOf(address)` | number of NFTs owned |
| `ownerOf(uint256)` | owner of one token id |
| `tokenURI(uint256)` | metadata location (ERC-721 Metadata extension) |
| `approve(address,uint256)` | approve one token |
| `getApproved(uint256)` | current approval |
| `setApprovalForAll(address,bool)` | operator approval for all tokens |
| `isApprovedForAll(address,address)` | check operator |
| `transferFrom(...)` / `safeTransferFrom(...)` | transfer |

ERC-165 IDs: `0x80ac58cd` (ERC-721), `0x5b5e139f` (metadata).

### 4.2 Reading one NFT

```bash
cast call $NFT "ownerOf(uint256)(address)" 1
cast call $NFT "tokenURI(uint256)(string)" 1
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd
```

`tokenURI` returns a URL or `data:application/json;base64,...`. The metadata (image, attributes) lives **off-chain**; the contract only stores the pointer. A mutable `baseURI` controlled by the owner means the artwork can change.

### 4.3 Traps

- **`ownerOf` reverts for burned/nonexistent tokens.** Use `try/catch` rather than assuming a value.
- **Unsafe vs safe transfer**: `safeTransferFrom` checks that a contract recipient implements `onERC721Received`; a plain `transferFrom` to a contract can lock the NFT forever.
- **Enumerable extension** (`tokenOfOwnerByIndex`) is optional and gas-heavy; do not assume it exists.
- **Royalties** are not enforced by the standard (ERC-2981 is only a hint).

---

## 5. ERC-1155 — multi-token

One contract, many token ids, each with its own supply and metadata. Used by games and editions.

| Function | Meaning |
|---|---|
| `balanceOf(address,uint256)` | balance of one id |
| `balanceOfBatch(address[],uint256[])` | many balances at once |
| `safeTransferFrom(address,address,uint256,uint256,bytes)` | move one id |
| `safeBatchTransferFrom(...)` | move many ids |
| `uri(uint256)` | metadata template |

Events: `TransferSingle`, `TransferBatch`, `ApprovalForAll`, `URI`.

```bash
cast call $GAME "balanceOf(address,uint256)(uint256)" $YOU 7
cast call $GAME "uri(uint256)(string)" 7
```

The `uri` often contains `{id}` which must be replaced with the 64-character hex id.

---

## 6. ERC-2612 — permit (gasless approvals)

Instead of `approve` + `transferFrom` (two transactions), the owner signs an EIP-712 message and anyone submits it:

```solidity
permit(owner, spender, value, deadline, v, r, s)
nonces(owner)
DOMAIN_SEPARATOR()
```

Dai and USDC implement it; USDT does not. When you see a dApp ask for a **signature** instead of an approval transaction, this is usually why.

Read the nonce before signing — a permit is valid only for the current nonce:

```bash
cast call $TOKEN "nonces(address)(uint256)" $YOU
```

---

## 7. WETH — wrapped ether

WETH9 is the canonical example of a tiny, readable contract:

```solidity
contract WETH9 {
    string public name = "Wrapped Ether";   // slot 0
    string public symbol = "WETH";          // slot 1
    uint8 public decimals = 18;             // slot 2
    mapping(address => uint) public balanceOf;            // slot 3
    mapping(address => mapping(address => uint)) allowance; // slot 4

    function deposit() public payable;      // ETH → WETH
    function withdraw(uint wad) public;     // WETH → ETH
    function totalSupply() public view returns (uint);
}
```

Reading it from storage, without the ABI:

```bash
# balanceOf(you) lives at keccak256(abi.encode(you, 3))
SLOT=$(cast index address $YOU 3)
cast storage 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 $SLOT --rpc-url $RPC
```

WETH is used everywhere: DEX routers wrap ETH automatically, lending markets use it as collateral, and NFT marketplaces price in it.

---

## 8. ERC-4626 — tokenized vaults

A vault holds one underlying ERC-20 and issues **shares** that represent a claim on it. Yearn, Spark, Morpho and most yield products use it.

### 8.1 The interface

| Function | Meaning |
|---|---|
| `asset()` | the underlying token |
| `totalAssets()` | assets managed by the vault |
| `totalSupply()` | shares outstanding |
| `convertToShares(uint256 assets)` | estimate shares |
| `convertToAssets(uint256 shares)` | estimate assets |
| `deposit(uint256 assets, address receiver)` | deposit, get shares |
| `redeem(uint256 shares, address receiver, address owner)` | burn shares, get assets |
| `previewDeposit` / `previewRedeem` | exact, fee-aware quotes |
| `maxDeposit` / `maxRedeem` | limits (0 = paused) |

### 8.2 Share price

```
price per share (in assets) = totalAssets() / totalSupply()
```

Always adjust for decimals: a vault may have 18 decimals even when the asset has 6.

```bash
cast call $VAULT "asset()(address)"
cast call $VAULT "totalAssets()(uint256)"
cast call $VAULT "convertToAssets(uint256)(uint256)" 1000000000000000000
```

Verified example — Spark **sDAI** (`0x83F20F44975D03b1b09e64809B757c47f942BEeA`):

```bash
cast call 0x83F20F44975D03b1b09e64809B757c47f942BEeA "asset()(address)"
# → 0x6B175474E89094C44Da98b954EedeAC495271d0F (DAI)
```

### 8.3 Traps

- **Donation / inflation attack**: the first depositor can manipulate the share price by donating assets. Check whether the vault uses virtual shares or a minimum deposit.
- **`convertTo*` are estimates**, `preview*` are exact. Use previews for transactions.
- **Withdrawal queues**: `maxRedeem` can be less than your balance during a liquidity crunch.
- **Upgradeable vaults**: the strategy behind the shares can change. Check admin and implementation.
- **Share decimals ≠ asset decimals.**

---

## 9. Uniswap — pairs and pools

### 9.1 V2 pairs

A pair is a contract holding two tokens and obeying `x * y = k`.

| Function | Meaning |
|---|---|
| `token0()` / `token1()` | tokens, sorted by address |
| `getReserves()` | `(reserve0, reserve1, blockTimestampLast)` |
| `totalSupply()` | LP tokens |
| `swap(amount0Out, amount1Out, to, data)` | trade |
| `skim(address)` / `sync()` | force balances to match reserves |

Verified example — USDC/WETH pair `0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc`:

```bash
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc "token0()(address)"
# → 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 (USDC)
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc "getReserves()(uint112,uint112,uint32)"
```

Price math (token0 = USDC with 6 decimals, token1 = WETH with 18):

```
price of 1 WETH in USDC = (reserve0 / 10^6) / (reserve1 / 10^18)
                        = reserve0 * 10^12 / reserve1
```

### 9.2 V3 pools

V3 replaces the pair with a pool per fee tier.

| Function | Meaning |
|---|---|
| `token0()` / `token1()` | sorted tokens |
| `fee()` | fee in hundredths of a bip (500 = 0.05%) |
| `tickSpacing()` | granularity |
| `slot0()` | `(sqrtPriceX96, tick, …)` |
| `liquidity()` | active liquidity |
| `positions(tokenId)` | LP position data |

Verified example — USDC/WETH 0.05% pool `0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640`:

```bash
cast call 0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640 "fee()(uint256)"   # 500
cast call 0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640 "slot0()(uint160,int24,uint16,uint16,uint16,uint8,bool)"
```

```
price(token1 per token0) = (sqrtPriceX96 / 2^96)^2
```

`slot0` is manipulable within a block — never use it as a spot oracle in a transaction.

### 9.3 Routers

Users rarely call pairs directly. The V2 Router (`0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D`) and the V3 SwapRouter wrap ETH, follow a `path`, and enforce `amountOutMin` + `deadline`. When you decode a swap transaction, read the **path** and the **minimum output** — those are where slippage and MEV live.

---

## 10. Aave — lending markets

Aave V3 Pool: `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`.

| Function | Meaning |
|---|---|
| `supply(asset, amount, onBehalfOf, referralCode)` | deposit collateral |
| `borrow(asset, amount, interestRateMode, referralCode, onBehalfOf)` | borrow |
| `repay(...)` / `withdraw(...)` | close a position |
| `getUserAccountData(user)` | risk snapshot |
| `getReservesList()` | all listed assets |

`getUserAccountData` returns six values, all in **USD with 8 decimals**:

```
(totalCollateralBase, totalDebtBase, availableBorrowsBase,
 liquidationThreshold, ltv, healthFactor)
```

`healthFactor < 1e18` means liquidation is possible.

```bash
cast call 0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2 \
  "getUserAccountData(address)(uint256,uint256,uint256,uint256,uint256,uint256)" $YOU
```

**aTokens** are rebasing receipts: their `balanceOf` grows every block as interest accrues. Do not cache a balance and assume it is still valid.

---

## 11. Safe — multisig wallets

Safe (formerly Gnosis Safe) is the standard smart-account wallet for DAOs and treasuries. A Safe is a **proxy** pointing at a singleton implementation; the owner/threshold configuration lives in the proxy's storage.

| Function (on the Safe) | Meaning |
|---|---|
| `getOwners()` | signer addresses |
| `getThreshold()` | signatures required |
| `nonce()` | executed transaction count |
| `isOwner(address)` | membership check |
| `getModulesPaginated(...)` | enabled modules |
| `execTransaction(...)` | execute a confirmed transaction |

Verified singleton v1.3.0: `0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552` (`VERSION()` returns `1.3.0`).

```bash
cast call $SAFE "getOwners()(address[])"
cast call $SAFE "getThreshold()(uint256)"
cast call $SAFE "nonce()(uint256)"
```

### Reading a Safe transaction

A Safe transaction is a struct:

```
to, value, data, operation, safeTxGas, baseGas, gasPrice,
gasToken, refundReceiver, signatures
```

The `data` field is the actual call. Decode it with `cast 4byte-calldata` and compare the `to` address — this is how you verify a multisig proposal before signing.

**Risks:** enabled **modules** can bypass the threshold; a `delegatecall` operation runs arbitrary code in the Safe's storage; a compromised owner key is enough if the threshold is 1.

---

## 12. ENS — names, not addresses

ENS maps human names to addresses. The registry is at `0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e`.

Resolution is two calls plus a hash:

1. `node = namehash("vitalik.eth")` — recursive keccak256 of labels.
2. `resolver = registry.resolver(node)`.
3. `address = resolver.addr(node)`.

```bash
cast namehash vitalik.eth
cast call 0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e "resolver(bytes32)(address)" $NODE
cast call $RESOLVER "addr(bytes32)(address)" $NODE
```

Names are **not** proof of identity: anyone can register `vitalik-eth.eth` or a homoglyph. Only trust a name you resolved yourself, from the registry, at a known block.

---

## 13. Access control patterns

Two patterns cover most contracts:

| Pattern | Reads |
|---|---|
| `Ownable` | `owner()`, `transferOwnership`, `renounceOwnership` |
| `AccessControl` | `hasRole(bytes32,address)`, `getRoleAdmin(bytes32)`, `DEFAULT_ADMIN_ROLE` |

```bash
cast call $CONTRACT "owner()(address)"
cast call $CONTRACT "hasRole(bytes32,address)(bool)" $ROLE $ACCOUNT
```

Also check for:

- **Timelock**: `delay()`, `getMinDelay()`, `GRACE_PERIOD()`.
- **Multisig**: `getThreshold()` (Safe).
- **Pausable**: `paused()`.
- **Upgradeable**: EIP-1967 implementation slot.

A contract with `owner()` set to an EOA is a single point of trust, no matter how good the code looks.

---

## 14. Verified address book

All addresses below were checked on mainnet (code present, calls succeeded):

| Contract | Address |
|---|---|
| WETH9 | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` |
| DAI | `0x6B175474E89094C44Da98b954EedeAC495271d0F` |
| USDC (proxy) | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` |
| USDT | `0xdAC17F958D2ee523a2206206994597C13D831ec7` |
| Uniswap V2 Router02 | `0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D` |
| Uniswap V2 USDC/WETH pair | `0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc` |
| Uniswap V3 USDC/WETH 0.05% pool | `0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640` |
| Uniswap V3 Factory | `0x1F98431c8aD98523631AE4a59f267346ea31F984` |
| Aave V3 Pool | `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2` |
| Safe singleton v1.3.0 | `0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552` |
| Safe proxy factory | `0xa6B71E26C5e0845f74c812102Ca7114b6a896AB2` |
| ENS Registry | `0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e` |
| Multicall3 | `0xcA11bde05977b3631167028862bE2a173976CA11` |
| Spark sDAI (ERC-4626) | `0x83F20F44975D03b1b09e64809B757c47f942BEeA` |

> Addresses are code, not promises. Always re-check the address before using it, and read the implementation behind every proxy.

---

## 15. Reading checklist per standard

### ERC-20

- [ ] `decimals()` — 6 for USDC/USDT, 18 for WETH/DAI
- [ ] `totalSupply()` and your `balanceOf`
- [ ] `allowance(you, spender)` — revoke if unused
- [ ] Transfer restrictions: blacklist, pause, fees, rebasing
- [ ] Source verified? Proxy?

### ERC-721

- [ ] `ownerOf` (may revert) and `tokenURI`
- [ ] Metadata host — is it immutable?
- [ ] `isApprovedForAll` — which operator can move your NFTs?
- [ ] Royalty enforcement (or lack of it)

### ERC-4626

- [ ] `asset()`, `totalAssets()`, `totalSupply()`
- [ ] Share price and decimals
- [ ] `maxDeposit` / `maxRedeem` — is the vault paused?
- [ ] Fees, upgradeability, strategy risk

### Uniswap

- [ ] `token0` / `token1` order
- [ ] Reserves or `slot0` at a fixed block
- [ ] Fee tier and slippage
- [ ] Router path and `amountOutMin`

### Aave

- [ ] `getUserAccountData` — health factor
- [ ] Collateral vs debt assets
- [ ] Liquidation threshold and LTV

### Safe

- [ ] `getOwners()` and `getThreshold()`
- [ ] Modules and guard
- [ ] Decode `data` and verify `to`

### ENS

- [ ] `namehash` computed locally
- [ ] `resolver()` from the registry
- [ ] `addr()` at a known block

---

## Where to go next

- [Reading Ethereum Smart Contracts](reading-ethereum-smart-contracts.md) — the four layers, proxies, storage and logs.
- [Examples](../../examples/) - runnable reads with viem, ethers, web3.py and cast.
- [Diagrams](../../diagrams/) - architecture at a glance.

### License

MIT — free to use, share and adapt with attribution.
