# خواندن قراردادهای هوشمند اتریوم — راهنمای کامل کاربردی

> **سطح:** مقدماتی تا متوسط · **زنجیره:** اتریوم مِین‌نت (مثال‌ها روی هر زنجیره سازگار با EVM کار می‌کنند) · **آخرین به‌روزرسانی:** ۲۰۲۶

قرارداد هوشمند یک جعبه سیاه نیست. هر کاری که انجام می‌دهد عمومی است: بایت‌کدش، حافظه‌اش (storage)، هر رویدادی که تا حالا منتشر کرده، و نتیجه دقیق هر فراخوانی تابع. تنها چیزی که روی زنجیره نیست، کد منبع Solidity و ABI آن است — این دو، تسهیلاتی هستند که توسعه‌دهنده منتشر می‌کند و اکسپلورر تأیید می‌کند.

این راهنما به شما یاد می‌دهد قرارداد را از چهار لایه بخوانید، از راحت‌ترین تا خام‌ترین:

۱. **کد منبع** — Solidity تأییدشده روی اکسپلوررها.
۲. **ABI و فراخوانی‌ها** — `eth_call`، انتخابگر تابع، calldata، مقادیر بازگشتی.
۳. **بایت‌کد** — دیس‌اسمبلی، دی‌کامپایل، تشخیص پروکسی.
۴. **وضعیت (State)** — اسلات‌های storage، لاگ‌ها و رویدادها.

در پایان می‌توانید به سؤال‌هایی مثل «آیا این توکن واقعاً موجودی من را نگه می‌دارد؟»، «وقتی این پروکسی را صدا می‌زنم کدام قرارداد واقعاً اجرا می‌شود؟» و «این تراکنش واقعاً چه کاری می‌کند؟» بدون اعتماد به یک وب‌سایت پاسخ دهید.

<p align="center"><img src="../../diagrams/layers.svg" alt="چهار لایه خواندن قرارداد: کد منبع، ABI و فراخوانی، بایت‌کد، وضعیت و لاگ‌ها" width="800"></p>

---

## فهرست مطالب

