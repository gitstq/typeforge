<div align="center">

# ⚒️ TypeForge

**零依赖 · 代码优先的 Python 运行时数据校验库**

*Fluent schemas, coercion, structured errors — batteries included, dependencies zero.*

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)]()
[![tests](https://img.shields.io/badge/tests-84%20passed-success.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-orange.svg)](CONTRIBUTING.md)

**🌐 语言版本 / Languages：** [简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md)

</div>

---

## 🎉 项目介绍

**TypeForge 是一个零第三方依赖、代码优先（code-first）的 Python 运行时数据校验与解析库。** 用链式调用把「数据长什么样、不合规时错在哪、脏数据如何清洗」一次性声明清楚，随后用一次 `parse()` 拿到干净、强类型的结果。

### 😣 它解决什么痛点

- **外部输入不可信**：HTTP 请求体、查询字符串、表单、环境变量、消息队列消息……进入系统的每一份数据都需要防御性校验，手写 `if/else` 既冗长又容易漏。
- **重依赖型方案的负担**：主流方案普遍绑定注解魔法与较重的依赖树，在 **CLI 工具、Serverless、嵌入式、离线内网、需要 `py3-none-any` 纯净产物** 的场景里显得笨重。
- **错误信息不可机读**：只抛一句英文异常，前端无法逐字段高亮、CI 无法结构化判定、日志无法聚合。
- **Schema 被语言锁死**：TypeScript 生态有 [zod](https://github.com/colinhacks/zod) 这样优秀的代码优先校验库，Python 侧缺少同样轻、同样顺手的对应物。

> 💡 **灵感来源**：本项目受 GitHub Trending 在榜项目 **zod**「代码优先、链式声明、解析与类型一体化」的产品理念启发，**全部代码为独立自研**，并针对 Python 生态做了差异化设计；未复制任何上游代码。

### 🦞 自研差异化亮点

1. **双范式 Schema**：同一套引擎同时支持 **Python 链式 API** 与 **声明式 JSON Spec**（可落库、可走配置中心、可被 CLI 直接消费）。
2. **结构化 Issue 树**：每个错误都带 **JSONPath 定位 + 稳定错误码 + 可序列化载荷**，一次返回全部问题，而不是遇到第一个就崩溃。
3. **脏数据管线**：`preprocess → 类型/约束校验 → refine → transform` 四段管线，**强转（coerce）能力内建**，查询串/环境变量等字符串输入开箱即用。
4. **零依赖环境变量装载器**：`load_env()` 直接把 `.env` 与 `os.environ` 校验成强类型配置，支持嵌套映射（`DB__POOL_SIZE`）、JSON 数组与 `.env` 模板自动生成。
5. **标准 JSON Schema 导出**：链式 Schema 一键导出 **JSON Schema 2020-12**，与 OpenAPI、表单引擎、代码生成器无缝互通。
6. **CI 友好的 CLI**：`typeforge validate / env / jsonschema`，**语义化退出码**（0 通过 / 1 校验失败 / 2 输入错误），可直接嵌进流水线门禁。
7. **真正零依赖**：只使用 Python 标准库，Python ≥ 3.8 全平台通用，单测 84 项全部通过。

---

## ✨ 核心特性

### 🧱 完备的类型系统

- **标量类型**：`str()`、`integer()`、`number()`、`boolean()`、`null()`、`any()`、`never()`、`literal()`、`enumeration()`
- **组合类型**：`object()`、`list_()`、`tuple_()`、`record()`、`union()`、`discriminated_union()`、`intersection()`
- **修饰能力**：`.optional()` / `.nullable()` / `.default()` / `.describe()` / `.label()`

### 🔒 丰富的内建约束

| 类型 | 约束方法（节选） |
| --- | --- |
| 字符串 | `.min() .max() .length() .pattern() .email() .uuid() .url() .ipv4() .ipv6() .datetime() .iso_date() .starts_with() .ends_with() .contains() .stripped() .lower() .upper()` |
| 数值 | `.greater_than() .min() .less_than() .max() .multiple_of() .positive() .non_negative() .negative() .finite() .port()`（整数专用） |
| 布尔 | 严格模式 + `.coerce()` 识别 `true/1/yes/on` 等常见写法 |
| 数组 | `.min_len() .max_len() .length() .nonempty() .unique_values()` |
| 对象 | 未知键三策略 `ignore / reject / passthrough`，`.partial() .pick() .omit() .extend()` |

### 🧼 数据清洗与派生

- **`.coerce()`**：字符串 → 整数/浮点/布尔，`"8080"` 直接变 `8080`
- **`.preprocess(fn)`**：校验前任意自定义清洗（去符号、单位换算……）
- **`.transform(fn)`**：校验通过后派生新值（单位换算、规范化、构造对象）
- **`.refine(fn, message, code)`**：自定义跨字段/业务规则，错误码可自定义

### 🧾 结构化错误

```text
3 validation issue(s) found:
  - $.name [min_length]: expected at least 1 character(s), received 0
  - $.age [ge]: expected >= 0, received -1
  - $.email [format]: invalid email: not a valid email address
```

每个 Issue 都可序列化为：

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

### 🧩 工程化友好

- **PEP 621** 标准 `pyproject.toml`，`src/` 布局，**PEP 561** `py.typed` 标记，类型提示完整
- 产出 **`py3-none-any` 通用 Wheel**，Windows / macOS / Linux 全平台一致
- 标准库 `unittest` 测试套件，**不依赖 pytest 也能跑**
- 自带命令行入口，适配 GitHub Actions / GitLab CI / pre-commit 门禁

---

## 🚀 快速开始

### 📋 环境要求

| 项目 | 要求 |
| --- | --- |
| Python | **3.8 / 3.9 / 3.10 / 3.11 / 3.12 / 3.13**（CPython 全平台） |
| 运行时依赖 | **0 个**（仅标准库） |
| 操作系统 | Windows / macOS / Linux 任意 |

### 📦 安装

```bash
# 从 PyPI 风格安装（源码目录内）
pip install typeforge

# 或安装当前仓库源码
git clone https://github.com/gitstq/typeforge.git
cd typeforge
pip install .

# 开发模式（可选）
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

# ✅ 通过：返回清洗后的强类型字典
print(User.parse({"name": "Qiqi", "age": 28, "email": "qiqi@example.com"}))
# {'name': 'Qiqi', 'age': 28, 'email': 'qiqi@example.com', 'role': 'member'}

# ❌ 不通过：safe_parse 一次性收集全部问题
result = User.safe_parse({"name": "", "age": -1, "email": "bad"})
for issue in result.issues:
    print(issue.path_str, issue.code, issue.message)
```

### 🖥️ 命令行 30 秒上手

```bash
# 用声明式 spec 校验 JSON 文件（退出码即结果）
typeforge validate -s examples/user_spec.json -d user.json

# 导出标准 JSON Schema
typeforge jsonschema -s examples/user_spec.json

# 校验并装载 .env 配置
typeforge env -s config_spec.json -e .env
```

### ✅ 运行测试与示例

```bash
# 零依赖跑测试（标准库 unittest）
python -m unittest discover -s tests -t . -v

# 逐个运行示例
python examples/01_basic.py
python examples/05_declarative_spec.py

# 或者使用 Makefile
make test
make demo
```

---

## 📖 详细使用指南

### 1️⃣ 两种执行方式：`parse` vs `safe_parse`

```python
# parse：失败即抛 TypeForgeError（ValueError 子类）
try:
    clean = User.parse(raw)
except tf.TypeForgeError as e:
    print(e.to_list())          # 机读
    print(e.format_text())      # 人读

# safe_parse：永不抛异常，返回 ParseResult
r = User.safe_parse(raw)
if r.success:
    clean = r.value
else:
    issues = r.issues           # List[Issue]
```

### 2️⃣ 字符串：语义格式与规范化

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

### 3️⃣ 数值：严格区分布尔、支持区间与步长

```python
Port = tf.integer().port()                 # 1..65535
Port.parse("443")                          # ❌ 字符串不会被默默接受
Port.coerce().parse("443")                 # ✅ 显式强转 -> 443

tf.number().min(0).max(1).multiple_of(0.25).parse(0.75)

# 注意：Python 中 bool 是 int 的子类，TypeForge 会严格拒绝
tf.integer().is_valid(True)                # -> False
```

### 4️⃣ 对象：未知键策略与派生结构

```python
Strict = tf.object({"a": tf.str()}, extra="reject")   # 多一个键都报错
Loose  = tf.object({"a": tf.str()}, extra="ignore")   # 默认：丢弃多余键
Keep   = tf.object({"a": tf.str()}, extra="passthrough")  # 原样保留

Patch = Strict.partial()                  # 全部字段变可选
AC    = Strict.pick("a")                  # 只保留部分字段
BC    = Strict.omit("a")                  # 剔除部分字段
Next  = Strict.extend({"b": tf.integer()})# 追加字段
```

### 5️⃣ 数组 / 元组 / 记录

```python
tf.list_(tf.integer()).min_len(1).unique_values().parse([1, 2, 3])

tf.tuple_([tf.str(), tf.integer()]).parse(["x", 1])          # -> ('x', 1)
tf.tuple_([tf.str()], rest=tf.integer()).parse(["x", 1, 2])  # 变长尾部

# 键、值分别约束的自由映射
tf.record(tf.str(), tf.integer()).parse({"a": 1, "b": 2})
```

### 6️⃣ 联合类型与可辨识联合（Tagged Union）

```python
tf.union([tf.integer(), tf.str()]).parse(3)

Event = tf.discriminated_union("type", {
    "click":  tf.object({"type": tf.literal("click"),  "x": tf.integer()}),
    "submit": tf.object({"type": tf.literal("submit"), "form_id": tf.str()}),
})
Event.parse({"type": "click", "x": 9})
```

### 7️⃣ 可选 / 可空 / 默认值

```python
tf.object({
    "nickname": tf.str().optional(),          # 缺失则该键被省略
    "remark":   tf.str().nullable(),          # 允许显式传 None
    "page":     tf.integer().default(1),      # 缺失时填默认值
    "trace_id": tf.str().default(uuid.uuid4), # 传入工厂函数，每次新生成
    "tags":     tf.list_(tf.str()).default(list),
})
```

> 🔒 **链式调用不可变**：每个 `.xxx()` 都返回新 Schema，基础 Schema 可安全复用、跨请求共享。

### 8️⃣ 四段数据管线：preprocess → 校验 → refine → transform

```python
Money = (
    tf.str()
    .preprocess(lambda v: v.replace("$", "").strip())  # ① 清洗
    .transform(float)                                  # ③ 校验后转型（等价写法见 coerce）
)

Page = (
    tf.integer().coerce()                              # ① 内建强转
      .min(1).max(100)                                 # ② 约束
      .refine(lambda v: v % 2 == 1, "page must be odd", "odd_page")  # ③ 业务规则
      .transform(lambda v: (v - 1) // 10)             # ④ 派生
)
```

### 9️⃣ 声明式 JSON Spec：不写 Python 也能描述 Schema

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

# 反向导出，运行时 Schema 也能落库
schema.to_spec()
```

完整示例见 [`examples/user_spec.json`](examples/user_spec.json)。

### 🔟 导出标准 JSON Schema（2020-12）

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

### 1️⃣1️⃣ 环境变量 → 强类型配置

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

# 反向生成 .env 脚手架（含描述注释与 required 标记）
print(tf.dump_env_template(Config, prefix="APP_"))
```

### 1️⃣2️⃣ CLI 参考手册

| 命令 | 作用 | 关键参数 |
| --- | --- | --- |
| `typeforge validate` | 用 spec 校验 JSON 文件 | `-s/--schema`、`-d/--data`（均支持 `-` 读标准输入）、`-f text/json` |
| `typeforge jsonschema` | spec → JSON Schema 2020-12 | `-s/--schema` |
| `typeforge env` | 校验并输出环境配置 JSON | `-s/--schema`、`-e/--env-file`、`-p/--prefix` |
| `typeforge --version` | 查看版本 | — |

**退出码语义**：`0` 校验通过；`1` 数据校验失败（Issue 输出到 stderr）；`2` 文件缺失、JSON 解析失败、spec 非法等使用错误。

### 1️⃣3️⃣ 公开 API 速查

```text
类型构建：str / integer / number / boolean / null / any_ / never / literal / enumeration
组合构建：object / list_ / tuple_ / record / union / discriminated_union / intersection
互操作：  from_spec / to_spec / to_json_schema
环境变量：load_env / dump_env_template / parse_dotenv
异常模型：TypeForgeError / Issue / ParseResult
```

### 📺 运行效果（终端演示占位）

```text
$ typeforge validate -s examples/user_spec.json -d user.json --format json
{
  "success": true,
  "data": {"username": "qiqi", "email": "qi@x.io", "age": 27, "role": "guest"}
}
```

> 演示动图 / 终端录屏将持续补充于此。

---

## 💡 设计思路与迭代规划

### 🧠 设计理念

1. **库即规则，不是框架**：不绑定 Web 框架、不要求继承基类、不侵入你的数据模型；任何 Python 程序都能在 3 行内接入。
2. **显式优于魔法**：强转必须调用 `.coerce()` 而不是猜测用户意图；未知键默认安全丢弃，拒绝策略显式声明。
3. **一次返回全部错误**：批量收集 Issue，便于表单逐字段回显，避免「改一个错、再跑、再错一个」的折磨。
4. **不可变链式 Schema**：Builder 每次返回克隆，Schema 可作为模块级常量复用而不存在共享状态污染。
5. **零依赖是特性，不是口号**：只用标准库，保证可审计、可离线、可被任意项目 vendored，供应链攻击面为零。

### 🧪 技术选型理由

| 选择 | 理由 |
| --- | --- |
| 纯标准库 Python | 零供应链风险，`py3-none-any` 一份产物全平台运行 |
| `dataclasses` 承载 Issue/Result | 轻量、可序列化、类型清晰，避免引入 pydantic 等重依赖 |
| `src/` 布局 + PEP 621 | 防止「本地能跑、装完跑不了」的经典打包陷阱 |
| `unittest` 而非 pytest | 测试套件本身也零依赖，克隆即可 `python -m unittest` |
| JSON Spec 双范式 | 让 Schema 脱离 Python 代码也能流转（配置中心、多语言客户端、CLI） |

### 🗺️ 迭代路线图（Roadmap）

| 版本 | 规划方向 |
| --- | --- |
| **v1.0（当前）** | 全量标量/组合类型、四段管线、结构化 Issue、JSON Spec、JSON Schema 导出、env 装载、CLI |
| v1.1 | 字符串更多语义格式（hostname、slug、JSON Web Token 片段）、Issue 消息 i18n（中文模板） |
| v1.2 | 递归 Schema / 自引用树模型、函数式 `picklist`、跨字段 refine 上下文 |
| v1.3 | 性能基准套件与缓存编译、mypy 插件（从链式 Schema 推导结果类型） |
| v2.0（构想） | 异步 refine/transform、Schema diff、从 JSON 样本反推 Schema |

### 🙋 社区贡献方向

- 补充更多语义格式与业务约束（如 IBAN、ULID、CUID、时区感知时间）
- 完善错误消息的多语言模板
- 对标主流生态的互操作测试（OpenAPI / JSON Schema Test Suite）
- 性能优化与边界 fuzz 测试

---

## 📦 打包与部署指南

> TypeForge 属于 **工具库 / 组件库** 类项目：跨平台能力由 Python 解释器与通用 Wheel 保证，**无需下载平台二进制**，开箱即集成。

### 方式一：pip 安装（推荐）

```bash
pip install .
pip install -e .          # 开发可编辑模式
```

### 方式二：构建通用 Wheel

```bash
# 产出 dist/typeforge-1.0.0-py3-none-any.whl，一份产物全平台通用
python -m pip wheel . --no-deps -w dist
# 或
make wheel
```

### 方式三：直接 Vendor 进项目

`src/typeforge` 目录无任何外部依赖，可整体复制进你的项目内使用，适用于严格离线环境。

### 🤖 在 CI 中作为数据门禁（GitHub Actions 示例）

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
      # 校验失败时本步骤以退出码 1 失败，阻断流水线
      - run: typeforge validate -s schemas/request.spec.json -d fixtures/request.json
```

### 🧩 兼容环境矩阵

| Python | 3.8 | 3.9 | 3.10 | 3.11 | 3.12 | 3.13 |
| --- | --- | --- | --- | --- | --- | --- |
| 支持 | ✅ | ✅ | ✅（开发/测试环境） | ✅ | ✅ | ✅ |

| 平台 | Windows | macOS | Linux |
| --- | --- | --- | --- |
| 支持 | ✅ | ✅ | ✅（已实测） |

---

## 🤝 贡献指南

欢迎每一个 Issue、PR 与想法！提交前请阅读完整的 [**CONTRIBUTING.md**](CONTRIBUTING.md)。

### 🌿 快速流程

1. Fork 仓库并从 `main` 切出特性分支：`feat/your-topic`、`fix/your-topic`
2. 提交信息遵循 **Angular Conventional Commits**：
   - `feat: 新增功能`
   - `fix: 修复问题`
   - `docs: 文档更新`
   - `test: 测试相关`
   - `refactor: 代码重构（不改变外部行为）`
   - `chore: 工程化/杂项`
3. **为新行为补充 `tests/` 用例**，确保 `python -m unittest discover -s tests -t .` 全绿
4. 发起 PR，并在描述中说明动机、用法与兼容性影响

### 🐞 Issue 反馈规则

- Bug：附上最小复现脚本、Python 版本、操作系统与实际/预期输出
- 功能建议：说明使用场景与期望 API 形态
- 安全问题：**不要公开 Issue**，请通过仓库 Security 渠道私下披露

---

## 📄 开源协议说明

本项目基于 **[MIT License](LICENSE)** 开源，允许商业使用、修改、分发与私有化部署，唯一要求是保留版权与许可声明。

```
Copyright (c) 2026 TypeForge Contributors
```

<div align="center">

⚒️ **If TypeForge saves your time, a Star is the best encouragement.** ⭐

</div>
