# Changelog

All notable changes to **TypeForge** are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-08-31

### Added
- Code-first, fluent schema API: `str()`, `integer()`, `number()`, `boolean()`,
  `literal()`, `enumeration()`, `object()`, `list_()`, `tuple_()`, `record()`,
  `union()` and discriminated unions.
- `parse()` / `safe_parse()` execution model with a structured, JSON-serialisable
  issue tree (JSON-style paths, machine-readable error codes).
- Constraint builders for strings (length, regex, email/URL/UUID/IPv4/ISO-datetime
  formats), numbers (bounds, `multiple_of`, `port`) and collections
  (length bounds, uniqueness, unknown-key policies).
- Input pipelines: `preprocess()` / `coerce()` for dirty data and `transform()`
  for post-validation derivation.
- Zero-dependency environment loader `load_env()` with `.env` parsing, nested
  key mapping (`__`), string coercion and `dump_env_template()` scaffolding.
- Declarative JSON Spec authoring: `from_spec()` / `to_spec()` — schemas can be
  stored in JSON/YAML-like config and consumed without writing Python.
- JSON Schema 2020-12 export via `to_json_schema()`.
- A CI-friendly command line: `typeforge validate`, `typeforge env`,
  `typeforge jsonschema` with semantic exit codes.
- Full standard-library `unittest` suite covering every module.
- Trilingual documentation: Simplified Chinese, Traditional Chinese, English.

[1.0.0]: https://github.com/gitstq/typeforge/releases/tag/v1.0.0
