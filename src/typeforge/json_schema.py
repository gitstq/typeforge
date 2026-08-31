"""Export runtime schemas to standard JSON Schema (draft 2020-12)."""

from __future__ import annotations

from typing import Any, Dict

from . import composites as C
from . import primitives as P
from .types import Schema

_FORMAT_MAP = {
    "email": "email",
    "uuid": "uuid",
    "url": "uri",
    "ipv4": "ipv4",
    "ipv6": "ipv6",
    "datetime": "date-time",
    "date": "date",
}


def to_json_schema(schema: Schema, *, include_dialect: bool = True) -> Dict[str, Any]:
    """Short alias for :func:`schema_to_json_schema`."""
    return schema_to_json_schema(schema, include_dialect=include_dialect)


def schema_to_json_schema(schema: Schema, *, include_dialect: bool = True) -> Dict[str, Any]:
    """Return a JSON-serialisable JSON Schema dictionary."""
    result = _convert(schema)
    if include_dialect:
        result = {"$schema": "https://json-schema.org/draft/2020-12/schema", **result}
    return result


def _annotations(schema: Schema, body: Dict[str, Any]) -> Dict[str, Any]:
    if schema._description:
        body["description"] = schema._description
    if schema._label:
        body["title"] = schema._label
    if schema._has_default and schema._default_factory is None:
        body["default"] = schema._default
    if schema._nullable:
        body = {"anyOf": [body, {"type": "null"}]}
    return body


def _convert(schema: Schema) -> Dict[str, Any]:
    # primitives ----------------------------------------------------------
    if isinstance(schema, P.AnyType):
        return _annotations(schema, {})
    if isinstance(schema, P.NeverType):
        return _annotations(schema, {"not": {}})
    if isinstance(schema, P.NullType):
        return _annotations(schema, {"type": "null"})
    if isinstance(schema, P.StringType):
        body: Dict[str, Any] = {"type": "string"}
        if schema.min_len is not None:
            body["minLength"] = schema.min_len
        if schema.max_len is not None:
            body["maxLength"] = schema.max_len
        if schema.exact_len is not None:
            body["minLength"] = body["maxLength"] = schema.exact_len
        if schema._pattern is not None:
            body["pattern"] = schema._pattern.pattern
        for fmt in schema.formats:
            body["format"] = _FORMAT_MAP.get(fmt, fmt)
        return _annotations(schema, body)
    if isinstance(schema, P.IntegerType):
        return _annotations(schema, _number_body("integer", schema))
    if isinstance(schema, P.FloatType):
        return _annotations(schema, _number_body("number", schema))
    if isinstance(schema, P.BooleanType):
        return _annotations(schema, {"type": "boolean"})
    if isinstance(schema, P.LiteralType):
        return _annotations(schema, {"const": schema.value})
    if isinstance(schema, P.EnumType):
        return _annotations(schema, {"enum": list(schema.values)})

    # composites ----------------------------------------------------------
    if isinstance(schema, C.ObjectType):
        body = {"type": "object"}
        properties = {name: _convert(f) for name, f in schema.fields.items()}
        if properties:
            body["properties"] = properties
        required = [
            name
            for name, f in schema.fields.items()
            if not f._optional and not f._has_default
        ]
        if required:
            body["required"] = required
        body["additionalProperties"] = schema.extra != "reject"
        return _annotations(schema, body)
    if isinstance(schema, C.ArrayType):
        body = {
            "type": "array",
            "items": _convert(schema.item),
        }
        if schema._min_len is not None:
            body["minItems"] = schema._min_len
        if schema._max_len is not None:
            body["maxItems"] = schema._max_len
        if schema.unique:
            body["uniqueItems"] = True
        return _annotations(schema, body)
    if isinstance(schema, C.TupleType):
        body: Dict[str, Any] = {
            "type": "array",
            "prefixItems": [_convert(i) for i in schema.items],
        }
        if schema.rest is None:
            body["minItems"] = body["maxItems"] = len(schema.items)
        else:
            body["items"] = _convert(schema.rest)
        return _annotations(schema, body)
    if isinstance(schema, C.RecordType):
        body: Dict[str, Any] = {
            "type": "object",
            "additionalProperties": _convert(schema.value_schema),
        }
        key_body = _convert(schema.key_schema)
        if key_body:
            body["propertyNames"] = key_body
        return _annotations(schema, body)
    if isinstance(schema, C.UnionType):
        return _annotations(
            schema, {"anyOf": [_convert(o) for o in schema.options]}
        )
    if isinstance(schema, C.DiscriminatedUnionType):
        body = {
            "discriminator": {"propertyName": schema.discriminator},
            "anyOf": [_convert(o) for o in schema.options.values()],
        }
        return _annotations(schema, body)
    if isinstance(schema, C.IntersectionType):
        return _annotations(
            schema, {"allOf": [_convert(p) for p in schema.parts]}
        )
    raise TypeError(f"cannot convert {type(schema).__name__} to JSON Schema")


def _number_body(json_type: str, schema: Any) -> Dict[str, Any]:
    body: Dict[str, Any] = {"type": json_type}
    if schema.gt is not None:
        body["exclusiveMinimum"] = schema.gt
    if schema.ge is not None:
        body["minimum"] = schema.ge
    if schema.lt is not None:
        body["exclusiveMaximum"] = schema.lt
    if schema.le is not None:
        body["maximum"] = schema.le
    if schema.multiple is not None:
        body["multipleOf"] = schema.multiple
    return body
