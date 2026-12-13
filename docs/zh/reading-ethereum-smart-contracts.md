# 阅读以太坊智能合约 — 完整实用指南

> **难度：** 入门 → 进阶 · **网络：** 以太坊主网（示例适用于任何 EVM 链） · **最后更新：** 2026

智能合约不是黑盒。它做的一切都是公开的：字节码、存储（storage）、它发出的每一个事件，以及每次函数调用的精确结果。唯一不在链上的东西，是 Solidity 源代码和 ABI —— 它们是开发者发布的便利，由区块浏览器验证。

本指南教你从四个层面阅读合约，从最方便到最原始：

1. **源代码** —— 区块浏览器上已验证的 Solidity。
2. **ABI 与调用** —— `eth_call`、函数选择器、calldata、返回值。
3. **字节码** —— 反汇编、反编译、代理合约识别。
4. **状态** —— 存储槽、日志与事件。

读完之后，你将能不依赖任何网站，回答这些问题：*"这个代币真的持有我的余额吗？"*、*"我调用这个代理时，真正执行的是哪个合约？"*、*"这笔交易到底做了什么？"*

<p align="center"><img src="../../diagrams/layers.svg" alt="阅读合约的四个层次：源代码、ABI 与调用、字节码、状态与日志" width="800"></p>

---

## 目录

