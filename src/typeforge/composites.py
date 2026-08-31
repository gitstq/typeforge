"""Composite schemas: objects, arrays, tuples, records and unions."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Dict, List, Mapping as TMapping, Optional, Sequence

from .errors import Issue
from .types import INVALID, MISSING, Schema


# --------------------------------------------------------------------------- #
# Object
# --------------------------------------------------------------------------- #

class ObjectType(Schema):
    """Structured object with named fields and an unknown-key policy."""

    type_name = "object"

    def __init__(
        self,
        fields: TMapping[str, Schema],
        *,
        extra: str = "ignore",
    ) -> None:
        super().__init__()
        if extra not in ("ignore", "reject", "passthrough"):
            raise ValueError("extra must be one of: ignore, reject, passthrough")
        self.fields: Dict[str, Schema] = dict(fields)
        self.extra = extra

    def clone(self) -> "ObjectType":
        child = super().clone()
        child.fields = dict(self.fields)
        return child

    # builders ----------------------------------------------------------- #
    def extra_ignore(self) -> "ObjectType":
        c = self.clone(); c.extra = "ignore"; return c

    def extra_reject(self) -> "ObjectType":
        c = self.clone(); c.extra = "reject"; return c

    def extra_passthrough(self) -> "ObjectType":
        c = self.clone(); c.extra = "passthrough"; return c

    def partial(self) -> "ObjectType":
        """Return a clone where every field is optional."""
        c = self.clone()
        c.fields = {name: field.optional() for name, field in self.fields.items()}
        return c

    def pick(self, *names: str) -> "ObjectType":
        unknown = [n for n in names if n not in self.fields]
        if unknown:
            raise KeyError(f"unknown field(s) in pick: {unknown}")
        c = self.clone()
        c.fields = {n: self.fields[n] for n in names}
        return c

    def omit(self, *names: str) -> "ObjectType":
        c = self.clone()
        for name in names:
            c.fields.pop(name, None)
        return c

    def extend(self, fields: TMapping[str, Schema], *, extra: Optional[str] = None) -> "ObjectType":
        c = self.clone()
        c.fields.update(fields)
        if extra is not None:
            c.extra = extra
        return c

    # validation ---------------------------------------------------------- #
    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if not isinstance(value, Mapping):
            self._issue(
                path, "type",
                f"expected object, received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID

        output: Dict[str, Any] = {}
        for name, field_schema in self.fields.items():
            raw = value[name] if name in value else MISSING
            parsed = field_schema._parse(raw, path + (name,), issues)
            if parsed is MISSING:
                continue
            if parsed is INVALID:
                continue
            output[name] = parsed

        known = set(self.fields)
        for key in value:
            if key in known:
                continue
            if self.extra == "reject":
                self._issue(
                    path + (key,), "unknown_key",
                    f"unexpected key {key!r}",
                    received=value[key], issues=issues,
                )
            elif self.extra == "passthrough":
                output[key] = value[key]
        return output

    def to_spec(self) -> dict:
        spec = self._base_spec("object")
        spec["fields"] = {name: f.to_spec() for name, f in self.fields.items()}
        spec["extra"] = self.extra
        return spec


# --------------------------------------------------------------------------- #
# Array
# --------------------------------------------------------------------------- #

class ArrayType(Schema):
    """Homogeneous array with length bounds and optional uniqueness."""

    type_name = "array"

    def __init__(self, item: Schema) -> None:
        super().__init__()
        self.item = item
        self._min_len: Optional[int] = None
        self._max_len: Optional[int] = None
        self.unique: bool = False

    def clone(self) -> "ArrayType":
        child = super().clone()
        child.item = self.item
        return child

    def min_len(self, n: int) -> "ArrayType":
        c = self.clone(); c._min_len = n; return c

    def max_len(self, n: int) -> "ArrayType":
        c = self.clone(); c._max_len = n; return c

    def length(self, n: int) -> "ArrayType":
        return self.min_len(n).max_len(n)

    def nonempty(self) -> "ArrayType":
        return self.min_len(1)

    def unique_values(self) -> "ArrayType":
        c = self.clone(); c.unique = True; return c

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if not isinstance(value, list):
            self._issue(
                path, "type",
                f"expected array, received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID

        length = len(value)
        if self._min_len is not None and length < self._min_len:
            self._issue(
                path, "min_items",
                f"expected at least {self._min_len} item(s), received {length}",
                expected=self._min_len, received=value, issues=issues,
            )
        if self._max_len is not None and length > self._max_len:
            self._issue(
                path, "max_items",
                f"expected at most {self._max_len} item(s), received {length}",
                expected=self._max_len, received=value, issues=issues,
            )

        output = []
        seen = []
        for index, element in enumerate(value):
            parsed = self.item._parse(element, path + (index,), issues)
            if parsed is INVALID:
                continue
            if self.unique:
                if _in_seen(parsed, seen):
                    self._issue(
                        path + (index,), "duplicate",
                        "duplicate value in a unique array",
                        received=element, issues=issues,
                    )
                    continue
                seen.append(parsed)
            output.append(parsed)
        return output

    def to_spec(self) -> dict:
        spec = self._base_spec("array")
        spec["item"] = self.item.to_spec()
        constraints = {}
        if self._min_len is not None:
            constraints["min"] = self._min_len
        if self._max_len is not None:
            constraints["max"] = self._max_len
        if self.unique:
            constraints["unique"] = True
        if constraints:
            spec["constraints"] = constraints
        return spec


def _in_seen(value: Any, seen: list) -> bool:
    try:
        for existing in seen:
            if value == existing and type(value) is type(existing):
                return True
    except Exception:  # noqa: BLE001 - unhashable/odd equality still comparable
        return False
    return False


# --------------------------------------------------------------------------- #
# Tuple
# --------------------------------------------------------------------------- #

class TupleType(Schema):
    """Fixed-position tuple, optionally followed by a variadic rest schema."""

    type_name = "tuple"

    def __init__(self, items: Sequence[Schema], *, rest: Optional[Schema] = None) -> None:
        super().__init__()
        self.items = list(items)
        self.rest = rest

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if not isinstance(value, (list, tuple)):
            self._issue(
                path, "type",
                f"expected tuple/array, received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID

        if self.rest is None and len(value) != len(self.items):
            self._issue(
                path, "length",
                f"expected exactly {len(self.items)} item(s), received {len(value)}",
                expected=len(self.items), received=value, issues=issues,
            )
        elif len(value) < len(self.items):
            self._issue(
                path, "min_items",
                f"expected at least {len(self.items)} item(s), received {len(value)}",
                expected=len(self.items), received=value, issues=issues,
            )

        output = []
        for index, element in enumerate(value):
            if index < len(self.items):
                schema = self.items[index]
            elif self.rest is not None:
                schema = self.rest
            else:
                continue
            parsed = schema._parse(element, path + (index,), issues)
            if parsed is not INVALID:
                output.append(parsed)
        return tuple(output)

    def to_spec(self) -> dict:
        spec = self._base_spec("tuple")
        spec["items"] = [item.to_spec() for item in self.items]
        if self.rest is not None:
            spec["rest"] = self.rest.to_spec()
        return spec


# --------------------------------------------------------------------------- #
# Record (free-form dict with uniform key / value schemas)
# --------------------------------------------------------------------------- #

class RecordType(Schema):
    """Mapping whose keys and values share uniform schemas."""

    type_name = "record"

    def __init__(self, key_schema: Schema, value_schema: Schema) -> None:
        super().__init__()
        self.key_schema = key_schema
        self.value_schema = value_schema

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if not isinstance(value, Mapping):
            self._issue(
                path, "type",
                f"expected record/object, received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID
        output = {}
        for key, element in value.items():
            parsed_key = self.key_schema._parse(key, path + (key,), issues)
            parsed_value = self.value_schema._parse(element, path + (key,), issues)
            if parsed_key is not INVALID and parsed_value is not INVALID:
                output[parsed_key] = parsed_value
        return output

    def to_spec(self) -> dict:
        spec = self._base_spec("record")
        spec["key"] = self.key_schema.to_spec()
        spec["value"] = self.value_schema.to_spec()
        return spec


# --------------------------------------------------------------------------- #
# Union
# --------------------------------------------------------------------------- #

class UnionType(Schema):
    """Accepts the first option whose schema parses without issues."""

    type_name = "union"

    def __init__(self, options: Sequence[Schema]) -> None:
        super().__init__()
        if not options:
            raise ValueError("union requires at least one option")
        self.options = list(options)

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        attempts = []
        for option in self.options:
            local_issues: List[Issue] = []
            parsed = option._parse(value, path, local_issues)
            if not local_issues and parsed is not INVALID:
                return parsed
            attempts.append(
                f"{option.type_name}: "
                + "; ".join(i.message for i in local_issues) or "invalid"
            )
        self._issue(
            path, "union",
            "value did not match any union option ("
            + " | ".join(attempts) + ")",
            expected=[o.type_name for o in self.options],
            received=value, issues=issues,
        )
        return INVALID

    def to_spec(self) -> dict:
        spec = self._base_spec("union")
        spec["options"] = [o.to_spec() for o in self.options]
        return spec


# --------------------------------------------------------------------------- #
# Discriminated union (tagged union)
# --------------------------------------------------------------------------- #

class DiscriminatedUnionType(Schema):
    """Tagged union selected by a literal discriminator field."""

    type_name = "discriminated_union"

    def __init__(self, discriminator: str, options: TMapping[str, Schema]) -> None:
        super().__init__()
        self.discriminator = discriminator
        self.options: Dict[str, Schema] = dict(options)

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if not isinstance(value, Mapping):
            self._issue(
                path, "type",
                f"expected object for discriminated union, "
                f"received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID
        tag = value.get(self.discriminator, MISSING)
        if tag is MISSING:
            self._issue(
                path + (self.discriminator,), "required",
                f"missing discriminator field {self.discriminator!r}",
                expected=list(self.options), received=value, issues=issues,
            )
            return INVALID
        variant = self.options.get(tag)
        if variant is None:
            self._issue(
                path + (self.discriminator,), "value",
                f"unknown discriminator {tag!r}; expected one of "
                f"{list(self.options)!r}",
                expected=list(self.options), received=tag, issues=issues,
            )
            return INVALID
        return variant._parse(value, path, issues)

    def to_spec(self) -> dict:
        spec = self._base_spec("discriminated_union")
        spec["discriminator"] = self.discriminator
        spec["options"] = {tag: s.to_spec() for tag, s in self.options.items()}
        return spec


# --------------------------------------------------------------------------- #
# Intersection (object field merge)
# --------------------------------------------------------------------------- #

class IntersectionType(Schema):
    """Shallow intersection for object schemas: fields are merged left→right."""

    type_name = "intersection"

    def __init__(self, *parts: Schema) -> None:
        super().__init__()
        self.parts = list(parts)

    def _merged_object(self) -> ObjectType:
        fields: Dict[str, Schema] = {}
        extra = "ignore"
        for part in self.parts:
            if not isinstance(part, ObjectType):
                raise TypeError("intersection currently supports object schemas only")
            fields.update(part.fields)
            if part.extra == "passthrough":
                extra = "passthrough"
            elif part.extra == "reject" and extra == "ignore":
                extra = "reject"
        merged = ObjectType(fields, extra=extra)
        merged._optional = self._optional
        merged._nullable = self._nullable
        return merged

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        return self._merged_object()._validate(value, path, issues)

    def to_spec(self) -> dict:
        return self._merged_object().to_spec()