1. [چرا خواندن قرارداد مهم است](#۱-چرا-خواندن-قرارداد-مهم-است)
2. [مدل ذهنی](#۲-مدل-ذهنی)
3. [لایه ۱ — خواندن کد منبع تأییدشده](#۳-لایه-۱--خواندن-کد-منبع-تأییدشده)
4. [لایه ۲ — ABI، انتخابگرها و `eth_call`](#۴-لایه-۲--abi-انتخابگرها-و-eth_call)
5. [لایه ۳ — خواندن بایت‌کد و تشخیص پروکسی](#۵-لایه-۳--خواندن-بایتکد-و-تشخیص-پروکسی)
6. [لایه ۴ — خواندن مستقیم storage](#۶-لایه-۴--خواندن-مستقیم-storage)
7. [قراردادهای قابل ارتقا و EIP-1967](#۷-قراردادهای-قابل-ارتقا-و-eip-1967)
8. [رویدادها و لاگ‌ها](#۸-رویدادها-و-لاگها)
9. [جعبه‌ابزار](#۹-جعبه‌ابزار)
10. [دستور‌های عملی](#۱۰-دستورهای-عملی)
11. [تله‌های امنیتی](#۱۱-تلههای-امنیتی)
12. [چک‌لیست ۱۰ مرحله‌ای خواندن](#۱۲-چکلیست-۱۰-مرحلهای-خواندن)
13. [واژه‌نامه](#۱۳-واژهنامه)
14. [مطالعه بیشتر](#۱۴-مطالعه-بیشتر)

---

## ۱. چرا خواندن قرارداد مهم است

هر تعامل با اتریوم یک فراخوانی تابع است که در آستانه امضا کردنش هستید. کیف پول‌ها و اپ‌ها یک خلاصه دوستانه نشان می‌دهند، اما آن خلاصه را **آن‌ها** ساخته‌اند. حقیقت روی زنجیره است.

خواندن قرارداد به شما اجازه می‌دهد:

- **پیش از امضا تأیید کنید** یک اپ چه می‌کند: کدام قرارداد صدا زده می‌شود، با چه آرگومان‌هایی، و با پول شما چه می‌تواند بکند.
- **یک توکن را قبل از خرید بررسی کنید**: عرضه واقعی، موجودی واقعی دارندگان، محدودیت انتقال، قدرت ضرب (mint)، لیست سیاه، کارمزدها.
- **حوادث را بررسی کنید**: چرا تراکنش revert شد، یک اکسپلویت چه چیزی را خالی کرد، پول کجا رفت.
- **یکپارچه‌سازی بسازید** بدون حدس زدن: ABI دقیق، decimals درست، آدرس پروکسی صحیح.
- **از خودتان محافظت کنید**: توکن جعلی، هانی‌پات، آدرس‌های شبیه، تأییدهای مخرب.

مهم‌ترین قاعده: **زنجیره منبع حقیقت است؛ اکسپلوررها، کیف پول‌ها و ارائه‌دهندگان RPC فقط نماهای راحت آن هستند** — و نماها می‌توانند دروغ بگویند.

---

## ۲. مدل ذهنی

### ۲.۱ قرارداد واقعاً چیست؟

یک حساب اتریوم یکی از دو چیز است:

| نوع | کد دارد؟ | کنترل‌کننده |
|---|---|---|
| حساب تحت مالکیت خارجی (EOA) | خیر | یک کلید خصوصی |
| حساب قرارداد | بله | کد خودش |

یک حساب قرارداد دقیقاً چهار ویژگی دارد:

```
address   0x...            (۲۰ بایت؛ قطعی از deployer + nonce یا نمک CREATE2)
balance   uint256          (ETH بر حسب wei)
nonce     uint64           (تعداد قراردادهایی که این قرارداد ساخته)
code      bytes            (بایت‌کد تغییرناپذیر)
storage   mapping(slot => 32-byte word)   ← همان بخشی که اکثر مردم هرگز نمی‌بینند
```

هیچ «شیء»، هیچ فیلد و هیچ ردیف دیتابیسی وجود ندارد. فقط **کد** و یک آرایه تخت از **۲^۲۵۶ اسلات storage**، هر کدام ۳۲ بایت. «متغیرهای» Solidity فقط یک قرارداد کامپایلری برای تخصیص اسلات هستند.

### ۲.۲ ABI روی زنجیره نیست

**رابط دودویی برنامه (ABI)** یک توصیف JSON از توابع، آرگومان‌ها و انواع بازگشتی قرارداد است. روی زنجیره ذخیره نمی‌شود (به‌جز بعضی مواقع داخل کد منبع یا متادیتا). EVM فقط بایت‌کد می‌فهمد: یک فراخوانی `آدرس + calldata` است و calldata با یک **انتخابگر تابع ۴ بایتی** شروع می‌شود.

یعنی:

- اگر ABI داشته باشید، خواندن آسان است.
- اگر نداشته باشید هم می‌توانید بخوانید — با محاسبه انتخابگرها یا خواندن storage خام.

### ۲.۳ `eth_call` در برابر تراکنش

<p align="center"><img src="../../diagrams/call-flow.svg" alt="eth_call بدون تغییر وضعیت می‌خواند؛ تراکنش وضعیت را دائمی تغییر می‌دهد" width="800"></p>

| | `eth_call` | تراکنش |
|---|---|---|
| وضعیت را تغییر می‌دهد | خیر | بله |
| گس مصرف می‌کند | خیر (ولی سقف گس برای شبیه‌سازی دارد) | بله |
| امضا لازم دارد | خیر | بله |
| داده برمی‌گرداند | بله | فقط از طریق رویدادها/رسید |
| توسط چه کسی اجرا می‌شود | نود RPC شما، به‌صورت محلی | هر نود، برای همیشه |

`eth_call` روش کار **تمام** توابع «خواندنی» است. حتی یک تابع تغییردهنده وضعیت را می‌توان با `eth_call` شبیه‌سازی کرد تا ببینید revert می‌شود یا نه و چه برمی‌گرداند — کیف پول‌ها این‌طور گس تخمین می‌زنند و شما باید هر تراکنش را قبل از امضا این‌طور تست کنید.

### ۲.۴ برچسب‌های بلوک

پارامتر دوم `eth_call` / `eth_getStorageAt` یک برچسب بلوک است:

- `latest` — سر زنجیره؛ ممکن است دچار reorg شود.
- `safe` / `finalized` — برای تصمیم‌های مالی بسیار امن‌تر.
- `pending` — نمای mempool؛ غیرقطعی.
- یک عدد هگز — وضعیت تاریخی (نیازمند نود آرشیو).

> **قاعده سرانگشتی:** برای حسابداری از `finalized` استفاده کنید، برای تجربه کاربری از `latest`، و هرگز به یک خواندن `pending` اعتماد نکنید.

---

## ۳. لایه ۱ — خواندن کد منبع تأییدشده

### ۳.۱ کجا را ببینیم

| اکسپلورر | نقطه قوت |
|---|---|
| [Etherscan](https://etherscan.io) | بیشترین پوشش، تب «Read/Write as Proxy»، API |
| [Blockscout](https://eth.blockscout.com) | متن‌باز، قابل میزبانی شخصی، API خوب |
| [Sourcify](https://sourcify.dev) | تأیید غیرمتمرکز، تطابق کامل/جزئی |
| [Routescan](https://routescan.io) | چندزنجیره‌ای |
| [Dedaub](https://app.dedaub.com) | دی‌کامپایلر برای قراردادهای **تأییدنشده** |

روی Etherscan، تب **Contract** می‌گوید کد تأیید شده یا نه. تیک سبز = تأییدشده؛ هشدار زرد یعنی بایت‌کد با کد منتشرشده **مطابقت ندارد** و باید کد منبع را تزئینی بدانید، نه حقیقت.

### ۳.۲ «تأییدشده» واقعاً یعنی چه؟

تأیید یعنی کد منبع با **همان** نسخه کامپایلر، تنظیمات بهینه‌سازی، نسخه EVM و آرگومان‌های سازنده دوباره کامپایل می‌شود و بایت‌کد حاصل با آنچه مستقر شده مقایسه می‌شود.

- **تطابق دقیق** (Etherscan) / **تطابق کامل** (Sourcify): برابری بایت‌به‌بایت، شامل متادیتا. قوی‌ترین تضمین.
- **تطابق جزئی / مشابه**: بایت‌کد به‌جز متادیتا یا جای‌نگهدارهای کتابخانه یکسان است. معمولاً کافی است، ولی تفاوت را بخوانید.
- تأییدنشده: فقط بایت‌کد دارید. به [لایه ۳](#۵-لایه-۳--خواندن-بایتکد-و-تشخیص-پروکسی) بروید.

### ۳.۳ کد را چطور بخوانیم

به این ترتیب بخوانید:

1. **`pragma` و importها** — نسخه Solidity و OpenZeppelin. `pragma` قدیمی (<0.8) یعنی بررسی سرریز داخلی وجود ندارد.
2. **زنجیره ارث‌بری** — `contract X is Y, Z`. رفتارها اغلب در قراردادهای پایه‌اند.
3. **متغیرهای وضعیت** — به‌ویژه `mapping`ها، `owner`، `paused`، `blacklist`، `fee`، `implementation`.
4. **سازنده / `initialize`** — مالکیت به چه کسی می‌رسد؟ پروکسی است؟ `initializer` محافظت دارد؟
5. **توابع خارجی** — API عمومی. به modifierهای `onlyOwner`، `whenNotPaused`، `nonReentrant` دقت کنید.
6. **فراخوانی‌های `external` / `public` به قراردادهای دیگر** — این‌ها همان «عوارض جانبی» مهم‌اند.
7. **`delegatecall` / `call` با هدف دلخواه** — یک پرچم قرمز، مگر اینکه به‌دقت محدود شده باشد.
8. **رویدادها** — قرارداد وعده می‌دهد چه چیزی را لاگ کند.
9. **`selfdestruct` / قلاب‌های ارتقا** — آیا منطق قابل جایگزینی است؟

### ۳.۴ تب «Read Contract» در Etherscan

این تب یک رابط گرافیکی روی `eth_call` است. هر تابع با ورودی‌ها و دکمه **Query** نمایش داده می‌شود. سریع‌ترین راه برای خواندن یک مقدار، ولی:

- روی نود خود Etherscan اجرا می‌شود — شما به آن‌ها اعتماد می‌کنید.
- برای پروکسی‌ها باید **Read as Proxy** را انتخاب کنید تا ABI پیاده‌سازی اجرا شود.
- بعضی توابع عدد خام برمی‌گردانند (wei، واحد پایه توکن)؛ باید `decimals()` را اعمال کنید.

### ۳.۵ وقتی کد منبع نیست

قراردادهای تأییدنشده رایج‌اند. هنوز گزینه دارید:

```bash
# ۱. بایت‌کد را ببینید
cast code 0xCONTRACT --rpc-url $RPC

# ۲. دنبال پروکسی مینیمال (EIP-1167) بگردید
cast code 0xCONTRACT --rpc-url $RPC | grep -o "363d3d373d3d3d363d73[0-9a-f]\{40\}"

# ۳. اسلات پیاده‌سازی EIP-1967 را بخوانید
cast storage 0xCONTRACT 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url $RPC

# ۴. دی‌کامپایل کنید
#    - https://app.dedaub.com
#    - heimdall-rs:  heimdall decompile 0xCONTRACT --rpc-url $RPC
#    - Panoramix (قدیمی)
```

کد دی‌کامپایل‌شده هرگز به خوبی سورس نیست، ولی معمولاً برای شناسایی انتخابگرهای تابع و چیدمان storage یک پروکسی کافی است.

---

## ۴. لایه ۲ — ABI، انتخابگرها و `eth_call`

### ۴.۱ انتخابگرهای تابع

انتخابگر، ۴ بایت اول `keccak256("name(type1,type2,...)")` است:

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

هر انتخابگر را این‌طور حساب کنید:

```bash
cast sig "balanceOf(address)"
cast 4byte 0x70a08231          # جستجوی معکوس در 4byte.directory
cast 4byte-calldata 0x70a08231000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045
```

### ۴.۲ چیدمان calldata

آرگومان‌ها ABI-encode می‌شوند، پشت انتخابگر قرار می‌گیرند و هر کدام به ۳۲ بایت pad می‌شوند:

```
0x70a08231                                                          ← انتخابگر
000000000000000000000000d8da6bf26964af9d7eed9e03e53415d37aa96045    ← آدرس (pad از چپ)
```

انواع پویا (آرایه‌ها، `bytes`، `string`) به‌صورت آفست + طول + داده کد می‌شوند. به‌ندرت لازم است این‌ها را دستی بسازید؛ از کتابخانه استفاده کنید.

### ۴.۳ یک `eth_call` خام با curl

بدون کتابخانه و بدون فایل ABI — فقط JSON-RPC:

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

هگز را دیکد کنید و بر `10^decimals` تقسیم کنید (USDC شش رقم اعشار دارد) → `50.000000000` USDC. توجه کنید همان فراخوانی در یک بلوک دیگر عدد دیگری می‌دهد — همیشه شماره بلوک را ثبت کنید.

### ۴.۴ خواندن در TypeScript با viem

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

### ۴.۵ خواندن در ethers v6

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

### ۴.۶ خواندن در پایتون با web3.py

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

### ۴.۷ خواندن نوشتن‌ها قبل از امضا

تراکنشی که در آستانه ارسالش هستید را می‌توان شبیه‌سازی کرد:

```ts
const { request } = await client.simulateContract({
  account: user,
  address: USDC,
  abi: parseAbi(["function transfer(address,uint256) returns (bool)"]),
  functionName: "transfer",
  args: ["0x...", 1_000_000n],
});
// request همان تراکنش تأییدشده با eth_call است؛ هنوز باید امضا شود
```

```bash
cast call $USDC "transfer(address,uint256)(bool)" 0xRecipient 1000000 \
  --from 0xYou --rpc-url $RPC
```

اگر شبیه‌سازی revert شود، تراکنش واقعی هم revert می‌شود (مگر اینکه وضعیت بین شبیه‌سازی و درج تغییر کند).

---

## ۵. لایه ۳ — خواندن بایت‌کد و تشخیص پروکسی

### ۵.۱ بایت‌کد چه می‌گوید

```bash
cast code 0xCONTRACT --rpc-url $RPC | head -c 200
```

- با `0x6080604052...` شروع می‌شود — استقرار معمول Solidity.
- با `0x363d3d373d3d3d363d73...` شروع می‌شود — **پروکسی مینیمال EIP-1167**؛ ۲۰ بایت بعد از `...363d73` آدرس پیاده‌سازی است.
- با یک **بلوک متادیتای CBOR** (`a264697066735822...`) تمام می‌شود — شامل هش IPFS/bzzr متادیتا؛ برای تطبیق سورس مفید است.

### ۵.۲ چرا پروکسی‌ها از همه چیز مهم‌ترند

اکثر قراردادهای بزرگ (USDC، USDT، یونی‌سواپ، آوی، اکثر DeFi) **پروکسی** هستند. آدرسی که صدا می‌زنید اجرا را با `delegatecall` به یک قرارداد پیاده‌سازی ارجاع می‌دهد. پیامدها:

- ABI روی Etherscan ممکن است متعلق به **پروکسی** باشد، نه منطق.
- خواندن وضعیت در آدرس پروکسی درست است (storage همان‌جاست).
- منطق می‌تواند **ارتقا** یابد؛ قراردادی که امروز امن است ممکن است فردا نباشد.

### ۵.۳ پیدا کردن پیاده‌سازی

```bash
cast implementation 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 --rpc-url $RPC
# → 0x43506849d7c04f9138d1a2050bbf3a0c054402dd (پیاده‌سازی USDC)

cast admin 0x... --rpc-url $RPC          # ادمین EIP-1967
```

به‌صورت دستی، اسلات EIP-1967 را بخوانید:

```bash
cast storage 0xCONTRACT \
  0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc \
  --rpc-url $RPC
# ۲۰ بایت آخر = آدرس پیاده‌سازی
```

الگوهای رایج پروکسی:

| الگو | راه پیدا کردن پیاده‌سازی |
|---|---|
| پروکسی شفاف (Transparent) | اسلات پیاده‌سازی EIP-1967؛ ادمین در اسلات ادمین |
| UUPS (EIP-1822) | همان اسلات؛ منطق ارتقا در پیاده‌سازی |
| پروکسی بیکن | اسلات بیکن EIP-1967 → فراخوانی `implementation()` روی بیکن |
| پروکسی مینیمال (EIP-1167) | آدرس داخل کد زمان اجرا |
| الماس (EIP-2535) | `facets()` آدرس facetها و انتخابگرها را برمی‌گرداند |

> **هنگام خواندن هر قرارداد DeFi:** اول پیاده‌سازی را پیدا کنید، بعد ABI پیاده‌سازی را بخوانید، بعد وضعیت را در آدرس پروکسی بخوانید.

---

## ۶. لایه ۴ — خواندن مستقیم storage

Storage جایی است که حقیقت زندگی می‌کند. خواندنش حتی بدون ABI هم کار می‌کند و تنها راه بررسی بعضی مقادیر داخلی است.

### ۶.۱ مدل اسلات

- ۲^۲۵۶ اسلات، هر کدام ۳۲ بایت.
- Solidity اسلات‌ها را **به ترتیب اعلان**، از اسلات ۰ تخصیص می‌دهد.
- متغیرهای کوچک‌تر از ۳۲ بایت در صورت جا شدن، در همان اسلات **بسته‌بندی (pack)** می‌شوند.
- متغیرهای `constant` و `immutable` در storage نیستند (`immutable` در کد است).

```solidity
contract Example {
    uint256 a;        // اسلات ۰
    address b;        // اسلات ۱ (۲۰ بایت)
    uint8   c;        // اسلات ۱ (مشترک با b، آفست ۲۰)
    bool    d;        // اسلات ۱ (آفست ۲۱)
    uint256[] arr;    // اسلات ۲ (طول)، عناصر در keccak256(2) + i
    mapping(address => uint256) bal; // اسلات ۳
}
```

<p align="center"><img src="../../diagrams/storage.svg" alt="اسلات‌های storage، بسته‌بندی و کلیدهای مشتق‌شده با keccak" width="800"></p>

### ۶.۲ mappingها و آرایه‌ها

در storage «جستجو» وجود ندارد؛ کامپایلر هش می‌کند:

```
اسلات مقدار mapping = keccak256(abi.encode(key, mappingSlot))
اسلات عنصر آرایه = keccak256(abi.encode(arraySlot)) + index
طول آرایه        = arraySlot
```

```bash
# WETH9: name=0, symbol=1, decimals=2, balanceOf=3, allowance=4
cast index address 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 3
cast storage 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 <computed-slot> --rpc-url $RPC
# → موجودی WETH بر حسب wei
```

یا بگذارید کتابخانه حساب کند:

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

### ۶.۳ خواندن اسلات نوع را به شما نمی‌گوید

یک کلمه ۳۲ بایتی می‌تواند `uint256`، دو آدرس بسته‌بندی‌شده، یک رشته یا یک طول باشد. باید چیدمان را بدانید. سه منبع، به ترتیب اعتماد:

1. کد منبع تأییدشده (بهترین).
2. خروجی `solc --storage-layout` که پروژه منتشر کرده.
3. مهندسی معکوس (دی‌کامپایلر + بررسی نحوه استفاده از اسلات‌ها).

### ۶.۴ رشته‌ها و بایت‌ها

- **کوتاه** (کمتر از ۳۲ بایت): در اسلات به‌صورت `data | (length * 2)` ذخیره می‌شود.
- **بلند**: اسلات `length * 2 + 1` را نگه می‌دارد؛ داده در `keccak256(slot)`.

به همین دلیل خواندن `name()` / `symbol()` از طریق ABI امن‌تر از خواندن از storage است.

### ۶.۵ اثبات storage

`eth_getProof` یک اثبات مرکل-پاتریشیا برای یک اسلات storage نسبت به ریشه وضعیت یک بلوک برمی‌گرداند. برای بریج‌ها و کلاینت‌های سبک که نمی‌توانند به RPC اعتماد کنند مفید است:

```bash
cast proof 0xCONTRACT <slot> --rpc-url $RPC
```

---

## ۷. قراردادهای قابل ارتقا و EIP-1967

<p align="center"><img src="../../diagrams/proxy.svg" alt="پروکسی اجرا را به پیاده‌سازی می‌سپارد و storage در آدرس پروکسی می‌ماند" width="800"></p>

### ۷.۱ اسلات‌های استاندارد

EIP-1967 اسلات‌های ثابتی تعریف می‌کند تا ابزارها بدون تداخل، داخلی‌های پروکسی را پیدا کنند:

```
implementation: 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc
admin:          0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103
beacon:         0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50
```

این‌ها `keccak256("eip1967.proxy.implementation") - 1` و مانند آن هستند و طوری انتخاب شده‌اند که عملاً امکان تداخل با اسلات‌های عادی کامپایلر صفر باشد.

### ۷.۲ خواندن یک توکن قابل ارتقا (USDC)

```bash
# ۱. پروکسی است؟
cast implementation 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 --rpc-url $RPC

# ۲. ABI پیاده‌سازی را روی Etherscan بخوانید (تب "Read as Proxy")
# ۳. موجودی‌ها را در آدرس پروکسی بخوانید
cast call 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  "balanceOf(address)(uint256)" 0xYou --rpc-url $RPC
```

### ۷.۳ چه چیزی می‌تواند خراب شود

- **تداخل انتخابگر توابع** در پروکسی‌های شفاف (با مسیریابی جداگانه فراخوانی‌های ادمین حل می‌شود).
- **تداخل storage** در UUPS وقتی پیاده‌سازی متغیر اضافه می‌کند.
- **ارتقاهای مخرب**: ادمین می‌تواند منطق را با یک drainer عوض کند. `admin` / `owner` را بخوانید و ببینید مولتی‌سیگ یا تایم‌لاک است یا نه.
- **پیاده‌سازی‌های مقداردهی‌نشده**: گاهی می‌توان `initialize()` را مستقیم روی پیاده‌سازی صدا زد.
- **ارتقای بیکن** منطق بسیاری از پروکسی‌ها را همزمان تغییر می‌دهد.

> **قاعده تجربی:** اگر قراردادی قابل ارتقاست، رفتار فعلی‌اش تضمین نیست. ببینید چه کسی می‌تواند ارتقا دهد و با چه سرعتی.

---

## ۸. رویدادها و لاگ‌ها

### ۸.۱ لاگ‌ها چطور کار می‌کنند

هر `emit` یک ورودی لاگ می‌نویسد:

```
address   قرارداد منتشرکننده
topics[]  topic[0] = keccak256(امضای رویداد)؛ topic[1..3] = پارامترهای indexed
data      پارامترهای غیر indexed، ABI-encoded
```

امضای رویداد شکلی مثل `Transfer(address,address,uint256)` دارد — **بدون فاصله و بدون نام پارامتر**.

```bash
cast keccak "Transfer(address,address,uint256)"
# 0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef

cast keccak "Approval(address,address,uint256)"
# 0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925
```

### ۸.۲ کوئری لاگ‌ها

```bash
cast logs --address 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 \
  "Transfer(address,address,uint256)" \
  --from-block 20000000 --to-block 20001000 --rpc-url $RPC
```

JSON-RPC خام:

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

`null` یعنی «هر». topic سوم بر اساس گیرنده فیلتر می‌کند. توجه کنید `Transfer` در ERC-721 **سه** پارامتر indexed دارد (from، to، tokenId)، پس لاگش ۴ topic و **بدون data** است، در حالی که `Transfer` در ERC-20 سه topic و یک فیلد data ۳۲ بایتی دارد.

### ۸.۳ چرا لاگ‌ها بهترین ردپای حسابرسی‌اند

- تغییرناپذیر و ارزان برای کوئری.
- `eth_getLogs` روی یک بازه می‌تواند هر تغییر موجودی را بدون بازپخش فراخوانی‌ها بازسازی کند.
- ایندکسرها (The Graph، Ponder، Subsquid) روی لاگ‌ها ساخته شده‌اند.

اما: لاگ‌ها می‌توانند **reorg** شوند. قبل از دائمی دانستن یک لاگ منتظر تأییدها (`finalized`) بمانید.

---

## ۹. جعبه‌ابزار

### ۹.۱ Foundry `cast` — سریع‌ترین CLI

```bash
# وضعیت
cast balance 0xYou
cast nonce 0xYou
cast code 0xContract
cast storage 0xContract 0

# فراخوانی‌ها
cast call 0xUSDC "symbol()(string)"
cast call 0xUSDC "balanceOf(address)(uint256)" 0xYou
cast call 0xPool "getReserves()(uint112,uint112,uint32)"

# بررسی تراکنش
cast tx 0xHASH
cast receipt 0xHASH
cast run 0xHASH            # بازپخش محلی تراکنش با trace
cast 4byte 0xa9059cbb
cast sig "transfer(address,uint256)"
```

### ۹.۲ جاوااسکریپت / تایپ‌اسکریپت

- **viem** — تایپ‌دار، tree-shakeable، عالی برای `readContract` / `simulateContract`.
- **ethers v6** — بالغ، `Contract` + `JsonRpcProvider`.
- **web3.js** — قدیمی ولی پرکاربرد.

### ۹.۳ پایتون

- **web3.py** — استاندارد.
- **eth-abi / eth-utils** — encode/decode بدون نود.
- **ape / brownie** — فریم‌ورک‌هایی با trace.

### ۹.۴ اکسپلوررها و شبیه‌سازها

| ابزار | کاربرد |
|---|---|
| Etherscan «Read/Write Contract» | خواندن سریع یک مقدار |
| Tenderly | شبیه‌سازی هر فراخوانی با trace کامل و state override |
| Dedaub | دی‌کامپایل بایت‌کد تأییدنشده |
| 4byte.directory | جستجوی انتخابگر → امضا |
| Sourcify | تأیید غیرمتمرکز سورس |
| Revoke.cash | بررسی و لغو تأییدها |
| Blockchair / otterscan | مصورسازی trace |

### ۹.۵ نقاط پایانی RPC

نقاط پایانی عمومی (محدود از نظر نرخ، **غیرقابل اعتماد**):

```
https://ethereum-rpc.publicnode.com
https://eth.llamarpc.com
https://cloudflare-eth.com
https://rpc.ankr.com/eth
```

برای کار جدی از نود خودتان (Reth، Nethermind، Erigon) یا ارائه‌دهنده پولی (Alchemy، Infura، QuickNode، Ankr) استفاده کنید — و مقادیر حیاتی را روی حداقل دو ارائه‌دهنده مقایسه کنید.

---

## ۱۰. دستورهای عملی

### ۱۰.۱ خواندن درست یک توکن ERC-20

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

**همیشه** `decimals()` را بررسی کنید. USDC/USDT شش رقم، WETH/DAI هجده رقم. تقسیم بر توان اشتباه ده، رایج‌ترین باگ خواندن است.

### ۱۰.۲ بررسی تأییدها (ریسک approval)

```bash
cast call $USDC "allowance(address,address)(uint256)" 0xYou 0xSpender --rpc-url $RPC
```

اگر مقدار `2^256-1` (`0xffff...`) باشد، آن spender می‌تواند **تمام** توکن‌های شما را جابه‌جا کند. تأییدهای بلااستفاده را در [revoke.cash](https://revoke.cash) لغو کنید.

### ۱۰.۳ خواندن یک NFT

```bash
cast call $NFT "ownerOf(uint256)(address)" 1
cast call $NFT "tokenURI(uint256)(string)" 1
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd   # ERC-721
```

`tokenURI` اغلب `ipfs://...` یا `data:application/json;base64,...` برمی‌گرداند. خارج از زنجیره دیکد کنید؛ URI خودِ متادیتا نیست.

### ۱۰.۴ خواندن یک استخر یونی‌سواپ V2

```bash
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc \
  "getReserves()(uint112,uint112,uint32)" --rpc-url $RPC
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc \
  "token0()(address)" --rpc-url $RPC
```

ترتیب `token0/token1` بر اساس آدرس است، نه نماد. قیمت = `reserve1 / reserve0` با تعدیل decimals توکن‌ها.

### ۱۰.۵ دیکد کردن تراکنشی که می‌خواهید امضا کنید

```bash
# ۱. چه چیزی صدا زده می‌شود؟
cast 4byte-calldata 0xa9059cbb000000000000000000000000...

# ۲. شبیه‌سازی کنید
cast call $TOKEN "transfer(address,uint256)(bool)" 0xRecipient 1000000 \
  --from 0xYou --rpc-url $RPC

# ۳. trace یک تراکنش گذشته را ببینید
cast run 0xHASH --rpc-url $RPC
```

### ۱۰.۶ خواندن دسته‌ای با Multicall3

`0xcA11bde05977b3631167028862bE2a173976CA11` روی بیش از ۱۰۰ زنجیره مستقر است. یک `eth_call` می‌تواند ده‌ها خواندن را تجمیع کند — رفت‌وبرگشت بسیار کمتر و یک بلوک سازگار:

```ts
import { multicall } from "viem/actions";
const results = await multicall(client, { contracts: [...] });
```

---

## ۱۱. تله‌های امنیتی

### ۱۱.۱ اعتماد به RPC

`eth_call` توسط نودی اجرا می‌شود که شما انتخاب می‌کنید. یک نود مخرب می‌تواند نتایج ساختگی برگرداند. راه‌های کاهش ریسک:

- برای خواندن‌های پرخطر از چند ارائه‌دهنده مستقل استفاده کنید.
- شماره بلوک و chain ID (`eth_chainId`) را مقایسه کنید.
- برای تضمین رمزنگاری از `eth_getProof` + ریشه وضعیت مورد اعتماد استفاده کنید.
- در صورت امکان نود خودتان را اجرا کنید.

### ۱۱.۲ توکن‌های جعلی و شبیه

هر کسی می‌تواند توکنی با نام `USDC` و ۱۸ رقم اعشار مستقر کند. **آدرس قرارداد** را بررسی کنید، نه نام را:

```
USDC واقعی:  0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
جعلی:        0xA0b86991...eB0cE3606eB49  (یک کاراکتر تفاوت)
```

حمله مسموم‌سازی آدرس (address poisoning) تراکنش‌های کوچکی از آدرس‌هایی می‌فرستد که با کاراکترهای اول/آخر طرف مقابل واقعی شما مطابقت دارند. همیشه **کل** آدرس را مقایسه کنید یا از فهرست مخاطبین ذخیره‌شده استفاده کنید.

### ۱۱.۳ هانی‌پات

یک توکن می‌تواند به شما اجازه خرید بدهد ولی انتقال را مسدود کند. خواندن `balanceOf` هیچ چیزی را اثبات نمی‌کند. برای تست:

- یک `transfer` از آدرس خودتان شبیه‌سازی کنید (`cast call ... --from you`).
- در سورس دنبال پرچم‌های `blacklist`، `_isBlacklisted`، `maxTxAmount`، `tradingEnabled` بگردید.
- تاریخچه انتقال دارندگان را ببینید: اگر خریدهای زیاد و فروش صفر است، مشکوک شوید.

### ۱۱.۴ راگ‌پول قراردادهای قابل ارتقا

`admin`/`owner` یک پروکسی می‌تواند پیاده‌سازی را با یک drainer عوض کند. همیشه بخوانید:

```bash
cast admin $PROXY
cast implementation $PROXY
```

اگر ادمین یک EOA (آدرس ساده) است نه مولتی‌سیگ/تایم‌لاک، قرارداد یک نقطه اعتماد واحد دارد.

### ۱۱.۵ ABI گمراه‌کننده / تداخل انتخابگر

دو تابع می‌توانند با امضای متفاوت یک انتخابگر داشته باشند (نادر ولی ممکن). سورس تأییدشده و بررسی انتخابگر محافظت می‌کند؛ ABIهای دی‌کامپایل‌شده می‌توانند اشتباه باشند.

### ۱۱.۶ تغییر وضعیت بین شبیه‌سازی و درج

`eth_call` در بلوک N موفقیت در بلوک N+1 را تضمین نمی‌کند. اسلیپیج، فرانت‌رانینگ و MEV می‌توانند نتیجه را عوض کنند. از deadline و محدودیت اسلیپیج استفاده کنید و در `latest` شبیه‌سازی کنید.

### ۱۱.۷ ادعاهای «تأییدشده» دروغین

تأیید اثبات می‌کند *سورس با بایت‌کد مطابقت دارد*، نه اینکه سورس امن است. یک قرارداد تأییدشده می‌تواند مخرب، باگ‌دار یا هانی‌پات باشد. سورس را بخوانید؛ فقط به تیک سبز اعتماد نکنید.

### ۱۱.۸ سردرگمی decimals و واحد

- ETH: هجده رقم اعشار.
- USDC/USDT: شش.
- بعضی توکن‌ها صفر، دو، هشت یا حتی ۲۴ رقم اعشار دارند.
- `balanceOf` واحد پایه برمی‌گرداند، هرگز «دلار» نه.

---

## ۱۲. چک‌لیست ۱۰ مرحله‌ای خواندن

قبل از تعامل با هر قرارداد:

1. **آدرس را شناسایی کنید** — ۴۲ کاراکتر کامل، از منبع رسمی، نه از نتیجه جستجو.
2. **زنجیره را بررسی کنید** — `eth_chainId`؛ قرارداد روی Goerli همان قرارداد مین‌نت نیست.
3. **تأیید شده است؟** — تطابق دقیق ترجیح دارد؛ سورس را بخوانید.
4. **پروکسی است؟** — اسلات پیاده‌سازی EIP-1967 را بخوانید؛ ABI پیاده‌سازی را بگیرید.
5. **متغیرهای وضعیت را بخوانید** — owner/admin، paused، کارمزدها، لیست سیاه، implementation.
6. **تابعی که صدا می‌زنید را بخوانید** — پارامترها، modifierها، فراخوانی‌های خارجی.
7. **شبیه‌سازی کنید** — `eth_call` / `simulateContract` با آدرس خودتان.
8. **تأییدها را بررسی کنید** — `allowance(you, spender)`؛ آنچه لازم نیست را لغو کنید.
9. **رویدادها را بررسی کنید** — آیا این قرارداد فعالیت مشکوکی منتشر کرده؟
10. **شماره بلوک را ثبت کنید** — هر خواندن فقط در یک بلوک مشخص معتبر است.

---

## ۱۳. واژه‌نامه

| اصطلاح | معنا |
|---|---|
| **ABI** | توصیف JSON توابع و انواع قرارداد؛ روی زنجیره ذخیره نمی‌شود |
| **Selector** | ۴ بایت اول `keccak256(signature)`؛ شناسه یک تابع |
| **Calldata** | آرگومان‌های کدشده که همراه فراخوانی ارسال می‌شوند |
| **`eth_call`** | اجرای فقط‌خواندنی روی یک نود، بدون تغییر وضعیت |
| **Storage slot** | سلول ۳۲ بایتی در حافظه قرارداد؛ ۲^۲۵۶ عدد |
| **Proxy** | قراردادی که با `delegatecall` به پیاده‌سازی ارجاع می‌دهد و storage را نگه می‌دارد |
| **EIP-1967** | اسلات‌های استاندارد storage برای پیاده‌سازی/ادمین/بیکن پروکسی |
| **EIP-1167** | بایت‌کد پروکسی مینیمال با آدرس پیاده‌سازی جاسازی‌شده |
| **Log / event** | رکورد فقط‌افزودنی که قرارداد منتشر می‌کند |
| **Topic** | فیلد ۳۲ بایتی indexed لاگ؛ `topic[0]` هش امضای رویداد است |
| **Reorg** | سازمان‌دهی مجدد زنجیره که می‌تواند وضعیت/لاگ‌های اخیر را باطل کند |
| **Multicall** | تجمیع چند فراخوانی در یک `eth_call` |
| **Honeypot** | توکنی که خرید را مجاز و فروش را مسدود می‌کند |

> **فصل بعد:** [قراردادهای استاندارد اتریوم](standard-contracts.md) — ERC-20، NFT، Vault، صرافی، وام‌دهی، Safe و ENS، همراه با آدرس‌های تأییدشده و چک‌لیست خواندن هر استاندارد.

---

## ۱۴. مطالعه بیشتر

- Ethereum Yellow Paper — مشخصات رسمی EVM.
- مستندات Solidity — *Layout of State Variables in Storage*.
- EIP-1967 — Proxy Storage Slots.
- EIP-1167 — Minimal Proxy Contract.
- EIP-2535 — Diamonds.
- EIP-4626 — Tokenized Vaults (مطالعه موردی عالی برای خواندن).
- مستندات viem — `readContract`، `simulateContract`، `multicall`.
- Foundry Book — مرجع `cast`.
- مستندات Sourcify — جزئیات داخلی تأیید.

---

### مجوز

MIT — استفاده، اشتراک‌گذاری و اقتباس آزاد با ذکر منبع.