1. [为什么阅读合约很重要](#1-为什么阅读合约很重要)
2. [心智模型](#2-心智模型)
3. [第一层 — 阅读已验证的源代码](#3-第一层--阅读已验证的源代码)
4. [第二层 — ABI、选择器与 eth_call](#4-第二层--abi选择器与-eth_call)
5. [第三层 — 阅读字节码与识别代理](#5-第三层--阅读字节码与识别代理)
6. [第四层 — 直接读取存储](#6-第四层--直接读取存储)
7. [可升级合约与 EIP-1967](#7-可升级合约与-eip-1967)
8. [事件与日志](#8-事件与日志)
9. [工具箱](#9-工具箱)
10. [实用配方](#10-实用配方)
11. [安全陷阱](#11-安全陷阱)
12. [10 步阅读清单](#12-10-步阅读清单)
13. [术语表](#13-术语表)
14. [延伸阅读](#14-延伸阅读)

---

## 1. 为什么阅读合约很重要

每一次与以太坊的交互，都是你即将签名的一次函数调用。钱包和 dApp 会给你一个友好的摘要，但那个摘要是**它们**生成的。真相在链上。

阅读合约让你能够：

- **在签名前验证** dApp 将做什么：调用哪个合约、传什么参数、能对你的资金做什么。
- **在买入前审计代币**：真实供应量、真实持仓、转账限制、铸币权限、黑名单、手续费。
- **调查事件**：交易为什么回滚、漏洞盗走了什么、资金流向哪里。
- **构建集成**而不靠猜测：精确的 ABI、正确的 decimals、正确的代理地址。
- **保护自己**：识别假代币、蜜罐、相似地址和恶意授权。

最重要的原则：**链是真相的来源；区块浏览器、钱包和 RPC 提供商只是它的便捷视图** —— 而视图会说谎。

---

## 2. 心智模型

### 2.1 合约究竟是什么

一个以太坊账户只有两种：

| 类型 | 有代码？ | 由谁控制 |
|---|---|---|
| 外部拥有账户（EOA） | 否 | 私钥 |
| 合约账户 | 是 | 它自己的代码 |

合约账户恰好有四个属性：

```
address   0x...            （20 字节，由部署者 + nonce 或 CREATE2 盐确定）
balance   uint256          （ETH，单位为 wei）
nonce     uint64           （此合约创建的合约数量）
code      bytes            （不可变字节码）
storage   mapping(slot => 32-byte word)   ← 大多数人从不查看的部分
```

没有"对象"、没有字段、没有数据库行。只有**代码**和一个扁平的、包含 **2²⁵⁶ 个存储槽**的数组，每槽 32 字节。Solidity 的"变量"只是编译器分配槽位的约定。

### 2.2 ABI 不在链上

**应用二进制接口（ABI）** 是描述合约函数、参数和返回类型的 JSON。它**不**存储在链上（有时会出现在源代码或元数据里）。EVM 只理解字节码：一次调用是 `地址 + calldata`，而 calldata 以 4 字节的**函数选择器**开头。

这意味着：

- 如果你有 ABI，读取很容易。
- 如果没有，你仍然可以读 —— 自己计算选择器，或直接读取原始存储。

### 2.3 `eth_call` 与交易

<p align="center"><img src="../../diagrams/call-flow.svg" alt="eth_call 只读不改变状态；交易会永久改变状态" width="800"></p>

| | `eth_call` | 交易 |
|---|---|---|
| 改变状态 | 否 | 是 |
| 消耗 gas | 否（但有模拟用的 gas 上限） | 是 |
| 需要签名 | 否 | 是 |
| 返回数据 | 是 | 只能通过事件/收据 |
| 由谁执行 | 你的 RPC 节点，本地 | 每个节点，永久 |

`eth_call` 是所有"读取"函数的工作方式。即使是改变状态的函数，也可以用 `eth_call` 模拟，看它是否回滚、会返回什么 —— 钱包就是这样估算 gas 的，而你也应该在签名前这样测试每笔交易。

### 2.4 区块标签

`eth_call` / `eth_getStorageAt` 的第二个参数是区块标签：

- `latest` —— 链头；可能被重组。
- `safe` / `finalized` —— 对金融决策安全得多。
- `pending` —— mempool 视图；不确定。
- 十六进制数字 —— 历史状态（需要归档节点）。

> **经验法则：** 记账用 `finalized`，用户体验用 `latest`，永远不要相信单次 `pending` 读取。

---

## 3. 第一层 — 阅读已验证的源代码

### 3.1 去哪里看

| 浏览器 | 优势 |
|---|---|
| [Etherscan](https://etherscan.io) | 覆盖最广、"Read/Write as Proxy" 标签页、API |
| [Blockscout](https://eth.blockscout.com) | 开源、可自托管、API 良好 |
| [Sourcify](https://sourcify.dev) | 去中心化验证、完全/部分匹配 |
| [Routescan](https://routescan.io) | 多链 |
| [Dedaub](https://app.dedaub.com) | 针对**未验证**合约的反编译器 |

在 Etherscan 上，**Contract** 标签页告诉你源代码是否已验证。绿色对勾 = 已验证；黄色警告意味着字节码与公布的源代码**不匹配**，此时源代码只是装饰，不是真相。

### 3.2 "已验证"到底意味着什么

验证会用**完全相同**的编译器版本、优化设置、EVM 版本和构造函数参数重新编译源代码，然后把生成的字节码与部署的字节码比较。

- **精确匹配**（Etherscan）/ **完全匹配**（Sourcify）：逐字节相等，包括元数据。最强保证。
- **部分 / 相似匹配**：除元数据或库占位符外字节码相同。通常可以，但要读差异。
- 未验证：你只有字节码。见[第三层](#5-第三层--阅读字节码与识别代理)。

### 3.3 如何阅读源代码

按这个顺序读：

1. **`pragma` 与 import** —— Solidity 版本、OpenZeppelin 版本。旧的 `pragma`（<0.8）意味着没有内置溢出检查。
2. **继承链** —— `contract X is Y, Z`。行为常常在基类合约里。
3. **状态变量** —— 尤其是 `mapping`、`owner`、`paused`、`blacklist`、`fee`、`implementation`。
4. **构造函数 / `initialize`** —— 谁获得 `owner`？是代理吗？`initializer` 有保护吗？
5. **外部函数** —— 公开 API。注意 `onlyOwner`、`whenNotPaused`、`nonReentrant` 修饰符。
6. **对其他合约的 `external` / `public` 调用** —— 这些才是重要的"副作用"。
7. **带任意目标的 `delegatecall` / `call`** —— 危险信号，除非被严格约束。
8. **事件** —— 合约承诺记录什么。
9. **`selfdestruct` / 升级钩子** —— 逻辑能被替换吗？

### 3.4 Etherscan 的 "Read Contract" 标签页

这个标签页是 `eth_call` 的界面。每个函数都有输入框和 **Query** 按钮。读单个值最快，但是：

- 它在 Etherscan 自己的节点上执行 —— 你在信任他们。
- 对代理合约，必须选择 **Read as Proxy** 才能使用实现的 ABI。
- 有些函数返回原始整数（wei、代币基础单位）；你必须应用 `decimals()`。

### 3.5 当源代码缺失时

未验证合约很常见。你仍有选择：

```bash
# 1. 查看字节码
cast code 0xCONTRACT --rpc-url $RPC

# 2. 查找最小代理（EIP-1167）
cast code 0xCONTRACT --rpc-url $RPC | grep -o "363d3d373d3d3d363d73[0-9a-f]\{40\}"

# 3. 读取 EIP-1967 实现槽
cast storage 0xCONTRACT 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC

# 4. 反编译
#    - https://app.dedaub.com
#    - heimdall-rs:  heimdall decompile 0xCONTRACT --rpc-url $RPC
#    - Panoramix（旧版）
```

反编译代码永远不如源代码，但通常足以识别代理的函数选择器和存储布局。

---

## 4. 第二层 — ABI、选择器与 `eth_call`

### 4.1 函数选择器

选择器是 `keccak256("name(type1,type2,...)")` 的前 4 个字节：

```
balanceOf(address)          → 0x70a08231
transfer(address,uint256)   → 0xa9059cbb
approve(address,uint256)    → 0x095ea7b3
allowance(address,address)  → 0xdd62ed3e
totalSupply()               → 0x18160ddd
decimals()                  → 0x313ce567
symbol()                    → 0x95d89b41
name()                      → 0x06fdde03
getReserves()               → 0x0902f1ac
owner()                     → 0x8da5cb5b
implementation()            → 0x5c60da1b
tokenURI(uint256)           → 0xc87b56dd
```

计算任意选择器：

```bash
cast sig "balanceOf(address)"
cast 4byte 0x70a08231          # 在 4byte.directory 上反查
cast 4byte-calldata 0x70a08231000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045
```

### 4.2 Calldata 布局

参数经过 ABI 编码，接在选择器后面，每个填充到 32 字节：

```
0x70a08231                                                          ← 选择器
000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045    ← 地址（左侧填充）
```

动态类型（数组、`bytes`、`string`）编码为偏移量 + 长度 + 数据。你很少需要手工编码；交给库处理。

### 4.3 用 curl 发原始 `eth_call`

不需要库，不需要 ABI 文件 —— 只用 JSON-RPC：

```bash
RPC=https://ethereum-rpc.publicnode.com
USDC=0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
VITALIK=0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045

# balanceOf(VITALIK)
curl -s -X POST "$RPC" -H 'content-type: application/json' -d "{
  \"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"eth_call\",
  \"params\":[{
    \"to\":\"$USDC\",
    \"data\":\"0x70a08231000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045\"
  },\"latest\"]
}"
# → {"result":"0x0000000000000000000000000000000000000000000000000000000ba43b7400"}
```

解码十六进制，除以 `10^decimals`（USDC 有 6 位小数）→ `50.000000000` USDC。注意同一个调用在不同区块返回不同结果 —— 永远记录区块号。

### 4.4 用 viem 在 TypeScript 中读取

```ts
import { createPublicClient, http, parseAbi, formatUnits } from "viem";
import { mainnet } from "viem/chains";

const client = createPublicClient({
  chain: mainnet,
  transport: http("https://ethereum-rpc.publicnode.com"),
});

const USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48";
const user = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045";

const erc20 = parseAbi([
  "function name() view returns (string)",
  "function symbol() view returns (string)",
  "function decimals() view returns (uint8)",
  "function totalSupply() view returns (uint256)",
  "function balanceOf(address) view returns (uint256)",
]);

const [symbol, decimals, raw] = await Promise.all([
  client.readContract({ address: USDC, abi: erc20, functionName: "symbol" }),
  client.readContract({ address: USDC, abi: erc20, functionName: "decimals" }),
  client.readContract({ address: USDC, abi: erc20, functionName: "balanceOf", args: [user] }),
]);

console.log(symbol, formatUnits(raw, decimals)); // USDC 50
```

### 4.5 用 ethers v6 读取

```js
import { JsonRpcProvider, Contract, formatUnits } from "ethers";

const provider = new JsonRpcProvider("https://ethereum-rpc.publicnode.com");
const abi = [
  "function symbol() view returns (string)",
  "function decimals() view returns (uint8)",
  "function balanceOf(address) view returns (uint256)",
];
const usdc = new Contract("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", abi, provider);

const [symbol, decimals, raw] = await Promise.all([
  usdc.symbol(),
  usdc.decimals(),
  usdc.balanceOf("0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"),
]);
console.log(symbol, formatUnits(raw, decimals));
```

### 4.6 用 web3.py 在 Python 中读取

```python
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("https://ethereum-rpc.publicnode.com"))
USDC = Web3.to_checksum_address("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48")

abi = [
    {"constant": True, "inputs": [{"name": "a", "type": "address"}],
     "name": "balanceOf", "outputs": [{"name": "", "type": "uint256"}],
     "stateMutability": "view", "type": "function"},
    {"constant": True, "inputs": [], "name": "decimals",
     "outputs": [{"name": "", "type": "uint8"}],
     "stateMutability": "view", "type": "function"},
]

usdc = w3.eth.contract(address=USDC, abi=abi)
raw = usdc.functions.balanceOf("0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045").call()
print(raw / 10 ** usdc.functions.decimals().call())
```

### 4.7 在签名前模拟写操作

即将发送的交易可以模拟：

```ts
const { request } = await client.simulateContract({
  account: user,
  address: USDC,
  abi: parseAbi(["function transfer(address,uint256) returns (bool)"]),
  functionName: "transfer",
  args: ["0x...", 1_000_000n],
});
// request 是经 eth_call 验证过的确切交易；仍需签名
```

```bash
cast call $USDC "transfer(address,uint256)(bool)" 0xRecipient 1000000 \
  --from 0xYou --rpc-url $RPC
```

如果模拟回滚，真实交易也会回滚（除非模拟与打包之间状态发生变化）。

---

## 5. 第三层 — 阅读字节码与识别代理

### 5.1 字节码告诉你什么

```bash
cast code 0xCONTRACT --rpc-url $RPC | head -c 200
```

- 以 `0x6080604052...` 开头 —— 普通的 Solidity 部署。
- 以 `0x363d3d373d3d3d363d73...` 开头 —— **EIP-1167 最小代理**；`...363d73` 之后的 20 字节是实现地址。
- 以 **CBOR 元数据块**（`a264697066735822...`）结尾 —— 包含元数据的 IPFS/bzzr 哈希，可用于匹配源代码。

### 5.2 为什么代理比其他一切更重要

大多数大型合约（USDC、USDT、Uniswap、Aave、多数 DeFi）都是**代理**。你调用的地址通过 `delegatecall` 把执行转发给实现合约。后果：

- Etherscan 上的 ABI 可能属于**代理**，而不是逻辑。
- 在代理地址读取状态是正确的（存储在代理处）。
- 逻辑可以**升级**，所以今天安全的合约明天未必安全。

### 5.3 找到实现地址

```bash
cast implementation 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 --rpc-url $RPC
# → 0x43506849d7c04f9138d1a2050bbf3a0c054402dd（USDC 实现）

cast admin 0x... --rpc-url $RPC          # EIP-1967 管理员
```

手动读取 EIP-1967 槽：

```bash
cast storage 0xCONTRACT \
  0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc \
  --rpc-url $RPC
# 最后 20 字节 = 实现地址
```

常见代理模式：

| 模式 | 如何找到实现 |
|---|---|
| 透明代理 | EIP-1967 实现槽；管理员在管理员槽中 |
| UUPS（EIP-1822） | 同一槽位，升级逻辑在实现中 |
| 信标代理 | EIP-1967 信标槽 → 在信标上调用 `implementation()` |
| 最小代理（EIP-1167） | 地址嵌入在运行时代码中 |
| 钻石（EIP-2535） | `facets()` 返回 facet 地址与选择器 |

> **阅读任何 DeFi 合约时：** 先解析实现，再读取实现的 ABI，最后在代理地址读取状态。

---

## 6. 第四层 — 直接读取存储

存储是真相所在。即使没有 ABI 也能读，而且这是检查某些内部值的唯一方法。

### 6.1 槽模型

- 2²⁵⁶ 个槽，每槽 32 字节。
- Solidity 按**声明顺序**从槽 0 开始分配。
- 小于 32 字节的变量在放得下时**打包**进同一槽。
- `constant` 和 `immutable` 变量不在存储中（`immutable` 在代码中）。

```solidity
contract Example {
    uint256 a;        // 槽 0
    address b;        // 槽 1（20 字节）
    uint8   c;        // 槽 1（与 b 共享，偏移 20）
    bool    d;        // 槽 1（偏移 21）
    uint256[] arr;    // 槽 2（长度），元素在 keccak256(2) + i
    mapping(address => uint256) bal; // 槽 3
}
```

<p align="center"><img src="../../diagrams/storage.svg" alt="Solidity 存储槽、打包与 keccak 派生的映射键" width="800"></p>

### 6.2 映射与数组

存储中没有"查找"；编译器会做哈希：

```
mapping 值槽 = keccak256(abi.encode(key, mappingSlot))
数组元素槽 = keccak256(abi.encode(arraySlot)) + index
数组长度   = arraySlot
```

```bash
# WETH9: name=0, symbol=1, decimals=2, balanceOf=3, allowance=4
cast index address 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 3
cast storage 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 <computed-slot> --rpc-url $RPC
# → WETH 余额（wei）
```

或者让库来计算：

```ts
import { keccak256, encodeAbiParameters } from "viem";
const slot = keccak256(
  encodeAbiParameters(
    [{ type: "address" }, { type: "uint256" }],
    [user, 3n]
  )
);
const raw = await client.getStorageAt({ address: WETH, slot });
```

### 6.3 读取槽不会告诉你类型

一个 32 字节的字可能是 `uint256`、两个打包的地址、一个字符串，或一个长度。你必须知道布局。三个来源，按可信度排序：

1. 已验证的源代码（最佳）。
2. 项目发布的 `solc --storage-layout` 输出。
3. 逆向工程（反编译器 + 槽的使用方式）。

### 6.4 字符串与字节

- **短**（< 32 字节）：在槽中存为 `data | (length * 2)`。
- **长**：槽保存 `length * 2 + 1`；数据在 `keccak256(slot)`。

这就是为什么通过 ABI 读取 `name()` / `symbol()` 比从存储读取更安全。

### 6.5 存储证明

`eth_getProof` 返回针对某个区块状态根的一个存储槽的 Merkle–Patricia 证明。对无法信任 RPC 的桥和轻客户端很有用：

```bash
cast proof 0xCONTRACT <slot> --rpc-url $RPC
```

---

## 7. 可升级合约与 EIP-1967

### 7.1 标准槽

<p align="center"><img src="../../diagrams/proxy.svg" alt="代理将执行转发给实现，存储仍留在代理地址" width="800"></p>

EIP-1967 定义了固定槽，让工具能在不发生冲突的情况下找到代理内部数据：

```
implementation: 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc
admin:          0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103
beacon:         0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50
```

它们是 `keccak256("eip1967.proxy.implementation") - 1` 等，选择得使它们实际上不可能与编译器分配的普通槽冲突。

### 7.2 读取一个可升级代币（USDC）

```bash
# 1. 它是代理吗？
cast implementation 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 --rpc-url $RPC

# 2. 在 Etherscan 上读取实现的 ABI（"Read as Proxy" 标签页）
# 3. 在代理地址读取余额
cast call 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  "balanceOf(address)(uint256)" 0xYou --rpc-url $RPC
```

### 7.3 可能出什么问题

- **透明代理中的函数选择器冲突**（通过将管理员调用分开路由来解决）。
- **UUPS 中的存储冲突**：实现添加变量时发生。
- **恶意升级**：管理员可以把逻辑换成抽取资金的合约。检查 `admin` / `owner`，看它是多签还是时间锁。
- **未初始化的实现**：有时可以直接对实现调用 `initialize()`。
- **信标升级**会一次性改变许多代理的逻辑。

> **经验法则：** 如果合约可升级，它的当前行为就不是保证。看看谁可以升级、多快能升级。

---

## 8. 事件与日志

### 8.1 日志如何工作

每次 `emit` 写入一条日志：

```
address   发出日志的合约
topics[]  topic[0] = keccak256(事件签名)；topic[1..3] = indexed 参数
data      非 indexed 参数，ABI 编码
```

事件签名形如 `Transfer(address,address,uint256)` —— **没有空格，没有参数名**。

```bash
cast keccak "Transfer(address,address,uint256)"
# 0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef

cast keccak "Approval(address,address,uint256)"
# 0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925
```

### 8.2 查询日志

```bash
cast logs --address 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  "Transfer(address,address,uint256)" \
  --from-block 20000000 --to-block 20001000 --rpc-url $RPC
```

原始 JSON-RPC：

```json
{
  "jsonrpc": "2.0", "id": 1, "method": "eth_getLogs",
  "params": [{
    "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
    "fromBlock": "0x1312D00",
    "toBlock": "latest",
    "topics": [
      "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",
      null,
      "0x000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045"
    ]
  }]
}
```

`null` 表示"任意"。第三个 topic 按接收者过滤。注意 ERC-721 的 `Transfer` 有**三个** indexed 参数（from、to、tokenId），所以它有 4 个 topic 且**没有 data**；而 ERC-20 的 `Transfer` 有 3 个 topic 和一个 32 字节的 data 字段。

### 8.3 为什么日志是最好的审计线索

- 不可变且查询成本低。
- `eth_getLogs` 在某个区间内可以在不重放调用的情况下重建每一次余额变化。
- 索引器（The Graph、Ponder、Subsquid）都建立在日志之上。

但是：日志可能被**重组**。在把日志视为永久之前，等待足够确认（`finalized`）。

---

## 9. 工具箱

### 9.1 Foundry `cast` —— 最快的 CLI

```bash
# 状态
cast balance 0xYou
cast nonce 0xYou
cast code 0xContract
cast storage 0xContract 0

# 调用
cast call 0xUSDC "symbol()(string)"
cast call 0xUSDC "balanceOf(address)(uint256)" 0xYou
cast call 0xPool "getReserves()(uint112,uint112,uint32)"

# 交易检查
cast tx 0xHASH
cast receipt 0xHASH
cast run 0xHASH            # 带 trace 在本地重放交易
cast 4byte 0xa9059cbb
cast sig "transfer(address,uint256)"
```

### 9.2 JavaScript / TypeScript

- **viem** —— 类型化、可 tree-shake，非常适合 `readContract` / `simulateContract`。
- **ethers v6** —— 成熟，`Contract` + `JsonRpcProvider`。
- **web3.js** —— 旧但广泛使用。

### 9.3 Python

- **web3.py** —— 标准选择。
- **eth-abi / eth-utils** —— 不需要节点即可编码/解码。
- **ape / brownie** —— 带 trace 的框架。

### 9.4 浏览器与模拟器

| 工具 | 用途 |
|---|---|
| Etherscan "Read/Write Contract" | 快速读取单个值 |
| Tenderly | 用完整 trace 和状态覆盖模拟任意调用 |
| Dedaub | 反编译未验证的字节码 |
| 4byte.directory | 选择器 → 签名反查 |
| Sourcify | 去中心化源代码验证 |
| Revoke.cash | 检查并撤销授权 |
| Blockchair / otterscan | trace 可视化 |

### 9.5 RPC 端点

公共端点（限速、**不可信**）：

```
https://ethereum-rpc.publicnode.com
https://eth.llamarpc.com
https://cloudflare-eth.com
https://rpc.ankr.com/eth
```

认真做事请用自己的节点（Reth、Nethermind、Erigon）或付费提供商（Alchemy、Infura、QuickNode、Ankr）—— 并对关键值至少在两个提供商之间交叉验证。

---

## 10. 实用配方

### 10.1 正确读取 ERC-20 代币

```ts
const token = { address: "0x..." as const };

const [name, symbol, decimals, supply, balance] = await Promise.all([
  read("name"), read("symbol"), read("decimals"), read("totalSupply"),
  read("balanceOf", [user]),
]);

console.log({
  name, symbol,
  humanSupply: formatUnits(supply, decimals),
  humanBalance: formatUnits(balance, decimals),
});
```

**永远**检查 `decimals()`。USDC/USDT 用 6，WETH/DAI 用 18。除以错误的 10 的幂是最常见的读取 bug。

### 10.2 检查授权（approval 风险）

```bash
cast call $USDC "allowance(address,address)(uint256)" 0xYou 0xSpender --rpc-url $RPC
```

如果值是 `2^256-1`（`0xffff...`），该 spender 可以转走你的**全部**代币。在 [revoke.cash](https://revoke.cash) 撤销不用的授权。

### 10.3 读取 NFT

```bash
cast call $NFT "ownerOf(uint256)(address)" 1
cast call $NFT "tokenURI(uint256)(string)" 1
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd   # ERC-721
```

`tokenURI` 常返回 `ipfs://...` 或 `data:application/json;base64,...`。在链下解码；URI 不是元数据本身。

### 10.4 读取 Uniswap V2 池子

```bash
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc \
  "getReserves()(uint112,uint112,uint32)" --rpc-url $RPC
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc \
  "token0()(address)" --rpc-url $RPC
```

`token0/token1` 的顺序按地址排序，不按符号。价格 = `reserve1 / reserve0`，再按代币 decimals 调整。

### 10.5 解码你即将签名的交易

```bash
# 1. 调用了什么？
cast 4byte-calldata 0xa9059cbb000000000000000000000000...

# 2. 模拟它
cast call $TOKEN "transfer(address,uint256)(bool)" 0xRecipient 1000000 \
  --from 0xYou --rpc-url $RPC

# 3. 查看过去交易的 trace
cast run 0xHASH --rpc-url $RPC
```

### 10.6 用 Multicall3 批量读取

`0xcA11bde05977b3631167028862bE2a173976CA11` 部署在 100 多条链上。一次 `eth_call` 可以聚合几十次读取 —— 往返次数大幅减少，且基于同一个区块：

```ts
import { multicall } from "viem/actions";
const results = await multicall(client, { contracts: [...] });
```

---

## 11. 安全陷阱

### 11.1 信任 RPC

`eth_call` 由你选择的节点执行。恶意节点可以返回伪造结果。缓解方法：

- 高风险读取使用多个独立提供商。
- 比较区块号和链 ID（`eth_chainId`）。
- 用 `eth_getProof` + 可信状态根获得密码学保证。
- 尽可能运行自己的节点。

### 11.2 假代币与相似地址

任何人都可以部署一个名为 `USDC`、18 位小数的代币。检查**合约地址**，而不是名字：

```
真实 USDC:  0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
假 USDC:    0xA0b86991...eB0cE3606eB49  （只差一个字符）
```

地址投毒攻击会从与真实交易对手首/尾字符匹配的地址发送小额转账。永远比较**完整**地址，或使用已保存的联系人列表。

### 11.3 蜜罐

代币可以让你买入但阻止转出。读取 `balanceOf` 什么也证明不了。测试方法：

- 从你的地址模拟 `transfer`（`cast call ... --from you`）。
- 在源代码中查找 `blacklist`、`_isBlacklisted`、`maxTxAmount`、`tradingEnabled` 等标志。
- 查看持有者转账历史：大量买入、零卖出，就要警惕。

### 11.4 可升级合约的 rug pull

代理的 `admin`/`owner` 可以把实现换成抽取资金的合约。永远读取：

```bash
cast admin $PROXY
cast implementation $PROXY
```

如果管理员是 EOA（普通地址）而不是多签/时间锁，合约就是单一信任点。

### 11.5 误导性 ABI / 选择器冲突

两个函数可以因不同签名共享同一个选择器（罕见但可能）。已验证源代码和选择器检查能保护你；反编译得到的 ABI 可能出错。

### 11.6 模拟与打包之间的状态变化

在区块 N 的 `eth_call` 不保证在区块 N+1 成功。滑点、抢跑和 MEV 会改变结果。使用 deadline 和滑点限制，并在 `latest` 模拟。

### 11.7 虚假的"已验证"声明

验证证明的是*源代码与字节码匹配*，而不是源代码安全。已验证合约仍可能恶意、有 bug 或是蜜罐。读源代码；不要只相信对勾。

### 11.8 decimals 与单位混淆

- ETH：18 位小数。
- USDC/USDT：6 位。
- 有些代币是 0、2、8 甚至 24 位小数。
- `balanceOf` 返回基础单位，永远不是"美元"。

---

## 12. 10 步阅读清单

在与任何合约交互之前：

1. **确认地址** —— 完整的 42 个字符，来自官方来源，而不是搜索结果。
2. **检查链** —— `eth_chainId`；Goerli 上的合约不是主网的那个。
3. **已验证吗？** —— 优先精确匹配；读源代码。
4. **是代理吗？** —— 读取 EIP-1967 实现槽；获取实现的 ABI。
5. **读取状态变量** —— owner/admin、paused、手续费、黑名单、implementation。
6. **读取你要调用的函数** —— 参数、修饰符、外部调用。
7. **模拟** —— 用你自己的地址做 `eth_call` / `simulateContract`。
8. **检查授权** —— `allowance(you, spender)`；撤销不需要的。
9. **检查事件** —— 这个合约是否发出过可疑活动？
10. **记录区块号** —— 每次读取只在特定区块有效。

---

## 13. 术语表

| 术语 | 含义 |
|---|---|
| **ABI** | 描述合约函数与类型的 JSON；不存储在链上 |
| **Selector** | `keccak256(signature)` 的前 4 字节；标识一个函数 |
| **Calldata** | 随调用发送的编码参数 |
| **`eth_call`** | 对节点的只读执行，不改变状态 |
| **Storage slot** | 合约存储中的 32 字节单元；共 2²⁵⁶ 个 |
| **Proxy** | 通过 `delegatecall` 转发到实现并保留存储的合约 |
| **EIP-1967** | 代理实现/管理员/信标的标准化存储槽 |
| **EIP-1167** | 内嵌实现地址的最小代理字节码 |
| **Log / event** | 合约发出的只追加记录 |
| **Topic** | 日志中 indexed 的 32 字节字段；`topic[0]` 是事件签名哈希 |
| **Reorg** | 链重组，可能使近期状态/日志失效 |
| **Multicall** | 把多次调用聚合成一次 `eth_call` |
| **Honeypot** | 允许买入但阻止卖出的代币 |

> **下一章：** [以太坊标准合约](standard-contracts.md) —— ERC-20、NFT、金库、交易所、借贷、Safe 与 ENS，附已验证地址和每个标准的阅读清单。

---

## 14. 延伸阅读

- Ethereum Yellow Paper —— EVM 的正式规范。
- Solidity 文档 —— *Layout of State Variables in Storage*。
- EIP-1967 —— Proxy Storage Slots。
- EIP-1167 —— Minimal Proxy Contract。
- EIP-2535 —— Diamonds。
- EIP-4626 —— Tokenized Vaults（阅读合约的绝佳案例）。
- viem 文档 —— `readContract`、`simulateContract`、`multicall`。
- Foundry Book —— `cast` 参考。
- Sourcify 文档 —— 验证的内部机制。

---

### 许可证

MIT —— 可自由使用、分享和改编，需注明出处。
