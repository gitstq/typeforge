"""Zero-dependency ``.env`` parsing and schema-bound configuration loading."""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Mapping, Optional

from . import composites as C
from . import primitives as P
from .types import Schema


def parse_dotenv(text: str) -> Dict[str, str]:
    """Parse ``.env`` content into an ordered ``{KEY: value}`` dictionary.

    Supports ``export`` prefixes, single/double quoted values, escape
    sequences inside double quotes and ``#`` comments (full-line or inline
    for unquoted values).
    """
    result: Dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip().lstrip("\ufeff")
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        if "=" not in line:
            continue
        key, raw_value = line.split("=", 1)
        key = key.strip()
        if not key:
            continue
        result[key] = _parse_value(raw_value.strip())
    return result


def _parse_value(raw: str) -> str:
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in ("'", '"'):
        inner = raw[1:-1]
        if raw[0] == '"':
            inner = inner.replace(r"\n", "\n").replace(r"\t", "\t")
            inner = inner.replace(r"\r", "\r").replace(r"\"", '"').replace(r"\\", "\\")
        return inner
    # Inline comment on unquoted value: `KEY=value  # comment`
    hash_pos = raw.find(" #")
    if hash_pos != -1:
        raw = raw[:hash_pos].rstrip()
    return raw


def _set_nested(target: Dict[str, Any], parts: list, value: Any) -> None:
    cursor = target
    for part in parts[:-1]:
        node = cursor.get(part)
        if not isinstance(node, dict):
            node = {}
            cursor[part] = node
        cursor = node
    cursor[parts[-1]] = value


def _coerce_for_env(schema: Schema) -> Schema:
    """Clone a schema so string env values coerce into declared leaf types."""
    if isinstance(schema, C.ObjectType):
        child = schema.clone()
        child.fields = {k: _coerce_for_env(v) for k, v in schema.fields.items()}
        return child
    if isinstance(schema, C.ArrayType):
        child = schema.clone()
        child.item = _coerce_for_env(schema.item)
        return child.preprocess(json.loads)
    if isinstance(schema, C.TupleType):
        child = schema.clone()
        child.items = [_coerce_for_env(i) for i in schema.items]
        if child.rest is not None:
            child.rest = _coerce_for_env(child.rest)
        return child.preprocess(json.loads)
    if isinstance(schema, C.RecordType):
        child = schema.clone()
        child.value_schema = _coerce_for_env(schema.value_schema)
        return child
    if isinstance(schema, C.UnionType):
        child = schema.clone()
        child.options = [_coerce_for_env(o) for o in schema.options]
        return child
    if isinstance(schema, C.DiscriminatedUnionType):
        child = schema.clone()
        child.options = {k: _coerce_for_env(v) for k, v in schema.options.items()}
        return child
    if isinstance(schema, (P.IntegerType, P.FloatType, P.BooleanType)):
        return schema.coerce()
    return schema


def load_env(
    schema: C.ObjectType,
    *,
    env_file: Optional[str] = ".env",
    environ: Optional[Mapping[str, str]] = None,
    prefix: str = "",
    sep: str = "__",
    coerce: bool = True,
) -> Dict[str, Any]:
    """Load environment values and validate them against an object schema.

    Args:
        schema: An :class:`ObjectType` describing the expected configuration.
        env_file: Optional path to a ``.env`` file (process env overrides it).
        environ: Mapping to use instead of :data:`os.environ` (testing hook).
        prefix: Only keys starting with this prefix are consumed, and the
            prefix is stripped before mapping to schema field names.
        sep: Separator used to express nested objects (default ``__``).
        coerce: Coerce string env values to declared scalar/JSON types.

    Returns:
        The parsed configuration dictionary.

    Raises:
        TypeForgeError: when required keys are missing or values are invalid.
    """
    if not isinstance(schema, C.ObjectType):
        raise TypeError("load_env expects an object() schema")

    values: Dict[str, str] = {}
    if env_file:
        try:
            with open(env_file, "r", encoding="utf-8") as handle:
                values.update(parse_dotenv(handle.read()))
        except FileNotFoundError:
            pass
    source = dict(os.environ) if environ is None else dict(environ)
    values.update(source)

    raw: Dict[str, Any] = {}
    lowered_fields = {name.lower(): name for name in schema.fields}

    def _restore_field(parts):
        restored = []
        candidates = lowered_fields
        for part in parts:
            real = candidates.get(part.lower())
            restored.append(real or part)
            if real and isinstance(schema_leaf_field(schema, restored), C.ObjectType):
                candidates = {
                    n.lower(): n for n in schema_leaf_field(schema, restored).fields
                }
            else:
                candidates = {}
        return restored

    for key, value in values.items():
        if prefix and not key.startswith(prefix):
            continue
        stripped = key[len(prefix):] if prefix else key
        parts = stripped.split(sep)
        parts = _restore_field(parts)
        _set_nested(raw, parts, value)

    target = _coerce_for_env(schema) if coerce else schema
    return target.parse(raw)


def schema_leaf_field(schema: C.ObjectType, parts: list):
    cursor = schema
    for part in parts:
        if isinstance(cursor, C.ObjectType) and part in cursor.fields:
            cursor = cursor.fields[part]
        else:
            return None
    return cursor


def dump_env_template(
    schema: C.ObjectType,
    *,
    prefix: str = "",
    sep: str = "__",
) -> str:
    """Render a starter ``.env`` template (with comments) from an object schema."""
    lines: list = []

    def walk(node: C.ObjectType, parents: list) -> None:
        for name, field in node.fields.items():
            path = parents + [name]
            env_key = prefix + sep.join(path).upper()
            if isinstance(field, C.ObjectType):
                lines.append(f"# {env_key}__* — nested object '{name}'")
                walk(field, path)
                continue
            if field._description:
                lines.append(f"# {field._description}")
            optional = field._optional or field._has_default
            suffix = "" if optional else "  # required"
            default = ""
            if field._has_default and field._default_factory is None:
                default = _scalar_to_env(field._default)
            lines.append(f"{env_key}={default}{suffix}")

    walk(schema, [])
    return "\n".join(lines) + "\n"


def _scalar_to_env(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return json.dumps(value, ensure_ascii=False)
