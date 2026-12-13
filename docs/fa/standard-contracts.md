# قراردادهای استاندارد اتریوم — توکن‌ها، NFT، Vault، صرافی، وام‌دهی و Safe

> **سطح:** متوسط · **زنجیره:** اتریوم مِین‌نت · **مکمل:** [خواندن قراردادهای هوشمند اتریوم](reading-ethereum-smart-contracts.md)

اتریوم نه به‌خاطر یک قرارداد خاص، بلکه به‌خاطر مجموعه کوچکی از **استانداردها** محبوب شد که هر کیف پول، اکسپلورر و پروتکل روی آن‌ها توافق دارند. وقتی یک استاندارد را بشناسید، تقریباً هر قرارداد DeFi را می‌توانید بخوانید: نام توابع تکرار می‌شوند، رویدادها تکرار می‌شوند و تله‌ها هم تکرار می‌شوند.

این فصل یک راهنمای میدانی برای قراردادهایی است که واقعاً با آن‌ها روبه‌رو می‌شوید: توکن‌ها، NFTها، Vaultها، صرافی‌ها، بازارهای وام‌دهی، مولتی‌سیگ و نام‌گذاری.

---

## فهرست مطالب

1. [چرا استاندارد وجود دارد](#۱-چرا-استاندارد-وجود-دارد)
2. [چطور بفهمیم با چه چیزی روبه‌رو هستیم](#۲-چطور-بفهمیم-با-چه-چیزی-روبه‌رو-هستیم)
3. [ERC-20 — توکن‌های هم‌ارز](#۳-erc-20--توکنهای-همارز)
4. [ERC-721 — NFTها](#۴-erc-721--nftها)
5. [ERC-1155 — چندتوکنی](#۵-erc-1155--چندتوکنی)
6. [ERC-2612 — permit (تأیید بدون گس)](#۶-erc-2612--permit-تأیید-بدون-گس)
7. [WETH — اتر پیچیده‌شده](#۷-weth--اتر-پیچیدهشده)
8. [ERC-4626 — Vaultهای توکنیزه](#۸-erc-4626--vaultهای-توکنیزه)
9. [یونی‌سواپ — جفت‌ها و استخرها](#۹-یونیسواپ--جفتها-و-استخرها)
10. [آوی — بازارهای وام‌دهی](#۱۰-آوی--بازارهای-وامدهی)
11. [Safe — کیف پول مولتی‌سیگ](#۱۱-safe--کیف-پول-مولتیسیگ)
12. [ENS — نام، نه آدرس](#۱۲-ens--نام-نه-آدرس)
13. [الگوهای کنترل دسترسی](#۱۳-الگوهای-کنترل-دسترسی)
14. [دفترچه آدرس‌های تأییدشده](#۱۴-دفترچه-آدرسهای-تأییدشده)
15. [چک‌لیست خواندن هر استاندارد](#۱۵-چکلیست-خواندن-هر-استاندارد)

---

## ۱. چرا استاندارد وجود دارد

استاندارد یک **رابط** است: مجموعه‌ای ثابت از امضای توابع و رویدادها. درباره این که قرارداد درونش چطور کار می‌کند چیزی نمی‌گوید، فقط می‌گوید چه چیزی را بیرون می‌دهد.

همین یک ایده به اتریوم قابلیت ترکیب‌پذیری (composability) داده است:

- کیف پول می‌تواند هر ERC-20 را بدون شناختن توکن نمایش دهد.
- صرافی می‌تواند هر جفت ERC-20 را معامله کند.
- بازار وام‌دهی می‌تواند هر ERC-20 را به‌عنوان وثیقه بپذیرد.
- اکسپلورر می‌تواند رویدادهایی را که هرگز ندیده رمزگشایی کند.

دو قرارداد با یک استاندارد مشترک می‌توانند رفتار کاملاً متفاوتی داشته باشند. **رابط می‌گوید چه چیزی را می‌توانی صدا بزنی؛ هرگز نمی‌گوید امن است.** دقیقاً به همین دلیل باید پیاده‌سازی را بخوانید.

---

## ۲. چطور بفهمیم با چه چیزی روبه‌رو هستیم

### ۲.۱ تشخیص رابط با ERC-165

بعضی استانداردها `supportsInterface(bytes4)` را پیاده می‌کنند (ERC-165):

```bash
NFT=0x...   # هر قراردادی
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd   # ERC-721
cast call $NFT "supportsInterface(bytes4)(bool)" 0x5b5e139f   # متادیتای ERC-721
cast call $NFT "supportsInterface(bytes4)(bool)" 0xd9b67a26   # ERC-1155
cast call $NFT "supportsInterface(bytes4)(bool)" 0x0e89341c   # URI متادیتای ERC-1155
```

ERC-20 قدیمی‌تر از ERC-165 است، پس توکن‌ها را **نمی‌توان** این‌طور تشخیص داد. ERC-4626 هم آن را الزام نمی‌کند.

### ۲.۲ انتخابگرها را امتحان کنید

اگر قراردادی به این فراخوانی‌ها جواب دهد، احتمالاً استاندارد مطابق است:

| فراخوانی | استاندارد احتمالی |
|---|---|
| `totalSupply()` + `balanceOf(address)` + `transfer(address,uint256)` | ERC-20 |
| `ownerOf(uint256)` + `tokenURI(uint256)` | ERC-721 |
| `balanceOf(address,uint256)` | ERC-1155 |
| `asset()` + `totalAssets()` + `convertToAssets(uint256)` | Vault ERC-4626 |
| `getReserves()` + `token0()` + `token1()` | جفت Uniswap V2 |
| `slot0()` + `liquidity()` + `fee()` | استخر Uniswap V3 |
| `getUserAccountData(address)` | استخر Aave V3 |
| `getOwners()` + `getThreshold()` + `nonce()` | Safe مولتی‌سیگ |
| `resolver(bytes32)` + `owner(bytes32)` | رجیستری ENS |

```bash
cast call $TOKEN "totalSupply()(uint256)"
cast call $CONTRACT "asset()(address)"      # اگر Vault نباشد revert می‌شود
```

امتحان کردن انتخابگرها یک حدس است، نه اثبات. قرارداد مخرب می‌تواند هر انتخابگری را جعل کند. با رویدادها و کد منبع تأیید کنید.

### ۲.۳ رویدادها قوی‌ترین اثر انگشت‌اند

امضای رویداد در `topic[0]` هش می‌شود و نمی‌توان معنای دیگری به آن داد:

| رویداد | topic0 |
|---|---|
| `Transfer(address,address,uint256)` | `0xddf252ad…b3ef` (ERC-20 / ERC-721) |
| `Approval(address,address,uint256)` | `0x8c5be1e5…9256` |
| `TransferSingle(address,address,address,uint256,uint256)` | ERC-1155 |
| `Deposit(address,address,uint256,uint256)` | ERC-4626 |
| `Swap(address,uint256,uint256,uint256,uint256,address)` | Uniswap V2 |
| `ExecutionSuccess(bytes32,uint256)` | Safe |

---

## ۳. ERC-20 — توکن‌های هم‌ارز

پرکپی‌ترین رابط در کریپتو. هر استیبل‌کوین، توکن حاکمیتی و توکن LP یک ERC-20 است.

### ۳.۱ رابط

| تابع | معنا |
|---|---|
| `totalSupply()` | تعداد واحدهای موجود |
| `balanceOf(address)` | واحدهای در اختیار یک آدرس |
| `transfer(address,uint256)` | ارسال واحد |
| `allowance(address owner, address spender)` | تأیید باقی‌مانده |
| `approve(address,uint256)` | تنظیم تأیید |
| `transferFrom(address,address,uint256)` | خرج کردن تأیید |

به‌همراه رویدادهای `Transfer` و `Approval`.

متادیتای اختیاری (تقریباً همیشه هست، ولی تضمینی نیست): `name()`، `symbol()`، `decimals()`.

### ۳.۲ خواندن درست یک توکن

```bash
RPC=https://ethereum-rpc.publicnode.com
cast call $TOKEN "name()(string)"      --rpc-url $RPC
cast call $TOKEN "symbol()(string)"    --rpc-url $RPC
cast call $TOKEN "decimals()(uint8)"   --rpc-url $RPC
cast call $TOKEN "totalSupply()(uint256)" --rpc-url $RPC
cast call $TOKEN "balanceOf(address)(uint256)" $YOU --rpc-url $RPC
```

بر `10^decimals` تقسیم کنید. مقادیر تأییدشده روی مین‌نت:

| توکن | آدرس | نماد | اعشار |
|---|---|---|---|
| WETH | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` | WETH | ۱۸ |
| DAI | `0x6B175474E89094C44Da98b954EedeAC495271d0F` | DAI | ۱۸ |
| USDC | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` | USDC | ۶ |
| USDT | `0xdAC17F958D2ee523a2206206994597C13D831ec7` | USDT | ۶ |

### ۳.۳ تله‌هایی که ERC-20 را سخت می‌کنند

**۱. USDT مقدار برنمی‌گرداند.** `transfer` و `approve` آن مقدار بازگشتی ندارند و `require(token.transfer(...))` ساده را می‌شکنند. به همین دلیل کتابخانه‌ها `safeTransfer` دارند.

**۲. توکن‌های با کارمزد انتقال.** ۱۰۰ می‌فرستید، گیرنده ۹۷ می‌گیرد. هرگز فرض نکنید `amountIn == amountOut`؛ موجودی را قبل و بعد اندازه بگیرید.

**۳. توکن‌های rebasing.** `balanceOf` بدون انتقال تغییر می‌کند (stETH، AMPL). ایندکسرهایی که بر رویداد `Transfer` تکیه می‌کنند اشتباه می‌شوند.

**۴. لیست سیاه و توقف.** USDC و USDT می‌توانند آدرس‌ها را مسدود کنند. موجودی، تضمین قابل‌انتقال بودن نیست.

**۵. تأییدها تا لغو نشوند ابدی‌اند.** تأیید بی‌نهایت به spender اجازه می‌دهد هر وقت بخواهد همه چیز را جابه‌جا کند:

```bash
cast call $TOKEN "allowance(address,address)(uint256)" $YOU $SPENDER --rpc-url $RPC
```

**۶. توکن جعلی.** هر کسی می‌تواند توکنی با نماد `USDC` بسازد. کل آدرس را مقایسه کنید.

### ۳.۴ خواندن تاریخچه یک توکن

```bash
cast logs --address $TOKEN "Transfer(address,address,uint256)" \
  --from-block 21000000 --to-block latest --rpc-url $RPC
```

موجودی را با جمع انتقال‌های ورودی و خروجی بازسازی کنید. برای توکن‌های دارای کارمزد یا rebasing، `balanceOf` در ارتفاع بلوک مشخص را ترجیح دهید.

---

## ۴. ERC-721 — NFTها

### ۴.۱ رابط

| تابع | معنا |
|---|---|
| `balanceOf(address)` | تعداد NFTهای تحت مالکیت |
| `ownerOf(uint256)` | مالک یک شناسه توکن |
| `tokenURI(uint256)` | محل متادیتا (افزونه Metadata) |
| `approve(address,uint256)` | تأیید یک توکن |
| `getApproved(uint256)` | تأیید فعلی |
| `setApprovalForAll(address,bool)` | تأیید اپراتور برای همه توکن‌ها |
| `isApprovedForAll(address,address)` | بررسی اپراتور |
| `transferFrom(...)` / `safeTransferFrom(...)` | انتقال |

شناسه‌های ERC-165: `0x80ac58cd` (ERC-721)، `0x5b5e139f` (متادیتا).

### ۴.۲ خواندن یک NFT

```bash
cast call $NFT "ownerOf(uint256)(address)" 1
cast call $NFT "tokenURI(uint256)(string)" 1
cast call $NFT "supportsInterface(bytes4)(bool)" 0x80ac58cd
```

`tokenURI` یک URL یا `data:application/json;base64,...` برمی‌گرداند. متادیتا (تصویر، ویژگی‌ها) **خارج از زنجیره** است؛ قرارداد فقط اشاره‌گر را نگه می‌دارد. اگر `baseURI` قابل تغییر و در اختیار مالک باشد، اثر هنری می‌تواند عوض شود.

### ۴.۳ تله‌ها

- **`ownerOf` برای توکن سوزانده‌شده/ناموجود revert می‌شود.** از `try/catch` استفاده کنید.
- **انتقال امن و ناامن**: `safeTransferFrom` بررسی می‌کند گیرنده قراردادی `onERC721Received` را پیاده کرده؛ `transferFrom` ساده به یک قرارداد می‌تواند NFT را برای همیشه قفل کند.
- **افزونه Enumerable** (`tokenOfOwnerByIndex`) اختیاری و گران است؛ وجودش را فرض نکنید.
- **حق امتیاز (Royalty)** توسط استاندارد الزام نمی‌شود (ERC-2981 فقط یک اشاره است).

---

## ۵. ERC-1155 — چندتوکنی

یک قرارداد، بسیاری از شناسه‌های توکن، هر کدام با عرضه و متادیتای خودش. پرکاربرد در بازی‌ها و نسخه‌های محدود.

| تابع | معنا |
|---|---|
| `balanceOf(address,uint256)` | موجودی یک شناسه |
| `balanceOfBatch(address[],uint256[])` | چند موجودی با هم |
| `safeTransferFrom(address,address,uint256,uint256,bytes)` | انتقال یک شناسه |
| `safeBatchTransferFrom(...)` | انتقال چند شناسه |
| `uri(uint256)` | قالب متادیتا |

رویدادها: `TransferSingle`، `TransferBatch`، `ApprovalForAll`، `URI`.

```bash
cast call $GAME "balanceOf(address,uint256)(uint256)" $YOU 7
cast call $GAME "uri(uint256)(string)" 7
```

`uri` اغلب شامل `{id}` است که باید با شناسه ۶۴ کاراکتری هگز جایگزین شود.

---

## ۶. ERC-2612 — permit (تأیید بدون گس)

به‌جای `approve` + `transferFrom` (دو تراکنش)، مالک یک پیام EIP-712 امضا می‌کند و هر کسی آن را ارسال می‌کند:

```solidity
permit(owner, spender, value, deadline, v, r, s)
nonces(owner)
DOMAIN_SEPARATOR()
```

DAI و USDC آن را پیاده می‌کنند؛ USDT نه. وقتی اپ از شما **امضا** می‌خواهد نه تراکنش تأیید، معمولاً دلیلش همین است.

قبل از امضا nonce را بخوانید — permit فقط برای nonce فعلی معتبر است:

```bash
cast call $TOKEN "nonces(address)(uint256)" $YOU
```

---

## ۷. WETH — اتر پیچیده‌شده

WETH9 نمونه کلاسیک یک قرارداد کوچک و خوانا است:

```solidity
contract WETH9 {
    string public name = "Wrapped Ether";   // اسلات ۰
    string public symbol = "WETH";          // اسلات ۱
    uint8 public decimals = 18;             // اسلات ۲
    mapping(address => uint) public balanceOf;              // اسلات ۳
    mapping(address => mapping(address => uint)) allowance; // اسلات ۴

    function deposit() public payable;      // ETH → WETH
    function withdraw(uint wad) public;     // WETH → ETH
    function totalSupply() public view returns (uint);
}
```

خواندن از storage، بدون ABI:

```bash
# balanceOf(you) در keccak256(abi.encode(you, 3)) است
SLOT=$(cast index address $YOU 3)
cast storage 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2 $SLOT --rpc-url $RPC
```

WETH همه‌جا استفاده می‌شود: روترهای صرافی ETH را خودکار wrap می‌کنند، بازارهای وام آن را وثیقه می‌گیرند و مارکت‌پلیس‌های NFT قیمت را با آن می‌سنجند.

---

## ۸. ERC-4626 — Vaultهای توکنیزه

Vault یک توکن ERC-20 پایه نگه می‌دارد و **سهم** (share) منتشر می‌کند که ادعای مالکیت روی آن است. Yearn، Spark، Morpho و اکثر محصولات بازدهی از آن استفاده می‌کنند.

### ۸.۱ رابط

| تابع | معنا |
|---|---|
| `asset()` | توکن پایه |
| `totalAssets()` | دارایی‌های مدیریت‌شده |
| `totalSupply()` | سهم‌های منتشرشده |
| `convertToShares(uint256 assets)` | تخمین سهم |
| `convertToAssets(uint256 shares)` | تخمین دارایی |
| `deposit(uint256 assets, address receiver)` | واریز، دریافت سهم |
| `redeem(uint256 shares, address receiver, address owner)` | سوزاندن سهم، دریافت دارایی |
| `previewDeposit` / `previewRedeem` | قیمت دقیق با کارمزد |
| `maxDeposit` / `maxRedeem` | محدودیت‌ها (۰ = متوقف) |

### ۸.۲ قیمت هر سهم

```
قیمت هر سهم (به دارایی) = totalAssets() / totalSupply()
```

همیشه اعشار را تعدیل کنید: Vault می‌تواند ۱۸ اعشار داشته باشد در حالی که دارایی ۶ اعشار دارد.

```bash
cast call $VAULT "asset()(address)"
cast call $VAULT "totalAssets()(uint256)"
cast call $VAULT "convertToAssets(uint256)(uint256)" 1000000000000000000
```

مثال تأییدشده — Spark **sDAI** (`0x83F20F44975D03b1b09e64809B757c47f942BEeA`):

```bash
cast call 0x83F20F44975D03b1b09e64809B757c47f942BEeA "asset()(address)"
# → 0x6B175474E89094C44Da98b954EedeAC495271d0F (DAI)
```

### ۸.۳ تله‌ها

- **حمله اهدا / تورم**: اولین واریزکننده می‌تواند با اهدای دارایی قیمت سهم را دستکاری کند. ببینید Vault از share مجازی یا حداقل واریز استفاده می‌کند یا نه.
- **`convertTo*` تخمین است**، `preview*` دقیق. برای تراکنش از preview استفاده کنید.
- **صف برداشت**: در بحران نقدینگی، `maxRedeem` می‌تواند کمتر از موجودی شما باشد.
- **Vault قابل ارتقا**: استراتژی پشت سهم‌ها می‌تواند عوض شود. ادمین و پیاده‌سازی را بررسی کنید.
- **اعشار سهم ≠ اعشار دارایی.**

---

## ۹. یونی‌سواپ — جفت‌ها و استخرها

### ۹.۱ جفت‌های V2

یک pair قراردادی است که دو توکن نگه می‌دارد و از `x * y = k` پیروی می‌کند.

| تابع | معنا |
|---|---|
| `token0()` / `token1()` | توکن‌ها، مرتب‌شده بر اساس آدرس |
| `getReserves()` | `(reserve0, reserve1, blockTimestampLast)` |
| `totalSupply()` | توکن‌های LP |
| `swap(amount0Out, amount1Out, to, data)` | معامله |
| `skim(address)` / `sync()` | هم‌تراز کردن موجودی با ذخایر |

مثال تأییدشده — جفت USDC/WETH با آدرس `0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc`:

```bash
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc "token0()(address)"
# → 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48 (USDC)
cast call 0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc "getReserves()(uint112,uint112,uint32)"
```

محاسبه قیمت (token0 = USDC با ۶ اعشار، token1 = WETH با ۱۸ اعشار):

```
قیمت ۱ WETH به USDC = (reserve0 / 10^6) / (reserve1 / 10^18)
                    = reserve0 * 10^12 / reserve1
```

### ۹.۲ استخرهای V3

V3 جفت را با یک استخر برای هر سطح کارمزد جایگزین می‌کند.

| تابع | معنا |
|---|---|
| `token0()` / `token1()` | توکن‌های مرتب‌شده |
| `fee()` | کارمزد به صدم درصد (۵۰۰ = ۰٫۰۵٪) |
| `tickSpacing()` | دانه‌بندی |
| `slot0()` | `(sqrtPriceX96, tick, …)` |
| `liquidity()` | نقدینگی فعال |
| `positions(tokenId)` | داده موقعیت LP |

مثال تأییدشده — استخر USDC/WETH با کارمزد ۰٫۰۵٪ و آدرس `0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640`:

```bash
cast call 0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640 "fee()(uint256)"   # 500
cast call 0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640 "slot0()(uint160,int24,uint16,uint16,uint16,uint8,bool)"
```

```
قیمت (token1 به ازای token0) = (sqrtPriceX96 / 2^96)^2
```

`slot0` در همان بلوک قابل دستکاری است — هرگز آن را به‌عنوان اوراکل لحظه‌ای در تراکنش استفاده نکنید.

### ۹.۳ روترها

کاربران به‌ندرت جفت‌ها را مستقیم صدا می‌زنند. روتر V2 (`0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D`) و SwapRouter V3، ETH را wrap می‌کنند، مسیر `path` را طی می‌کنند و `amountOutMin` + `deadline` را اعمال می‌کنند. وقتی یک تراکنش swap را دیکد می‌کنید، **path** و **حداقل خروجی** را بخوانید — اسلیپیج و MEV همان‌جا هستند.

---

## ۱۰. آوی — بازارهای وام‌دهی

استخر Aave V3: `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`.

| تابع | معنا |
|---|---|
| `supply(asset, amount, onBehalfOf, referralCode)` | واریز وثیقه |
| `borrow(asset, amount, interestRateMode, referralCode, onBehalfOf)` | استقراض |
| `repay(...)` / `withdraw(...)` | بستن موقعیت |
| `getUserAccountData(user)` | تصویر ریسک |
| `getReservesList()` | همه دارایی‌های فهرست‌شده |

`getUserAccountData` شش مقدار برمی‌گرداند، همه به **دلار با ۸ اعشار**:

```
(totalCollateralBase, totalDebtBase, availableBorrowsBase,
 liquidationThreshold, ltv, healthFactor)
```

`healthFactor < 1e18` یعنی امکان لیکویید شدن وجود دارد.

```bash
cast call 0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2 \
  "getUserAccountData(address)(uint256,uint256,uint256,uint256,uint256,uint256)" $YOU
```

**aTokenها** رسیدهای rebasing هستند: موجودی‌شان هر بلوک با تعلق سود رشد می‌کند. موجودی را کش نکنید و فرض نکنید هنوز معتبر است.

---

## ۱۱. Safe — کیف پول مولتی‌سیگ

Safe (قبلاً Gnosis Safe) کیف پول هوشمند استاندارد برای DAOها و خزانه‌هاست. یک Safe یک **پروکسی** است که به یک پیاده‌سازی singleton اشاره می‌کند؛ پیکربندی مالکان/آستانه در storage پروکسی است.

| تابع (روی Safe) | معنا |
|---|---|
| `getOwners()` | آدرس امضاکنندگان |
| `getThreshold()` | تعداد امضای لازم |
| `nonce()` | تعداد تراکنش‌های اجراشده |
| `isOwner(address)` | بررسی عضویت |
| `getModulesPaginated(...)` | ماژول‌های فعال |
| `execTransaction(...)` | اجرای تراکنش تأییدشده |

singleton نسخه ۱٫۳٫۰ (تأییدشده): `0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552` (`VERSION()` مقدار `1.3.0` می‌دهد).

```bash
cast call $SAFE "getOwners()(address[])"
cast call $SAFE "getThreshold()(uint256)"
cast call $SAFE "nonce()(uint256)"
```

### خواندن یک تراکنش Safe

تراکنش Safe یک ساختار است:

```
to, value, data, operation, safeTxGas, baseGas, gasPrice,
gasToken, refundReceiver, signatures
```

فیلد `data` همان فراخوانی واقعی است. با `cast 4byte-calldata` دیکدش کنید و آدرس `to` را مقایسه کنید — این‌طور یک پیشنهاد مولتی‌سیگ را قبل از امضا بررسی می‌کنید.

**ریسک‌ها:** **ماژول‌های** فعال می‌توانند آستانه را دور بزنند؛ عملیات `delegatecall` کد دلخواه را در storage همان Safe اجرا می‌کند؛ اگر آستانه ۱ باشد، یک کلید مالک کافی است.

---

## ۱۲. ENS — نام، نه آدرس

ENS نام‌های انسانی را به آدرس نگاشت می‌کند. رجیستری: `0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e`.

حل نام دو فراخوانی به‌علاوه یک هش است:

۱. `node = namehash("vitalik.eth")` — هش بازگشتی keccak256 روی برچسب‌ها.
۲. `resolver = registry.resolver(node)`.
۳. `address = resolver.addr(node)`.

```bash
cast namehash vitalik.eth
cast call 0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e "resolver(bytes32)(address)" $NODE
cast call $RESOLVER "addr(bytes32)(address)" $NODE
```

نام **اثبات هویت نیست**: هر کسی می‌تواند `vitalik-eth.eth` یا یک homoglyph ثبت کند. فقط نامی را باور کنید که خودتان از رجیستری و در بلوک مشخص حل کرده‌اید.

---

## ۱۳. الگوهای کنترل دسترسی

دو الگو اکثر قراردادها را پوشش می‌دهند:

| الگو | خواندن |
|---|---|
| `Ownable` | `owner()`، `transferOwnership`، `renounceOwnership` |
| `AccessControl` | `hasRole(bytes32,address)`، `getRoleAdmin(bytes32)`، `DEFAULT_ADMIN_ROLE` |

```bash
cast call $CONTRACT "owner()(address)"
cast call $CONTRACT "hasRole(bytes32,address)(bool)" $ROLE $ACCOUNT
```

همچنین بررسی کنید:

- **Timelock**: `delay()`، `getMinDelay()`، `GRACE_PERIOD()`.
- **مولتی‌سیگ**: `getThreshold()` (Safe).
- **قابل توقف**: `paused()`.
- **قابل ارتقا**: اسلات پیاده‌سازی EIP-1967.

قراردادی که `owner()` آن یک EOA ساده است، یک نقطه اعتماد واحد دارد، هر چقدر هم کدش خوب باشد.

---

## ۱۴. دفترچه آدرس‌های تأییدشده

همه آدرس‌های زیر روی مین‌نت بررسی شده‌اند (کد موجود، فراخوانی موفق):

| قرارداد | آدرس |
|---|---|
| WETH9 | `0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2` |
| DAI | `0x6B175474E89094C44Da98b954EedeAC495271d0F` |
| USDC (پروکسی) | `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` |
| USDT | `0xdAC17F958D2ee523a2206206994597C13D831ec7` |
| روتر Uniswap V2 | `0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D` |
| جفت USDC/WETH یونی‌سواپ V2 | `0xB4e16d0168e52d35CaCD2c6185b44281Ec28C9Dc` |
| استخر USDC/WETH ۰٫۰۵٪ یونی‌سواپ V3 | `0x88e6A0c2dDD26FEEb64F039a2c41296FcB3f5640` |
| کارخانه Uniswap V3 | `0x1F98431c8aD98523631AE4a59f267346ea31F984` |
| استخر Aave V3 | `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2` |
| singleton Safe v1.3.0 | `0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552` |
| کارخانه پروکسی Safe | `0xa6B71E26C5e0845f74c812102Ca7114b6a896AB2` |
| رجیستری ENS | `0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e` |
| Multicall3 | `0xcA11bde05977b3631167028862bE2a173976CA11` |
| Spark sDAI (ERC-4626) | `0x83F20F44975D03b1b09e64809B757c47f942BEeA` |

> آدرس‌ها کد هستند، نه وعده. همیشه قبل از استفاده دوباره بررسی کنید و پیاده‌سازی پشت هر پروکسی را بخوانید.

---

## ۱۵. چک‌لیست خواندن هر استاندارد

### ERC-20

- [ ] `decimals()` — USDC/USDT شش، WETH/DAI هجده
- [ ] `totalSupply()` و `balanceOf` خودتان
- [ ] `allowance(you, spender)` — اگر استفاده نمی‌شود لغو کنید
- [ ] محدودیت انتقال: لیست سیاه، توقف، کارمزد، rebasing
- [ ] سورس تأیید شده؟ پروکسی؟

### ERC-721

- [ ] `ownerOf` (ممکن است revert شود) و `tokenURI`
- [ ] میزبان متادیتا — تغییرناپذیر است؟
- [ ] `isApprovedForAll` — کدام اپراتور می‌تواند NFTهای شما را جابه‌جا کند؟
- [ ] الزام حق امتیاز (یا نبودش)

### ERC-4626

- [ ] `asset()`، `totalAssets()`، `totalSupply()`
- [ ] قیمت سهم و اعشار
- [ ] `maxDeposit` / `maxRedeem` — Vault متوقف است؟
- [ ] کارمزدها، ارتقاپذیری، ریسک استراتژی

### یونی‌سواپ

- [ ] ترتیب `token0` / `token1`
- [ ] ذخایر یا `slot0` در بلوک مشخص
- [ ] سطح کارمزد و اسلیپیج
- [ ] مسیر روتر و `amountOutMin`

### آوی

- [ ] `getUserAccountData` — health factor
- [ ] دارایی وثیقه در برابر بدهی
- [ ] آستانه لیکویید شدن و LTV

### Safe

- [ ] `getOwners()` و `getThreshold()`
- [ ] ماژول‌ها و guard
- [ ] دیکد `data` و بررسی `to`

### ENS

- [ ] `namehash` محاسبه‌شده به‌صورت محلی
- [ ] `resolver()` از رجیستری
- [ ] `addr()` در بلوک مشخص

---

## قدم بعدی

- [خواندن قراردادهای هوشمند اتریوم](reading-ethereum-smart-contracts.md) — چهار لایه، پروکسی‌ها، storage و لاگ‌ها.
- [نمونه‌ها](../../examples/) — خواندن‌های قابل اجرا با viem، ethers، web3.py و cast.
- [دیاگرام‌ها](../../diagrams/) — معماری در یک نگاه.

### مجوز

MIT — استفاده، اشتراک‌گذاری و اقتباس آزاد با ذکر منبع.
