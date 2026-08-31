"""Declarative JSON Spec: build (and describe) schemas from plain dictionaries.

A spec is a JSON-serialisable tree, e.g.::

    {
        "type": "object",
        "fields": {
            "email": {"type": "string", "constraints": {"format": "email"}},
            "age": {"type": "integer", "constraints": {"ge": 0, "coerce": true}}
        },
        "extra": "ignore"
    }

This lets schemas live in config files and be consumed by the CLI without
writing Python.
"""

from __future__ import annotations

from typing import Any, Dict

from . import composites as C
from . import primitives as P
from .types import Schema


def from_spec(spec: Dict[str, Any]) -> Schema:
    """Build a :class:`Schema` from a declarative spec dictionary."""
    if not isinstance(spec, dict):
        raise TypeError(f"spec must be a dict, received {type(spec).__name__}")
    type_name = spec.get("type")
    constraints = spec.get("constraints") or {}
    schema = _build_core(type_name, spec, constraints)
    schema = _apply_wrappers(schema, spec)
    return schema


def _apply_wrappers(schema: Schema, spec: Dict[str, Any]) -> Schema:
    if spec.get("label"):
        schema = schema.label(spec["label"])
    if spec.get("description"):
        schema = schema.describe(spec["description"])
    if "default" in spec:
        schema = schema.default(spec["default"])
    elif spec.get("default_factory") in ("list", "dict", "set", "tuple",
                                          "str", "int", "float", "bool"):
        import builtins

        schema = schema.default(getattr(builtins, spec["default_factory"]))
    if spec.get("optional"):
        schema = schema.optional()
    if spec.get("nullable"):
        schema = schema.nullable()
    return schema


def _build_core(type_name: str, spec: Dict[str, Any], c: Dict[str, Any]) -> Schema:
    # ------------------------------------------------------------------ #
    if type_name in ("any", "unknown"):
        return P.AnyType()
    if type_name == "never":
        return P.NeverType()
    if type_name in ("null", "none"):
        return P.NullType()

    # strings ------------------------------------------------------------
    if type_name in ("string", "str"):
        s = P.StringType()
        if "min" in c:
            s = s.min(c["min"])
        if "max" in c:
            s = s.max(c["max"])
        if "length" in c:
            s = s.length(c["length"])
        if "pattern" in c:
            s = s.pattern(c["pattern"])
        if "format" in c:
            fmt = c["format"]
            s = {
                "email": s.email,
                "uuid": s.uuid,
                "url": s.url,
                "ipv4": s.ipv4,
                "ipv6": s.ipv6,
                "datetime": s.datetime,
                "date": s.iso_date,
            }[fmt]()
        if "starts_with" in c:
            s = s.starts_with(c["starts_with"])
        if "ends_with" in c:
            s = s.ends_with(c["ends_with"])
        if "contains" in c:
            s = s.contains(c["contains"])
        if c.get("strip"):
            s = s.stripped()
        if c.get("case") == "lower":
            s = s.lower()
        if c.get("case") == "upper":
            s = s.upper()
        if c.get("coerce"):
            s = s.coerce()
        return s

    # numbers -------------------------------------------------------------
    if type_name in ("integer", "int"):
        return _number(P.IntegerType(), c)
    if type_name in ("number", "float"):
        return _number(P.FloatType(), c)

    # boolean -------------------------------------------------------------
    if type_name in ("boolean", "bool"):
        s = P.BooleanType()
        return s.coerce() if c.get("coerce") else s

    # literal / enum ------------------------------------------------------
    if type_name == "literal":
        if "value" not in spec:
            raise KeyError("literal spec requires a 'value' entry")
        return P.LiteralType(spec["value"])
    if type_name in ("enum", "enumeration"):
        if not spec.get("values"):
            raise KeyError("enum spec requires a non-empty 'values' list")
        return P.EnumType(spec["values"])

    # composites ----------------------------------------------------------
    if type_name == "object":
        fields = {name: from_spec(child) for name, child in spec.get("fields", {}).items()}
        return C.ObjectType(fields, extra=spec.get("extra", "ignore"))
    if type_name in ("array", "list"):
        if "item" not in spec:
            raise KeyError("array spec requires an 'item' entry")
        arr = C.ArrayType(from_spec(spec["item"]))
        if "min" in c:
            arr = arr.min_len(c["min"])
        if "max" in c:
            arr = arr.max_len(c["max"])
        if c.get("unique"):
            arr = arr.unique_values()
        return arr
    if type_name == "tuple":
        items = [from_spec(x) for x in spec.get("items", [])]
        rest = from_spec(spec["rest"]) if spec.get("rest") else None
        return C.TupleType(items, rest=rest)
    if type_name == "record":
        return C.RecordType(from_spec(spec["key"]), from_spec(spec["value"]))
    if type_name == "union":
        return C.UnionType([from_spec(x) for x in spec.get("options", [])])
    if type_name == "discriminated_union":
        options = {tag: from_spec(child) for tag, child in spec.get("options", {}).items()}
        return C.DiscriminatedUnionType(spec["discriminator"], options)

    raise ValueError(f"unknown spec type: {type_name!r}")


def _number(schema, c: Dict[str, Any]):
    if "gt" in c:
        schema = schema.greater_than(c["gt"])
    if "ge" in c:
        schema = schema.min(c["ge"])
    if "lt" in c:
        schema = schema.less_than(c["lt"])
    if "le" in c:
        schema = schema.max(c["le"])
    if "multiple_of" in c:
        schema = schema.multiple_of(c["multiple_of"])
    if c.get("coerce"):
        schema = schema.coerce()
    return schema


def to_spec(schema: Schema) -> Dict[str, Any]:
    """Serialise a runtime schema back into a declarative spec dict."""
    return schema.to_spec()
