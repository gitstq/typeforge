<div align="center">

# ⚒️ TypeForge

**零相依 · 程式碼優先的 Python 執行期資料驗證函式庫**

*Fluent schemas, coercion, structured errors — batteries included, dependencies zero.*

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)]()
[![tests](https://img.shields.io/badge/tests-84%20passed-success.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-orange.svg)](CONTRIBUTING.md)

**🌐 語言版本：** [简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md)

</div>

---

## 🎉 專案介紹

**TypeForge 是一個零第三方相依、程式碼優先（code-first）的 Python 執行期資料驗證與解析函式庫。** 只要用鏈式呼叫把「資料長什麼樣、不合規時錯在哪、不可信輸入要如何清洗」一次宣告清楚，再呼叫一次 `parse()`，就能拿到乾淨、強型別的結果。

### 😣 它解決了什麼痛點

- **外部輸入不可盡信**：HTTP 請求主體、查詢字串、表單、環境變數、訊息佇列訊息……跨過系統邊界的每份資料都需要防禦性驗證，手工堆疊 `if/else` 既冗長又容易遺漏。
- **重量級方案的負擔**：主流方案往往綁定註解魔法與龐大相依樹，在 **CLI 工具、Serverless、離線內網、需要 `py3-none-any` 乾淨產物** 的情境中格外笨重。
- **錯誤訊息無法被程式讀取**：只丟出一句例外訊息，前端無法逐欄位高亮、CI 無法結構化把關、紀錄無法聚合分析。
- **優秀的開發體驗被 TypeScript 鎖住**：TS 生態系有 [zod](https://github.com/colinhacks/zod) 這樣出色的程式碼優先驗證函式庫，Python 也值得一個同樣輕巧、同樣順手的對應方案。

> 💡 **靈感來源**：本專案認同 zod「程式碼優先、鏈式宣告、解析與型別一體化」的產品理念並受其啟發，**全部程式碼皆為獨立自研**，且針對 Python 生態系做出差異化設計，未複製任何上游程式碼。

### 🦞 自研差異化亮點

1. **雙範式 Schema**：同一套引擎同時支援 **Python 鏈式 API** 與 **宣告式 JSON Spec**（可存入資料庫、設定中心，也能直接被 CLI 使用）。
2. **結構化 Issue 樹**：每個錯誤都帶有 **JSONPath 定位 + 穩定錯誤碼 + 可序列化內容**，一次回傳全部問題，而非遇到第一個就中斷。
3. **髒資料管線**：`preprocess → 型別/約束檢查 → refine → transform` 四段管線，**內建強轉（coerce）能力**，查詢字串、環境變數等字串輸入隨開即用。
4. **零相依環境變數載入器**：`load_env()` 直接把 `.env` 與 `os.environ` 驗證成強型別設定，支援巢狀對應（`DB__POOL_SIZE`）、JSON 陣列，並能自動產生 `.env` 骨架。
5. **標準 JSON Schema 匯出**：鏈式 Schema 一鍵匯出 **JSON Schema 2020-12**，與 OpenAPI、表單引擎、程式碼產生器無縫互通。
6. **CI 友善的 CLI**：`typeforge validate / env / jsonschema`，**語意化結束碼**（0 通過 / 1 驗證失敗 / 2 輸入錯誤），可直接嵌入管線把關。
7. **真正零相依**：只使用 Python 標準函式庫，Python ≥ 3.8 全平台一致，84 項單元測試全數通過。

---

## ✨ 核心特性

### 🧱 完整的型別系統

- **標量型別**：`str()`、`integer()`、`number()`、`boolean()`、`null()`、`any()`、`never()`、`literal()`、`enumeration()`
- **組合型別**：`object()`、`list_()`、`tuple_()`、`record()`、`union()`、`discriminated_union()`、`intersection()`
- **修飾能力**：`.optional()` / `.nullable()` / `.default()` / `.describe()` / `.label()`

### 🔒 豐富的內建約束

| 型別 | 約束方法（節錄） |
| --- | --- |
| 字串 | `.min() .max() .length() .pattern() .email() .uuid() .url() .ipv4() .ipv6() .datetime() .iso_date() .starts_with() .ends_with() .contains() .stripped() .lower() .upper()` |
| 數值 | `.greater_than() .min() .less_than() .max() .multiple_of() .positive() .non_negative() .negative() .finite() .port()`（整數專用） |
| 布林 | 嚴格模式 + `.coerce()` 辨識 `true/1/yes/on` 等常見寫法 |
| 陣列 | `.min_len() .max_len() .length() .nonempty() .unique_values()` |
| 物件 | 未知鍵三策略 `ignore / reject / passthrough`，以及 `.partial() .pick() .omit() .extend()` |

### 🧼 資料清洗與推導

- **`.coerce()`**：字串 → 整數/浮點數/布林，`"8080"` 直接變成 `8080`
- **`.preprocess(fn)`**：驗證前的自訂清洗（去除符號、單位換算……）
- **`.transform(fn)`**：驗證通過後推導新值（正規化、型別轉換、建構物件）
- **`.refine(fn, message, code)`**：自訂商務規則，錯誤碼可自行命名

### 🧾 結構化錯誤

```text
3 validation issue(s) found:
  - $.name [min_length]: expected at least 1 character(s), received 0
  - $.age [ge]: expected >= 0, received -1
  - $.email [format]: invalid email: not a valid email address
```

每個 Issue 都可序列化為：

```json
{
  "path": ["age"],
  "path_str": "$.age",
  "code": "ge",
  "message": "expected >= 0, received -1",
  "expected": 0,
  "received_type": "int"
}
```

### 🧩 工程化友善

- **PEP 621** 標準 `pyproject.toml`、`src/` 佈局、**PEP 561** `py.typed` 標記，型別提示完整
- 產出 **`py3-none-any` 通用 Wheel**，Windows / macOS / Linux 一份產物通用
- 標準函式庫 `unittest` 測試套件，**不需要 pytest 也能執行**
- 內建命令列入口，適配 GitHub Actions / GitLab CI / pre-commit 把關

---

## 🚀 快速開始

### 📋 環境需求

| 項目 | 需求 |
| --- | --- |
| Python | **3.8 / 3.9 / 3.10 / 3.11 / 3.12 / 3.13**（CPython，全平台） |
| 執行期相依 | **0 個**（僅標準函式庫） |
| 作業系統 | Windows / macOS / Linux 皆可 |

### 📦 安裝

```bash
# 從原始碼目錄安裝
git clone https://github.com/gitstq/typeforge.git
cd typeforge
pip install .

# 開發用可編輯安裝（選擇性）
pip install -e .
```

### ⚡ 30 秒上手

```python
import typeforge as tf

User = tf.object({
    "name":  tf.str().min(1).max(40),
    "age":   tf.integer().min(0).max(150),
    "email": tf.str().email(),
    "role":  tf.enumeration(["admin", "member"]).default("member"),
}, extra="reject")

# ✅ 通過：回傳清洗後的強型別字典
print(User.parse({"name": "Qiqi", "age": 28, "email": "qiqi@example.com"}))
# {'name': 'Qiqi', 'age': 28, 'email': 'qiqi@example.com', 'role': 'member'}

# ❌ 不通過：safe_parse 一次收集全部問題
result = User.safe_parse({"name": "", "age": -1, "email": "bad"})
for issue in result.issues:
    print(issue.path_str, issue.code, issue.message)
```

### 🖥️ 命令列 30 秒上手

```bash
# 用宣告式 spec 驗證 JSON 檔案（結束碼即結果）
typeforge validate -s examples/user_spec.json -d user.json

# 匯出標準 JSON Schema
typeforge jsonschema -s examples/user_spec.json

# 驗證並載入 .env 設定
typeforge env -s config_spec.json -e .env
```

### ✅ 執行測試與範例

```bash
# 零相依執行測試（標準函式庫 unittest）
python -m unittest discover -s tests -t . -v

# 逐個執行範例
python examples/01_basic.py
python examples/05_declarative_spec.py

# 或使用 Makefile
make test
make demo
```

---

## 📖 詳細使用指南

### 1️⃣ 兩種執行方式：`parse` vs `safe_parse`

```python
# parse：失敗即拋出 TypeForgeError（ValueError 子類別）
try:
    clean = User.parse(raw)
except tf.TypeForgeError as e:
    print(e.to_list())          # 給程式讀
    print(e.format_text())      # 給人讀

# safe_parse：永不拋例外，回傳 ParseResult
r = User.safe_parse(raw)
if r.success:
    clean = r.value
else:
    issues = r.issues           # List[Issue]
```

### 2️⃣ 字串：語意格式與正規化

```python
Slug = (
    tf.str().stripped().lower()
           .min(3).max(40)
           .pattern(r"^[a-z0-9\-]+$")
)
Slug.parse("  Hello-World  ")     # -> 'hello-world'

tf.str().uuid().parse("123e4567-e89b-12d3-a456-426614174000")
tf.str().url().parse("https://example.com/path")
tf.str().ipv4().parse("127.0.0.1")
tf.str().datetime().parse("2026-08-31T10:00:00")
```

### 3️⃣ 數值：嚴格區分布林、支援區間與步長

```python
Port = tf.integer().port()                 # 1..65535
Port.parse("443")                          # ❌ 字串不會被默默接受
Port.coerce().parse("443")                 # ✅ 明確強轉 -> 443

tf.number().min(0).max(1).multiple_of(0.25).parse(0.75)

# 注意：Python 中 bool 是 int 的子類別，TypeForge 會嚴格拒絕
tf.integer().is_valid(True)                # -> False
```

### 4️⃣ 物件：未知鍵策略與衍生結構

```python
Strict = tf.object({"a": tf.str()}, extra="reject")      # 多一個鍵都報錯
Loose  = tf.object({"a": tf.str()}, extra="ignore")      # 預設：丟棄多餘鍵
Keep   = tf.object({"a": tf.str()}, extra="passthrough") # 原樣保留

Patch = Strict.partial()                  # 全部欄位變成可選
AC    = Strict.pick("a")                  # 只保留部分欄位
BC    = Strict.omit("a")                  # 移除部分欄位
Next  = Strict.extend({"b": tf.integer()})# 追加欄位
```

### 5️⃣ 陣列 / 元組 / 紀錄（Record）

```python
tf.list_(tf.integer()).min_len(1).unique_values().parse([1, 2, 3])

tf.tuple_([tf.str(), tf.integer()]).parse(["x", 1])          # -> ('x', 1)
tf.tuple_([tf.str()], rest=tf.integer()).parse(["x", 1, 2])  # 可變長尾部

# 鍵、值分別約束的自由對應
tf.record(tf.str(), tf.integer()).parse({"a": 1, "b": 2})
```

### 6️⃣ 聯集型別與可辨識聯集（Tagged Union）

```python
tf.union([tf.integer(), tf.str()]).parse(3)

Event = tf.discriminated_union("type", {
    "click":  tf.object({"type": tf.literal("click"),  "x": tf.integer()}),
    "submit": tf.object({"type": tf.literal("submit"), "form_id": tf.str()}),
})
Event.parse({"type": "click", "x": 9})
```

### 7️⃣ 可選 / 可空 / 預設值

```python
tf.object({
    "nickname": tf.str().optional(),          # 缺少時該鍵被省略
    "remark":   tf.str().nullable(),          # 允許明確傳入 None
    "page":     tf.integer().default(1),      # 缺少時填入預設值
    "trace_id": tf.str().default(uuid.uuid4), # 傳入工廠函式，每次重新產生
    "tags":     tf.list_(tf.str()).default(list),
})
```

> 🔒 **鏈式呼叫不可變**：每個 `.xxx()` 都回傳新的 Schema，基礎 Schema 可安全重用、跨請求共享。

### 8️⃣ 四段資料管線：preprocess → 驗證 → refine → transform

```python
Money = (
    tf.str()
    .preprocess(lambda v: v.replace("$", "").strip())  # ① 清洗
    .transform(float)                                  # ③ 驗證後轉型
)

Page = (
    tf.integer().coerce()                              # ① 內建強轉
      .min(1).max(100)                                 # ② 約束
      .refine(lambda v: v % 2 == 1, "page must be odd", "odd_page")  # ③ 商務規則
      .transform(lambda v: (v - 1) // 10)             # ④ 推導
)
```

### 9️⃣ 宣告式 JSON Spec：不寫 Python 也能描述 Schema

```python
spec = {
    "type": "object",
    "extra": "reject",
    "fields": {
        "username": {"type": "string", "constraints": {"min": 3, "max": 20}},
        "age": {"type": "integer",
                "constraints": {"ge": 0, "coerce": True},
                "optional": True},
    },
}
schema = tf.from_spec(spec)
schema.parse({"username": "qiqi", "age": "27"})

# 反向匯出，執行期 Schema 也能存入設定
schema.to_spec()
```

完整範例請見 [`examples/user_spec.json`](examples/user_spec.json)。

### 🔟 匯出標準 JSON Schema（2020-12）

```python
import json
import typeforge as tf

schema = tf.object({"email": tf.str().email()})
print(json.dumps(tf.to_json_schema(schema), indent=2, ensure_ascii=False))
# {
#   "$schema": "https://json-schema.org/draft/2020-12/schema",
#   "type": "object",
#   "properties": {"email": {"type": "string", "format": "email"}},
#   "required": ["email"],
#   "additionalProperties": true
# }
```

### 1️⃣1️⃣ 環境變數 → 強型別設定

```python
# .env
# APP_HTTP__PORT=8443
# APP_DEBUG=true
# APP_CORS_ORIGINS=["https://a.example","https://b.example"]

Config = tf.object({
    "debug": tf.boolean().default(False),
    "http": tf.object({
        "host": tf.str().default("0.0.0.0"),
        "port": tf.integer().coerce().port(),
    }),
    "cors_origins": tf.list_(tf.str()),
})

cfg = tf.load_env(Config, env_file=".env", prefix="APP_")
# {'debug': True, 'http': {'host': '0.0.0.0', 'port': 8443},
#  'cors_origins': ['https://a.example', 'https://b.example']}

# 反向產生 .env 骨架（含描述註解與 required 標記）
print(tf.dump_env_template(Config, prefix="APP_"))
```

### 1️⃣2️⃣ CLI 參考手冊

| 指令 | 作用 | 關鍵參數 |
| --- | --- | --- |
| `typeforge validate` | 用 spec 驗證 JSON 檔案 | `-s/--schema`、`-d/--data`（皆可用 `-` 讀標準輸入）、`-f text/json` |
| `typeforge jsonschema` | spec → JSON Schema 2020-12 | `-s/--schema` |
| `typeforge env` | 驗證並輸出環境設定 JSON | `-s/--schema`、`-e/--env-file`、`-p/--prefix` |
| `typeforge --version` | 檢視版本 | — |

**結束碼語意**：`0` 驗證通過；`1` 資料驗證失敗（Issue 輸出至 stderr）；`2` 檔案遺失、JSON 解析失敗、spec 不合法等使用錯誤。

### 1️⃣3️⃣ 公開 API 速查

```text
型別建構：str / integer / number / boolean / null / any_ / never / literal / enumeration
組合建構：object / list_ / tuple_ / record / union / discriminated_union / intersection
互通操作：from_spec / to_spec / to_json_schema
環境變數：load_env / dump_env_template / parse_dotenv
錯誤模型：TypeForgeError / Issue / ParseResult
```

### 📺 執行效果（終端機展示預留位）

```text
$ typeforge validate -s examples/user_spec.json -d user.json --format json
{
  "success": true,
  "data": {"username": "qiqi", "email": "qi@x.io", "age": 27, "role": "guest"}
}
```

> 終端機錄影與操作動圖將持續補充於此。

---

## 💡 設計思路與迭代規劃

### 🧠 設計理念

1. **是規則函式庫，不是框架**：不綁定 Web 框架、不要求繼承基礎類別、不侵入資料模型，任何 Python 程式都能在 3 行內完成接入。
2. **明確優於魔法**：強轉必須明確呼叫 `.coerce()`，绝不猜測使用者意圖；未知鍵預設安全丟棄，拒絕策略需顯式宣告。
3. **一次回傳全部錯誤**：批量收集 Issue，方便表單逐欄回顯，告訴你「改一個錯、再跑、再錯一個」的折磨。
4. **不可變鏈式 Schema**：Builder 每次回傳克隆，Schema 可作為模組層級常態重用，不存在共享狀態污染。
5. **零相依是特性，不是口號**：只使用標準函式庫，可稽核、可離線、可被任意專案直接內嵌，供應鏈攻擊面趨近於零。

### 🧪 技術選型理由

| 選擇 | 理由 |
| --- | --- |
| 純標準函式庫 Python | 零供應鏈風險，一份 `py3-none-any` 產物全平台執行 |
| 以 `dataclasses` 承載 Issue/Result | 輕量、可序列化、型別清晰，不需為了做驗證而引入重依賴 |
| `src/` 佈局 + PEP 621 | 避免「本機能跑、裝完卻不能跑」的經典打包陷阱 |
| `unittest` 而非 pytest | 測試套件本身也零相依，克隆後即可執行 |
| JSON Spec 雙範式 | 讓 Schema 脫離 Python 程式碼也能流通（設定中心、多語言客戶端、CLI） |

### 🗺️ 迭代路線圖（Roadmap）

| 版本 | 規劃方向 |
| --- | --- |
| **v1.0（目前）** | 全量標量/組合型別、四段管線、結構化 Issue、JSON Spec、JSON Schema 匯出、env 載入、CLI |
| v1.1 | 更多語意格式（hostname、slug、ULID、CUID）、Issue 訊息多語系模板 |
| v1.2 | 遞迴／自我引用 Schema、跨欄位 refine 上下文 |
| v1.3 | 效能基準套件與快取編譯、mypy 外掛（從鏈式 Schema 推導結果型別） |
| v2.0（構想） | 非同步 refine/transform、Schema diff、從 JSON 樣本反推 Schema |

### 🙋 社群貢獻方向

- 補充更多語意格式與商務約束（如 IBAN、ULID、時區感知時間）
- 完善錯誤訊息的多語言模板
- 對標主流生態系的互通測試（OpenAPI / JSON Schema Test Suite）
- 效能最佳化與邊界模糊測試（fuzz）

---

## 📦 打包與部署指南

> TypeForge 屬於 **工具庫 / 元件庫** 類型專案：跨平台能力由 Python 直譯器與通用 Wheel 保證，**不需下載平台專屬執行檔**，開箱即可整合。

### 方式一：pip 安裝（推薦）

```bash
pip install .
pip install -e .          # 開發可編輯模式
```

### 方式二：建置通用 Wheel

```bash
# 產出 dist/typeforge-1.0.0-py3-none-any.whl，一份產物全平台通用
python -m pip wheel . --no-deps -w dist
# 或
make wheel
```

### 方式三：直接內嵌（Vendor）

`src/typeforge` 目錄沒有任何外部相依，可整包複製進你的專案使用，適用於嚴格離線環境。

### 🤖 在 CI 中作為資料把關（GitHub Actions 範例）

```yaml
name: data-contract
on: [push]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install typeforge
      # 驗證失敗時本步驟以結束碼 1 失敗，阻斷管線
      - run: typeforge validate -s schemas/request.spec.json -d fixtures/request.json
```

### 🧩 相容環境矩陣

| Python | 3.8 | 3.9 | 3.10 | 3.11 | 3.12 | 3.13 |
| --- | --- | --- | --- | --- | --- | --- |
| 支援 | ✅ | ✅ | ✅（開發／測試環境） | ✅ | ✅ | ✅ |

| 平台 | Windows | macOS | Linux |
| --- | --- | --- | --- |
| 支援 | ✅ | ✅ | ✅（已實測） |

---

## 🤝 貢獻指南

歡迎每一個 Issue、PR 與點子！送出前請先閱讀完整的 [**CONTRIBUTING.md**](CONTRIBUTING.md)。

### 🌿 快速流程

1. Fork 專案並從 `main` 切出特性分支：`feat/your-topic`、`fix/your-topic`
2. 提交訊息遵循 **Angular Conventional Commits**：
   - `feat: 新增功能`
   - `fix: 修復問題`
   - `docs: 文件更新`
   - `test: 測試相關`
   - `refactor: 程式重構（不改變外部行為）`
   - `chore: 工程化／雜項`
3. **為新行為補上 `tests/` 測試案例**，確保 `python -m unittest discover -s tests -t .` 全綠
4. 發起 PR，並在描述中說明動機、用法與相容性影響

### 🐞 Issue 回報原則

- Bug：附上最小重現腳本、Python 版本、作業系統，以及實際／預期輸出
- 功能建議：說明使用情境與期望的 API 型態
- 安全問題：**請勿公開 Issue**，透過專案 Security 管道私下揭露

---

## 📄 開源授權說明

本專案以 **[MIT License](LICENSE)** 授權開源，允許商業使用、修改、散布與私有化部署，唯一要求是保留版權與授權聲明。

```
Copyright (c) 2026 TypeForge Contributors
```

<div align="center">

⚒️ **如果 TypeForge 幫你省下了時間，一顆 Star 就是最好的鼓勵。** ⭐

</div>
