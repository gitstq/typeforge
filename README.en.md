<div align="center">

# ⚒️ TypeForge

**A zero-dependency, code-first runtime data validation library for Python**

*Fluent schemas, coercion, structured errors — batteries included, dependencies zero.*

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![dependencies](https://img.shields.io/badge/dependencies-0-brightgreen.svg)]()
[![tests](https://img.shields.io/badge/tests-84%20passed-success.svg)]()
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-orange.svg)](CONTRIBUTING.md)

**🌐 Languages：** [简体中文](README.md) ｜ [繁體中文](README.zh-TW.md) ｜ [English](README.en.md)

</div>

---

## 🎉 Introduction

**TypeForge is a zero-dependency, code-first library for validating and parsing runtime data in Python.** Declare what your data looks like with a fluent, chainable API, describe how dirty input should be cleaned, and call a single `parse()` to get back clean, strongly-typed results — or a complete, machine-readable list of every problem found.

### 😣 The pain it removes

- **You cannot trust external input.** Request bodies, query strings, form payloads, environment variables, queue messages — every boundary needs defensive validation, and hand-written `if/else` stacks are noisy and leaky.
- **Heavyweight alternatives cost too much.** Annotation magic and deep dependency trees are a poor fit for **CLIs, serverless functions, air-gapped environments** and anyone who wants a clean `py3-none-any` artifact.
- **Error strings are not data.** A single raised sentence cannot drive per-field UI highlights, CI gating or log aggregation.
- **Great ergonomics were locked behind TypeScript.** The TS world has [zod](https://github.com/colinhacks/zod); Python deserved an equally small, equally pleasant counterpart.

> 💡 **Inspiration:** TypeForge is inspired by zod's product philosophy (code-first, chainable declarations, parsing and typing as one motion). **All code was written from scratch** with Python-specific differentiation; no upstream code was copied.

### 🦞 What makes it different

1. **Two authoring paradigms, one engine** — a fluent Python API *and* a declarative JSON Spec you can store in config, a database or feed straight to the CLI.
2. **A structured issue tree** — every error carries a **JSONPath, a stable error code and a JSON-serialisable payload**; all problems are reported in one pass.
3. **A dirty-data pipeline** — `preprocess → type/constraint checks → refine → transform`, with **built-in coercion** for stringly-typed input such as query strings and env vars.
4. **A zero-dependency environment loader** — `load_env()` turns `.env` files and `os.environ` into a typed config, with nested keys (`DB__POOL_SIZE`), JSON arrays and automatic `.env` scaffolding.
5. **Standard JSON Schema export** — emit **JSON Schema 2020-12** for OpenAPI, form engines and code generators.
6. **A CI-friendly CLI** — `typeforge validate / env / jsonschema` with **semantic exit codes** (0 ok / 1 invalid / 2 usage error).
7. **Genuinely dependency-free** — standard library only, Python 3.8+, identical behaviour on every platform, backed by 84 passing tests.

---

## ✨ Features

### 🧱 A complete type system

- **Scalars:** `str()`, `integer()`, `number()`, `boolean()`, `null()`, `any()`, `never()`, `literal()`, `enumeration()`
- **Composites:** `object()`, `list_()`, `tuple_()`, `record()`, `union()`, `discriminated_union()`, `intersection()`
- **Modifiers:** `.optional()` / `.nullable()` / `.default()` / `.describe()` / `.label()`

### 🔒 Rich built-in constraints

| Type | Constraint methods (selection) |
| --- | --- |
| String | `.min() .max() .length() .pattern() .email() .uuid() .url() .ipv4() .ipv6() .datetime() .iso_date() .starts_with() .ends_with() .contains() .stripped() .lower() .upper()` |
| Number | `.greater_than() .min() .less_than() .max() .multiple_of() .positive() .non_negative() .negative() .finite() .port()` (integers) |
| Boolean | Strict mode plus `.coerce()` for `true/1/yes/on` style values |
| Array | `.min_len() .max_len() .length() .nonempty() .unique_values()` |
| Object | Three unknown-key policies (`ignore / reject / passthrough`) and `.partial() .pick() .omit() .extend()` |

### 🧼 Cleaning and deriving data

- **`.coerce()`** — strings to ints/floats/booleans; `"8080"` becomes `8080`
- **`.preprocess(fn)`** — arbitrary cleaning before validation (strip symbols, unit conversion…)
- **`.transform(fn)`** — derive new values after validation (normalisation, object construction)
- **`.refine(fn, message, code)`** — custom business rules with your own error codes

### 🧾 Structured errors

```text
3 validation issue(s) found:
  - $.name [min_length]: expected at least 1 character(s), received 0
  - $.age [ge]: expected >= 0, received -1
  - $.email [format]: invalid email: not a valid email address
```

Every issue serialises cleanly:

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

### 🧩 Engineering-ready

- **PEP 621** `pyproject.toml`, `src/` layout, **PEP 561** `py.typed` marker, full type hints
- Builds a universal **`py3-none-any` wheel** — one artifact for Windows, macOS and Linux
- A standard-library `unittest` suite — **pytest is not required**
- First-class CLI for GitHub Actions, GitLab CI and pre-commit gates

---

## 🚀 Quick Start

### 📋 Requirements

| Item | Requirement |
| --- | --- |
| Python | **3.8 / 3.9 / 3.10 / 3.11 / 3.12 / 3.13** (CPython, any platform) |
| Runtime dependencies | **0** (standard library only) |
| OS | Windows / macOS / Linux |

### 📦 Installation

```bash
# Install from a source checkout
git clone https://github.com/gitstq/typeforge.git
cd typeforge
pip install .

# Editable development install
pip install -e .
```

### ⚡ 30-second tour

```python
import typeforge as tf

User = tf.object({
    "name":  tf.str().min(1).max(40),
    "age":   tf.integer().min(0).max(150),
    "email": tf.str().email(),
    "role":  tf.enumeration(["admin", "member"]).default("member"),
}, extra="reject")

# ✅ Returns a clean, typed dict
print(User.parse({"name": "Qiqi", "age": 28, "email": "qiqi@example.com"}))
# {'name': 'Qiqi', 'age': 28, 'email': 'qiqi@example.com', 'role': 'member'}

# ❌ safe_parse collects every issue instead of raising
result = User.safe_parse({"name": "", "age": -1, "email": "bad"})
for issue in result.issues:
    print(issue.path_str, issue.code, issue.message)
```

### 🖥️ 30-second CLI tour

```bash
# Validate a JSON file against a declarative spec (exit code is the verdict)
typeforge validate -s examples/user_spec.json -d user.json

# Emit standard JSON Schema
typeforge jsonschema -s examples/user_spec.json

# Validate and load an .env config
typeforge env -s config_spec.json -e .env
```

### ✅ Tests and examples

```bash
# Dependency-free test suite (stdlib unittest)
python -m unittest discover -s tests -t . -v

# Run any example
python examples/01_basic.py
python examples/05_declarative_spec.py

# Or via the Makefile
make test
make demo
```

---

## 📖 Usage Guide

### 1️⃣ `parse` vs `safe_parse`

```python
# parse() raises TypeForgeError (a ValueError subclass)
try:
    clean = User.parse(raw)
except tf.TypeForgeError as e:
    print(e.to_list())       # machine-readable
    print(e.format_text())   # human-readable

# safe_parse() never raises
r = User.safe_parse(raw)
if r.success:
    clean = r.value
else:
    issues = r.issues        # List[Issue]
```

### 2️⃣ Strings: semantic formats and normalisation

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

### 3️⃣ Numbers: bools rejected, bounds and steps supported

```python
Port = tf.integer().port()                 # 1..65535
Port.parse("443")                          # ❌ strings are not silently accepted
Port.coerce().parse("443")                 # ✅ explicit coercion -> 443

tf.number().min(0).max(1).multiple_of(0.25).parse(0.75)

# In Python bool is a subclass of int — TypeForge rejects it on integer schemas
tf.integer().is_valid(True)                # -> False
```

### 4️⃣ Objects: unknown-key policy and derived shapes

```python
Strict = tf.object({"a": tf.str()}, extra="reject")      # any extra key fails
Loose  = tf.object({"a": tf.str()}, extra="ignore")      # default: drop extras
Keep   = tf.object({"a": tf.str()}, extra="passthrough") # keep extras as-is

Patch = Strict.partial()                  # every field becomes optional
AC    = Strict.pick("a")                  # keep selected fields
BC    = Strict.omit("a")                  # drop selected fields
Next  = Strict.extend({"b": tf.integer()})# add fields
```

### 5️⃣ Arrays / tuples / records

```python
tf.list_(tf.integer()).min_len(1).unique_values().parse([1, 2, 3])

tf.tuple_([tf.str(), tf.integer()]).parse(["x", 1])          # -> ('x', 1)
tf.tuple_([tf.str()], rest=tf.integer()).parse(["x", 1, 2])  # variadic tail

# A free-form mapping with separately typed keys and values
tf.record(tf.str(), tf.integer()).parse({"a": 1, "b": 2})
```

### 6️⃣ Unions and discriminated (tagged) unions

```python
tf.union([tf.integer(), tf.str()]).parse(3)

Event = tf.discriminated_union("type", {
    "click":  tf.object({"type": tf.literal("click"),  "x": tf.integer()}),
    "submit": tf.object({"type": tf.literal("submit"), "form_id": tf.str()}),
})
Event.parse({"type": "click", "x": 9})
```

### 7️⃣ Optional / nullable / defaults

```python
tf.object({
    "nickname": tf.str().optional(),          # missing -> key omitted
    "remark":   tf.str().nullable(),          # explicit None allowed
    "page":     tf.integer().default(1),      # static default
    "trace_id": tf.str().default(uuid.uuid4), # factory default, fresh each time
    "tags":     tf.list_(tf.str()).default(list),
})
```

> 🔒 **Chains are immutable.** Every `.xxx()` call returns a new schema, so base schemas can safely be reused as module-level constants.

### 8️⃣ The four-stage pipeline: preprocess → validate → refine → transform

```python
Money = (
    tf.str()
    .preprocess(lambda v: v.replace("$", "").strip())  # ① clean
    .transform(float)                                  # ③ derive after validation
)

Page = (
    tf.integer().coerce()                              # ① built-in coercion
      .min(1).max(100)                                 # ② constraints
      .refine(lambda v: v % 2 == 1, "page must be odd", "odd_page")  # ③ rule
      .transform(lambda v: (v - 1) // 10)             # ④ derive
)
```

### 9️⃣ Declarative JSON Spec: describe schemas without Python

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

# Runtime schemas serialise back to specs just as easily
schema.to_spec()
```

See [`examples/user_spec.json`](examples/user_spec.json) for a complete example.

### 🔟 Export standard JSON Schema (2020-12)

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

### 1️⃣1️⃣ Environment variables → typed configuration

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

# Scaffold a starter .env (with description comments and required markers)
print(tf.dump_env_template(Config, prefix="APP_"))
```

### 1️⃣2️⃣ CLI reference

| Command | Purpose | Key options |
| --- | --- | --- |
| `typeforge validate` | Validate a JSON file against a spec | `-s/--schema`, `-d/--data` (`-` for stdin), `-f text/json` |
| `typeforge jsonschema` | spec → JSON Schema 2020-12 | `-s/--schema` |
| `typeforge env` | Validate and print env config as JSON | `-s/--schema`, `-e/--env-file`, `-p/--prefix` |
| `typeforge --version` | Print version | — |

**Exit codes:** `0` valid; `1` validation failed (issues on stderr); `2` usage error such as a missing file, bad JSON or invalid spec.

### 1️⃣3️⃣ Public API cheat sheet

```text
Scalars:     str / integer / number / boolean / null / any_ / never / literal / enumeration
Composites:  object / list_ / tuple_ / record / union / discriminated_union / intersection
Interop:     from_spec / to_spec / to_json_schema
Env:         load_env / dump_env_template / parse_dotenv
Error model: TypeForgeError / Issue / ParseResult
```

### 📺 Terminal demo (placeholder)

```text
$ typeforge validate -s examples/user_spec.json -d user.json --format json
{
  "success": true,
  "data": {"username": "qiqi", "email": "qi@x.io", "age": 27, "role": "guest"}
}
```

> Screen recordings and animated demos will be added here over time.

---

## 💡 Design & Roadmap

### 🧠 Design principles

1. **A library of rules, not a framework.** No required base classes, no bound web framework, no invasive data models — integrate in three lines anywhere.
2. **Explicit over magical.** Coercion requires an explicit `.coerce()`; unknown-key policy is declared rather than guessed.
3. **Report every problem at once.** Batch-collected issues make per-field form rendering trivial — no whack-a-mole fixing.
4. **Immutable chainable schemas.** Each builder returns a clone; schemas are safe to share as module-level constants.
5. **Zero dependency is a feature.** Standard library only means auditable, offline-friendly, vendorable code with essentially no supply-chain surface.

### 🧪 Why these technical choices

| Choice | Rationale |
| --- | --- |
| Stdlib-only Python | No supply-chain risk; one `py3-none-any` wheel runs everywhere |
| `dataclasses` for Issue/Result | Lightweight, serialisable, fully typed — no pydantic needed to build a validator |
| `src/` layout + PEP 621 | Avoids the classic "works locally, breaks when installed" trap |
| `unittest` over pytest | The test-suite itself stays dependency-free: clone and run |
| Dual JSON Spec paradigm | Schemas can flow outside Python code (config stores, polyglot clients, CLI) |

### 🗺️ Roadmap

| Release | Direction |
| --- | --- |
| **v1.0 (current)** | Full scalar/composite types, four-stage pipeline, structured issues, JSON Spec, JSON Schema export, env loader, CLI |
| v1.1 | More semantic formats (hostname, slug, ULID, CUID), localisable issue message templates |
| v1.2 | Recursive/self-referential schemas, cross-field refinement context |
| v1.3 | Benchmark suite with compiled-schema caching; a mypy plugin that infers parsed types |
| v2.0 (vision) | Async refine/transform, schema diffing, schema inference from JSON samples |

### 🙋 Ways to contribute

- New semantic formats and business constraints
- Localised message templates
- Interoperability tests against the official JSON Schema Test Suite
- Performance work and boundary fuzz testing

---

## 📦 Packaging & Deployment

> TypeForge is a **library / toolkit** project: cross-platform support comes from the Python interpreter and a universal wheel. **No per-platform binaries are needed** — integrate it directly.

### Option 1: pip (recommended)

```bash
pip install .
pip install -e .          # editable development install
```

### Option 2: Build the universal wheel

```bash
# Produces dist/typeforge-1.0.0-py3-none-any.whl — one artifact, all platforms
python -m pip wheel . --no-deps -w dist
# or
make wheel
```

### Option 3: Vendor the source

The `src/typeforge` package has no external dependencies; copy it into your own tree for strictly air-gapped environments.

### 🤖 CI data-contract gate (GitHub Actions example)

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
      # Exits with code 1 on invalid data, blocking the pipeline
      - run: typeforge validate -s schemas/request.spec.json -d fixtures/request.json
```

### 🧩 Compatibility matrix

| Python | 3.8 | 3.9 | 3.10 | 3.11 | 3.12 | 3.13 |
| --- | --- | --- | --- | --- | --- | --- |
| Support | ✅ | ✅ | ✅ (dev/test env) | ✅ | ✅ | ✅ |

| OS | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Support | ✅ | ✅ | ✅ (tested) |

---

## 🤝 Contributing

Issues, PRs and ideas are very welcome. Please read the full [**CONTRIBUTING.md**](CONTRIBUTING.md) first.

### 🌿 Quick workflow

1. Fork and branch from `main`: `feat/your-topic`, `fix/your-topic`
2. Follow **Angular Conventional Commits**:
   - `feat: add a feature`
   - `fix: patch a bug`
   - `docs: documentation only`
   - `test: tests only`
   - `refactor: internal change with no behaviour change`
   - `chore: tooling and maintenance`
3. **Add `tests/` coverage** for new behaviour; keep `python -m unittest discover -s tests -t .` green
4. Open a PR explaining motivation, usage and compatibility impact

### 🐞 Filing issues

- Bugs: include a minimal reproducer, Python version, OS, and actual vs expected output
- Feature requests: describe the use case and your ideal API shape
- Security reports: please use private disclosure via the repository's Security channel

---

## 📄 License

Released under the **[MIT License](LICENSE)**: commercial use, modification, distribution and private deployment are all permitted, provided the copyright and permission notice is retained.

```
Copyright (c) 2026 TypeForge Contributors
```

<div align="center">

⚒️ **If TypeForge saves your time, a Star is the best encouragement.** ⭐

</div>
