"""TypeForge — zero-dependency, code-first runtime data validation.

Public surface::

    import typeforge as tf

    User = tf.object({
        "name": tf.str().min(1).max(40),
        "age":  tf.integer().min(0),
        "role": tf.enumeration(["admin", "member"]).default("member"),
    })
    user = User.parse({"name": "Qi", "age": "28"})  # see coercion docs
"""

from __future__ import annotations

from .composites import (
    ArrayType,
    DiscriminatedUnionType,
    IntersectionType,
    ObjectType,
    RecordType,
    TupleType,
    UnionType,
)
from .env import dump_env_template, load_env, parse_dotenv
from .errors import Issue, TypeForgeError, format_path
from .json_schema import schema_to_json_schema, to_json_schema  # noqa: F401
from .primitives import (
    AnyType,
    BooleanType,
    EnumType,
    FloatType,
    IntegerType,
    LiteralType,
    NeverType,
    NullType,
    StringType,
)
from .spec import from_spec, to_spec
from .types import INVALID, MISSING, ParseResult, Schema

__version__ = "1.0.0"

__all__ = [
    "__version__",
    # base
    "Schema",
    "ParseResult",
    "Issue",
    "TypeForgeError",
    "format_path",
    "MISSING",
    "INVALID",
    # primitive builders
    "str",
    "string",
    "integer",
    "int_",
    "number",
    "float_",
    "boolean",
    "bool_",
    "null",
    "any_",
    "never",
    "literal",
    "enumeration",
    "enum_",
    # composite builders
    "object",
    "list_",
    "array",
    "tuple_",
    "record",
    "union",
    "discriminated_union",
    "intersection",
    # io / interop
    "from_spec",
    "to_spec",
    "to_json_schema",
    "schema_to_json_schema",
    "load_env",
    "dump_env_template",
    "parse_dotenv",
    # classes (advanced use)
    "StringType",
    "IntegerType",
    "FloatType",
    "BooleanType",
    "LiteralType",
    "EnumType",
    "AnyType",
    "NullType",
    "NeverType",
    "ObjectType",
    "ArrayType",
    "TupleType",
    "RecordType",
    "UnionType",
    "DiscriminatedUnionType",
    "IntersectionType",
]


# --------------------------------------------------------------------------- #
# Fluent builder shortcuts
# --------------------------------------------------------------------------- #

def str() -> StringType:  # noqa: A001 - intentional ergonomic API
    return StringType()


string = str


def integer() -> IntegerType:
    return IntegerType()


int_ = integer


def number() -> FloatType:
    return FloatType()


float_ = number


def boolean() -> BooleanType:
    return BooleanType()


bool_ = boolean


def null() -> NullType:
    return NullType()


def any_() -> AnyType:
    return AnyType()


def never() -> NeverType:
    return NeverType()


def literal(value) -> LiteralType:
    return LiteralType(value)


def enumeration(values) -> EnumType:
    return EnumType(values)


enum_ = enumeration


def object(fields, *, extra: str = "ignore") -> ObjectType:
    return ObjectType(fields, extra=extra)


def list_(item) -> ArrayType:
    return ArrayType(item)


array = list_


def tuple_(items, *, rest=None) -> TupleType:
    return TupleType(items, rest=rest)


def record(key_schema, value_schema) -> RecordType:
    return RecordType(key_schema, value_schema)


def union(options) -> UnionType:
    return UnionType(options)


def discriminated_union(discriminator, options) -> DiscriminatedUnionType:
    return DiscriminatedUnionType(discriminator, options)


def intersection(*parts) -> IntersectionType:
    return IntersectionType(*parts)
