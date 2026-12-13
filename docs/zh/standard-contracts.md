# 以太坊标准合约 — ERC-20、NFT、金库、交易所、借贷与 Safe

> **难度：** 中级 · **网络：** 以太坊主网 · **配套阅读：** [阅读以太坊智能合约](reading-ethereum-smart-contracts.md)

以太坊之所以流行，不是因为某一个合约，而是因为一小套**标准**，所有钱包、浏览器和协议都遵守它们。一旦你认识了一个标准，就能读懂 DeFi 中几乎任何合约：函数名重复、事件重复、陷阱也重复。

本章是一份实战手册，覆盖你真正会遇到的合约：代币、NFT、金库、交易所、借贷市场、多签钱包和命名系统。

---

## 目录

1. [为什么需要标准](#1-为什么需要标准)
2. [如何识别你面对的是什么](#2-如何识别你面对的是什么)
3. [ERC-20 — 同质化代币](#3-erc-20--同质化代币)
4. [ERC-721 — NFT](#4-erc-721--nft)
5. [ERC-1155 — 多代币](#5-erc-1155--多代币)
6. [ERC-2612 — permit（无 gas 授权）](#6-erc-2612--permit无-gas-授权)
7. [WETH — 包装以太](#7-weth--包装以太)
8. [ERC-4626 — 代币化金库](#8-erc-4626--代币化金库)
9. [Uniswap — 交易对与资金池](#9-uniswap--交易对与资金池)
10. [Aave — 借贷市场](#10-aave--借贷市场)
11. [Safe — 多签钱包](#11-safe--多签钱包)
12. [ENS — 用名字代替地址](#12-ens--用名字代替地址)
13. [访问控制模式](#13-访问控制模式)
14. [已验证地址簿](#14-已验证地址簿)
15. [每个标准的阅读清单](#15-每个标准的阅读清单)

---

## 1. 为什么需要标准

标准是一个**接口**：一组固定的函数签名和事件。它不说明合约内部如何实现，只说明对外暴露什么。

正是这个想法赋予了以太坊可组合性：

- 钱包无需了解代币就能展示任何 ERC-20。
- 交易所可以交易任意 ERC-20 交易对。
- 借贷市场可以接受任意 ERC-20 作为抵押品。
- 区块浏览器可以解码它从未见过的事件。

两个实现同一标准的合约，行为仍可能完全不同。**接口告诉你"能调用什么"，永远不告诉你"是否安全"。** 这正是你必须阅读实现的原因。

---

## 2. 如何识别你面对的是什么

### 2.1 用 ERC-165 检测接口

部分标准实现了 `supportsInterface(bytes4)`（ERC-165）：

```bash
NFT=0x...   # 任意合约
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd   # ERC-721
cast call $NFT "supportsInterface(bytes4)(bool)" 0x5b5e139f   # ERC-721 元数据
cast call $NFT "supportsInterface(bytes4)(bool)" 0xd9b67a26   # ERC-1155
cast call $NFT "supportsInterface(bytes4)(bool)" 0x0e89341c   # ERC-1155 元数据 URI
```

ERC-20 出现得比 ERC-165 早，所以代币**无法**用这种方式检测。ERC-4626 也不要求实现它。

### 2.2 探测选择器

如果合约能响应以下调用，它很可能就是对应标准：

| 调用 | 可能的标准 |
|---|---|
| `totalSupply()` + `balanceOf(address)` + `transfer(address,uint256)` | ERC-20 |
| `ownerOf(uint256)` + `tokenURI(uint256)` | ERC-721 |
| `balanceOf(address,uint256)` | ERC-1155 |
| `asset()` + `totalAssets()` + `convertToAssets(uint256)` | ERC-4626 金库 |
| `getReserves()` + `token0()` + `token1()` | Uniswap V2 交易对 |
| `slot0()` + `liquidity()` + `fee()` | Uniswap V3 资金池 |
| `getUserAccountData(address)` | Aave V3 池 |
| `getOwners()` + `getThreshold()` + `nonce()` | Safe 多签 |
| `resolver(bytes32)` + `owner(bytes32)` | ENS 注册表 |

```bash
cast call $TOKEN "totalSupply()(uint256)"
cast call $CONTRACT "asset()(address)"      # 不是金库就会 revert
```

探测只是启发式，不是证明。恶意合约可以伪造任何选择器。请用事件和源代码确认。

### 2.3 事件是最强的指纹

事件签名被哈希进 `topic[0]`，无法被赋予其他含义：

| 事件 | topic0 |
|---|---|
| `Transfer(address,address,uint256)` | `0xddf252ad…b3ef`（ERC-20 / ERC-721） |
| `Approval(address,address,uint256)` | `0x8c5be1e5…9256` |
| `TransferSingle(address,address,address,uint256,uint256)` | ERC-1155 |
| `Deposit(address,address,uint256,uint256)` | ERC-4626 |
| `Swap(address,uint256,uint256,uint256,uint256,address)` | Uniswap V2 |
| `ExecutionSuccess(bytes32,uint256)` | Safe |

---

## 3. ERC-20 — 同质化代币

加密世界被复制最多的接口。所有稳定币、治理代币和 LP 代币都是 ERC-20。

### 3.1 接口

| 函数 | 含义 |
|---|---|
| `totalSupply()` | 存在的单位数量 |
| `balanceOf(address)` | 某地址持有的单位 |
| `transfer(address,uint256)` | 发送 |
| `allowance(address owner, address spender)` | 剩余授权 |
| `approve(address,uint256)` | 设置授权 |
| `transferFrom(address,address,uint256)` | 花费授权 |

外加 `Transfer` 和 `Approval` 事件。

可选元数据（几乎总有，但不保证）：`name()`、`symbol()`、`decimals()`。

### 3.2 正确读取一个代币

```bash
RPC=https://ethereum-rpc.publicnode.com
cast call $TOKEN "name()(string)"      --rpc-url $RPC
cast call $TOKEN "symbol()(string)"    --rpc-url $RPC
cast call $TOKEN "decimals()(uint8)"   --rpc-url $RPC
cast call $TOKEN "totalSupply()(uint256)" --rpc-url $RPC
cast call $TOKEN "balanceOf(address)(uint256)" $YOU --rpc-url $RPC
```

除以 `10^decimals`。主网已验证取值：

| 代币 | 地址 | 符号 | 小数位 |
|---|---|---|---|
| WETH | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` | WETH | 18 |
| DAI | `0x6B175474E89094C44Da98b954EedeAC495271d0F` | DAI | 18 |
| USDC | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` | USDC | 6 |
| USDT | `0xdAC17F958D2ee523a2206206994597C13D831ec7` | USDT | 6 |

### 3.3 让 ERC-20 变难的陷阱

**1. USDT 不返回值。** 它的 `transfer` 和 `approve` 没有返回值，会破坏 `require(token.transfer(...))`。这就是库里有 `safeTransfer` 的原因。

**2. 转账收费代币。** 你发 100，接收方得到 97。永远不要假设 `amountIn == amountOut`；在前后测量余额。

**3. rebasing 代币。** 没有转账 `balanceOf` 也会变化（stETH、AMPL）。基于 `Transfer` 事件的索引器会出错。

**4. 黑名单与暂停。** USDC 和 USDT 可以冻结地址。余额并不保证可转账。

**5. 授权在被撤销前永久有效。** 无限授权让 spender 随时转走一切：

```bash
cast call $TOKEN "allowance(address,address)(uint256)" $YOU $SPENDER --rpc-url $RPC
```

**6. 假代币。** 任何人都能部署符号为 `USDC` 的代币。比较完整地址。

### 3.4 读取代币历史

```bash
cast logs --address $TOKEN "Transfer(address,address,uint256)" \
  --from-block 21000000 --to-block latest --rpc-url $RPC
```

通过汇总转入和转出重建余额。对于收费或 rebasing 代币，优先在特定区块高度读取 `balanceOf`。

---

## 4. ERC-721 — NFT

### 4.1 接口

| 函数 | 含义 |
|---|---|
| `balanceOf(address)` | 持有的 NFT 数量 |
| `ownerOf(uint256)` | 某个 token id 的所有者 |
| `tokenURI(uint256)` | 元数据位置（元数据扩展） |
| `approve(address,uint256)` | 授权单个 token |
| `getApproved(uint256)` | 当前授权 |
| `setApprovalForAll(address,bool)` | 授权操作者管理全部 |
| `isApprovedForAll(address,address)` | 检查操作者 |
| `transferFrom(...)` / `safeTransferFrom(...)` | 转移 |

ERC-165 ID：`0x80ac58cd`（ERC-721）、`0x5b5e139f`（元数据）。

### 4.2 读取一个 NFT

```bash
cast call $NFT "ownerOf(uint256)(address)" 1
cast call $NFT "tokenURI(uint256)(string)" 1
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd
```

`tokenURI` 返回 URL 或 `data:application/json;base64,...`。元数据（图片、属性）在**链下**；合约只存指针。如果 `baseURI` 由所有者控制且可变，艺术品可能被改变。

### 4.3 陷阱

- **`ownerOf` 对已销毁/不存在的 token 会 revert。** 使用 `try/catch`。
- **安全与不安全转移**：`safeTransferFrom` 会检查合约接收方是否实现 `onERC721Received`；直接用 `transferFrom` 转给合约可能永久锁定 NFT。
- **Enumerable 扩展**（`tokenOfOwnerByIndex`）是可选的且耗 gas；不要假设存在。
- **版税**不受标准强制（ERC-2981 只是提示）。

---

## 5. ERC-1155 — 多代币

一个合约，多个 token id，每个有自己的供应量和元数据。游戏和限量版常用。

| 函数 | 含义 |
|---|---|
| `balanceOf(address,uint256)` | 某个 id 的余额 |
| `balanceOfBatch(address[],uint256[])` | 批量余额 |
| `safeTransferFrom(address,address,uint256,uint256,bytes)` | 转移单个 id |
| `safeBatchTransferFrom(...)` | 转移多个 id |
| `uri(uint256)` | 元数据模板 |

事件：`TransferSingle`、`TransferBatch`、`ApprovalForAll`、`URI`。

```bash
cast call $GAME "balanceOf(address,uint256)(uint256)" $YOU 7
cast call $GAME "uri(uint256)(string)" 7
```

`uri` 通常包含 `{id}`，需要用 64 位十六进制 id 替换。

---

## 6. ERC-2612 — permit（无 gas 授权）

不用 `approve` + `transferFrom`（两笔交易），所有者签署一条 EIP-712 消息，任何人代为提交：

```solidity
permit(owner, spender, value, deadline, v, r, s)
nonces(owner)
DOMAIN_SEPARATOR()
```

DAI 和 USDC 实现了它；USDT 没有。当 dApp 让你**签名**而不是发授权交易时，通常就是这个原因。

签名前先读 nonce —— permit 只对当前 nonce 有效：

```bash
cast call $TOKEN "nonces(address)(uint256)" $YOU
```

---

## 7. WETH — 包装以太

WETH9 是小型可读合约的经典例子：

```solidity
contract WETH9 {
    string public name = "Wrapped Ether";   // 槽 0
    string public symbol = "WETH";          // 槽 1
    uint8 public decimals = 18;             // 槽 2
    mapping(address => uint) public balanceOf;              // 槽 3
    mapping(address => mapping(address => uint)) allowance; // 槽 4

    function deposit() public payable;      // ETH → WETH
    function withdraw(uint wad) public;     // WETH → ETH
    function totalSupply() public view returns (uint);
}
```

不用 ABI，直接从存储读取：

```bash
# balanceOf(you) 位于 keccak256(abi.encode(you, 3))
SLOT=$(cast index address $YOU 3)
cast storage 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 $SLOT --rpc-url $RPC
```

WETH 无处不在：交易所路由自动包装 ETH，借贷市场用它作抵押，NFT 市场用它定价。

---

## 8. ERC-4626 — 代币化金库

金库持有一种底层 ERC-20，并发行代表索取权的**份额**。Yearn、Spark、Morpho 和多数收益产品都用它。

### 8.1 接口

| 函数 | 含义 |
|---|---|
| `asset()` | 底层代币 |
| `totalAssets()` | 金库管理的资产 |
| `totalSupply()` | 流通份额 |
| `convertToShares(uint256 assets)` | 估算份额 |
| `convertToAssets(uint256 shares)` | 估算资产 |
| `deposit(uint256 assets, address receiver)` | 存入，获得份额 |
| `redeem(uint256 shares, address receiver, address owner)` | 销毁份额，取出资产 |
| `previewDeposit` / `previewRedeem` | 含手续费的精确报价 |
| `maxDeposit` / `maxRedeem` | 限额（0 = 暂停） |

### 8.2 份额价格

```
每份价格（以资产计） = totalAssets() / totalSupply()
```

务必调整小数位：金库可能是 18 位，而资产是 6 位。

```bash
cast call $VAULT "asset()(address)"
cast call $VAULT "totalAssets()(uint256)"
cast call $VAULT "convertToAssets(uint256)(uint256)" 1000000000000000000
```

已验证示例 — Spark **sDAI**（`0x83F20F44975D03b1b09e64809B757c47f942BEeA`）：

```bash
cast call 0x83F20F44975D03b1b09e64809B757c47f942BEeA "asset()(address)"
# → 0x6B175474E89094C44Da98b954EedeAC495271d0F（DAI）
```

### 8.3 陷阱

- **捐赠 / 通胀攻击**：首个存款人可以通过捐赠资产操纵份额价格。检查金库是否使用虚拟份额或最小存款。
- **`convertTo*` 只是估算**，`preview*` 才精确。交易时用 preview。
- **提现队列**：流动性紧张时 `maxRedeem` 可能小于你的余额。
- **可升级金库**：份额背后的策略可以改变。检查管理员和实现。
- **份额小数位 ≠ 资产小数位。**

---

## 9. Uniswap — 交易对与资金池

### 9.1 V2 交易对

交易对是持有两种代币并遵循 `x * y = k` 的合约。

| 函数 | 含义 |
|---|---|
| `token0()` / `token1()` | 按地址排序的代币 |
| `getReserves()` | `(reserve0, reserve1, blockTimestampLast)` |
| `totalSupply()` | LP 代币 |
| `swap(amount0Out, amount1Out, to, data)` | 交易 |
| `skim(address)` / `sync()` | 强制余额与储备一致 |

已验证示例 — USDC/WETH 交易对 `0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc`：

```bash
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc "token0()(address)"
# → 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48（USDC）
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc "getReserves()(uint112,uint112,uint32)"
```

价格计算（token0 = USDC 6 位小数，token1 = WETH 18 位）：

```
1 WETH 的 USDC 价格 = (reserve0 / 10^6) / (reserve1 / 10^18)
                    = reserve0 * 10^12 / reserve1
```

### 9.2 V3 资金池

V3 用每个费率档位一个资金池取代交易对。

| 函数 | 含义 |
|---|---|
| `token0()` / `token1()` | 排序后的代币 |
| `fee()` | 以百分之一基点计（500 = 0.05%） |
| `tickSpacing()` | 粒度 |
| `slot0()` | `(sqrtPriceX96, tick, …)` |
| `liquidity()` | 活跃流动性 |
| `positions(tokenId)` | LP 仓位数据 |

已验证示例 — USDC/WETH 0.05% 池 `0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640`：

```bash
cast call 0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640 "fee()(uint256)"   # 500
cast call 0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640 "slot0()(uint160,int24,uint16,uint16,uint16,uint8,bool)"
```

```
价格（每个 token0 折合 token1）= (sqrtPriceX96 / 2^96)^2
```

`slot0` 在同一区块内可被操纵 —— 绝不要在交易中把它当作即时预言机。

### 9.3 路由合约

用户很少直接调用交易对。V2 Router（`0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D`）和 V3 SwapRouter 会包装 ETH、沿 `path` 路由，并强制 `amountOutMin` + `deadline`。解码 swap 交易时，读 **path** 和**最小输出** —— 滑点和 MEV 就在那里。

---

## 10. Aave — 借贷市场

Aave V3 池：`0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`。

| 函数 | 含义 |
|---|---|
| `supply(asset, amount, onBehalfOf, referralCode)` | 存入抵押品 |
| `borrow(asset, amount, interestRateMode, referralCode, onBehalfOf)` | 借款 |
| `repay(...)` / `withdraw(...)` | 平仓 |
| `getUserAccountData(user)` | 风险快照 |
| `getReservesList()` | 所有已上线资产 |

`getUserAccountData` 返回六个值，全部为**美元、8 位小数**：

```
(totalCollateralBase, totalDebtBase, availableBorrowsBase,
 liquidationThreshold, ltv, healthFactor)
```

`healthFactor < 1e18` 意味着可能被清算。

```bash
cast call 0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2 \
  "getUserAccountData(address)(uint256,uint256,uint256,uint256,uint256,uint256)" $YOU
```

**aToken** 是 rebasing 凭证：随着利息累积，其 `balanceOf` 每个区块都会增长。不要缓存余额并假设它仍然有效。

---

## 11. Safe — 多签钱包

Safe（原 Gnosis Safe）是 DAO 和财库的标准智能账户钱包。Safe 是一个指向单例实现的**代理**；所有者/阈值配置存放在代理的存储中。

| 函数（在 Safe 上） | 含义 |
|---|---|
| `getOwners()` | 签名者地址 |
| `getThreshold()` | 所需签名数 |
| `nonce()` | 已执行交易数 |
| `isOwner(address)` | 成员检查 |
| `getModulesPaginated(...)` | 已启用模块 |
| `execTransaction(...)` | 执行已确认交易 |

已验证单例 v1.3.0：`0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552`（`VERSION()` 返回 `1.3.0`）。

```bash
cast call $SAFE "getOwners()(address[])"
cast call $SAFE "getThreshold()(uint256)"
cast call $SAFE "nonce()(uint256)"
```

### 读取一笔 Safe 交易

Safe 交易是一个结构体：

```
to, value, data, operation, safeTxGas, baseGas, gasPrice,
gasToken, refundReceiver, signatures
```

`data` 字段是真正的调用。用 `cast 4byte-calldata` 解码，并核对 `to` 地址 —— 这就是签署多签提案前的验证方式。

**风险：** 启用的**模块**可以绕过阈值；`delegatecall` 操作会在 Safe 的存储中执行任意代码；阈值为 1 时，一把所有者私钥就足够。

---

## 12. ENS — 用名字代替地址

ENS 将人类可读名称映射到地址。注册表位于 `0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e`。

解析需要两次调用加一个哈希：

1. `node = namehash("vitalik.eth")` —— 对标签递归 keccak256。
2. `resolver = registry.resolver(node)`。
3. `address = resolver.addr(node)`。

```bash
cast namehash vitalik.eth
cast call 0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e "resolver(bytes32)(address)" $NODE
cast call $RESOLVER "addr(bytes32)(address)" $NODE
```

名字**不是**身份证明：任何人都能注册 `vitalik-eth.eth` 或同形异义字符。只相信你自己从注册表、在已知区块解析出的名字。

---

## 13. 访问控制模式

两种模式覆盖了大多数合约：

| 模式 | 读取 |
|---|---|
| `Ownable` | `owner()`、`transferOwnership`、`renounceOwnership` |
| `AccessControl` | `hasRole(bytes32,address)`、`getRoleAdmin(bytes32)`、`DEFAULT_ADMIN_ROLE` |

```bash
cast call $CONTRACT "owner()(address)"
cast call $CONTRACT "hasRole(bytes32,address)(bool)" $ROLE $ACCOUNT
```

还要检查：

- **Timelock**：`delay()`、`getMinDelay()`、`GRACE_PERIOD()`。
- **多签**：`getThreshold()`（Safe）。
- **可暂停**：`paused()`。
- **可升级**：EIP-1967 实现槽。

`owner()` 指向普通 EOA 的合约就是单点信任，代码再漂亮也一样。

---

## 14. 已验证地址簿

以下地址均已在主网验证（存在代码、调用成功）：

| 合约 | 地址 |
|---|---|
| WETH9 | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` |
| DAI | `0x6B175474E89094C44Da98b954EedeAC495271d0F` |
| USDC（代理） | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` |
| USDT | `0xdAC17F958D2ee523a2206206994597C13D831ec7` |
| Uniswap V2 Router02 | `0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D` |
| Uniswap V2 USDC/WETH 交易对 | `0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc` |
| Uniswap V3 USDC/WETH 0.05% 池 | `0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640` |
| Uniswap V3 工厂 | `0x1F98431c8aD98523631AE4a59f267346ea31F984` |
| Aave V3 池 | `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2` |
| Safe 单例 v1.3.0 | `0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552` |
| Safe 代理工厂 | `0xa6B71E26C5e0845f74c812102Ca7114b6a896AB2` |
| ENS 注册表 | `0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e` |
| Multicall3 | `0xcA11bde05977b3631167028862bE2a173976CA11` |
| Spark sDAI（ERC-4626） | `0x83F20F44975D03b1b09e64809B757c47f942BEeA` |

> 地址是代码，不是承诺。使用前重新核对，并阅读每个代理背后的实现。

---

## 15. 每个标准的阅读清单

### ERC-20

- [ ] `decimals()` —— USDC/USDT 是 6，WETH/DAI 是 18
- [ ] `totalSupply()` 和你的 `balanceOf`
- [ ] `allowance(you, spender)` —— 不用就撤销
- [ ] 转账限制：黑名单、暂停、手续费、rebasing
- [ ] 源代码已验证？是代理吗？

### ERC-721

- [ ] `ownerOf`（可能 revert）和 `tokenURI`
- [ ] 元数据托管方 —— 是否不可变？
- [ ] `isApprovedForAll` —— 哪个操作者能转移你的 NFT？
- [ ] 版税是否强制（或没有）

### ERC-4626

- [ ] `asset()`、`totalAssets()`、`totalSupply()`
- [ ] 份额价格与小数位
- [ ] `maxDeposit` / `maxRedeem` —— 金库是否暂停？
- [ ] 手续费、可升级性、策略风险

### Uniswap

- [ ] `token0` / `token1` 的顺序
- [ ] 固定区块的储备或 `slot0`
- [ ] 费率档位与滑点
- [ ] 路由 path 与 `amountOutMin`

### Aave

- [ ] `getUserAccountData` —— 健康因子
- [ ] 抵押资产与债务资产
- [ ] 清算阈值与 LTV

### Safe

- [ ] `getOwners()` 和 `getThreshold()`
- [ ] 模块与 guard
- [ ] 解码 `data` 并核对 `to`

### ENS

- [ ] 本地计算 `namehash`
- [ ] 从注册表读取 `resolver()`
- [ ] 在已知区块读取 `addr()`

---

## 下一步

- [阅读以太坊智能合约](reading-ethereum-smart-contracts.md) —— 四个层次、代理、存储与日志。
- [示例](../../examples/) —— 用 viem、ethers、web3.py 和 cast 运行读取。
- [图解](../../diagrams/) —— 一眼看懂架构。

### 许可证

MIT —— 可自由使用、分享和改编，需注明出处。
