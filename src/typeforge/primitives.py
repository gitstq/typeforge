"""Primitive (scalar) schemas: strings, numbers, booleans, literals, enums."""

from __future__ import annotations

import ipaddress
import re
import uuid
from datetime import date, datetime
from typing import Any, List, Optional, Sequence
from urllib.parse import urlparse

from .types import INVALID, MISSING, Issue, Schema

_EMAIL_RE = re.compile(
    r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$"
)
_TRUE = {"true", "1", "yes", "y", "on"}
_FALSE = {"false", "0", "no", "n", "off"}


# --------------------------------------------------------------------------- #
# Any / Never / Null
# --------------------------------------------------------------------------- #

class AnyType(Schema):
    """Accepts any value, including ``None`` (unless wrapped otherwise)."""

    type_name = "any"
    _accepts_none = True

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        return value

    def to_spec(self) -> dict:
        return self._base_spec("any")


class NeverType(Schema):
    """Rejects every value (useful for exhaustiveness checks)."""

    type_name = "never"

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        self._issue(
            path, "never", "value is not allowed", received=value, issues=issues
        )
        return INVALID

    def to_spec(self) -> dict:
        return self._base_spec("never")


class NullType(Schema):
    """Accepts only ``None``."""

    type_name = "null"
    _accepts_none = True

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if value is not None:
            self._issue(
                path, "type", "expected null", received=value, issues=issues
            )
            return INVALID
        return value

    def to_spec(self) -> dict:
        return self._base_spec("null")


# --------------------------------------------------------------------------- #
# String
# --------------------------------------------------------------------------- #

class StringType(Schema):
    """String schema with length, pattern and semantic-format constraints."""

    type_name = "string"
    _FORMATS = ("email", "uuid", "url", "ipv4", "ipv6", "datetime", "date")

    def __init__(self) -> None:
        super().__init__()
        self.min_len: Optional[int] = None
        self.max_len: Optional[int] = None
        self.exact_len: Optional[int] = None
        self._pattern: Optional[re.Pattern] = None
        self.formats: List[str] = []
        self.starts: Optional[str] = None
        self.ends: Optional[str] = None
        self._contains: Optional[str] = None
        self.strip_ws: bool = False
        self.case: Optional[str] = None  # "lower" | "upper"
        self._coerce: bool = False

    # builders ----------------------------------------------------------- #
    def min(self, n: int) -> "StringType":
        c = self.clone(); c.min_len = n; return c

    def max(self, n: int) -> "StringType":
        c = self.clone(); c.max_len = n; return c

    def length(self, n: int) -> "StringType":
        c = self.clone(); c.exact_len = n; return c

    def nonempty(self) -> "StringType":
        return self.min(1)

    def pattern(self, regex: str, flags: int = 0) -> "StringType":
        c = self.clone(); c._pattern = re.compile(regex, flags); return c

    regex = pattern

    def _format(self, name: str) -> "StringType":
        if name not in self._FORMATS:
            raise ValueError(f"unknown string format: {name}")
        c = self.clone(); c.formats = self.formats + [name]; return c

    def email(self) -> "StringType":
        return self._format("email")

    def uuid(self) -> "StringType":
        return self._format("uuid")

    def url(self) -> "StringType":
        return self._format("url")

    def ipv4(self) -> "StringType":
        return self._format("ipv4")

    def ipv6(self) -> "StringType":
        return self._format("ipv6")

    def datetime(self) -> "StringType":
        return self._format("datetime")

    def iso_date(self) -> "StringType":
        return self._format("date")

    def starts_with(self, text: str) -> "StringType":
        c = self.clone(); c.starts = text; return c

    def ends_with(self, text: str) -> "StringType":
        c = self.clone(); c.ends = text; return c

    def contains(self, text: str) -> "StringType":
        c = self.clone(); c._contains = text; return c

    def stripped(self) -> "StringType":
        c = self.clone(); c.strip_ws = True; return c

    def lower(self) -> "StringType":
        c = self.clone(); c.case = "lower"; return c

    def upper(self) -> "StringType":
        c = self.clone(); c.case = "upper"; return c

    def coerce(self) -> "StringType":
        """Best-effort conversion of non-string scalars into ``str``."""
        c = self.clone(); c._coerce = True
        return c.preprocess(StringType._coerce_value)

    @staticmethod
    def _coerce_value(value: Any) -> Any:
        if isinstance(value, str):
            return value
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, (int, float)):
            return str(value)
        return value

    # validation ---------------------------------------------------------- #
    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if not isinstance(value, str):
            self._issue(
                path,
                "type",
                f"expected string, received {type(value).__name__}",
                received=value,
                issues=issues,
            )
            return INVALID

        if self.strip_ws:
            value = value.strip()
        if self.case == "lower":
            value = value.lower()
        elif self.case == "upper":
            value = value.upper()

        length = len(value)
        if self.exact_len is not None and length != self.exact_len:
            self._issue(
                path, "length",
                f"expected length {self.exact_len}, received {length}",
                expected=self.exact_len, received=value, issues=issues,
            )
        if self.min_len is not None and length < self.min_len:
            self._issue(
                path, "min_length",
                f"expected at least {self.min_len} character(s), received {length}",
                expected=self.min_len, received=value, issues=issues,
            )
        if self.max_len is not None and length > self.max_len:
            self._issue(
                path, "max_length",
                f"expected at most {self.max_len} character(s), received {length}",
                expected=self.max_len, received=value, issues=issues,
            )
        if self._pattern is not None and not self._pattern.search(value):
            self._issue(
                path, "pattern",
                f"value does not match pattern {self._pattern.pattern!r}",
                expected=self._pattern.pattern, received=value, issues=issues,
            )
        if self.starts is not None and not value.startswith(self.starts):
            self._issue(
                path, "starts_with",
                f"expected value to start with {self.starts!r}",
                expected=self.starts, received=value, issues=issues,
            )
        if self.ends is not None and not value.endswith(self.ends):
            self._issue(
                path, "ends_with",
                f"expected value to end with {self.ends!r}",
                expected=self.ends, received=value, issues=issues,
            )
        if self._contains is not None and self._contains not in value:
            self._issue(
                path, "contains",
                f"expected value to contain {self._contains!r}",
                expected=self._contains, received=value, issues=issues,
            )
        for fmt in self.formats:
            error = _check_format(fmt, value)
            if error:
                self._issue(
                    path, "format",
                    f"invalid {fmt}: {error}",
                    expected=fmt, received=value, issues=issues,
                )
        return value

    def to_spec(self) -> dict:
        constraints = {}
        if self.min_len is not None:
            constraints["min"] = self.min_len
        if self.max_len is not None:
            constraints["max"] = self.max_len
        if self.exact_len is not None:
            constraints["length"] = self.exact_len
        if self._pattern is not None:
            constraints["pattern"] = self._pattern.pattern
        for fmt in self.formats:
            constraints["format"] = fmt
        if self.starts is not None:
            constraints["starts_with"] = self.starts
        if self.ends is not None:
            constraints["ends_with"] = self.ends
        if self._contains is not None:
            constraints["contains"] = self._contains
        if self.strip_ws:
            constraints["strip"] = True
        if self.case:
            constraints["case"] = self.case
        if self._coerce:
            constraints["coerce"] = True
        return self._base_spec("string", constraints or None)


def _check_format(fmt: str, value: str) -> Optional[str]:
    try:
        if fmt == "email":
            if not _EMAIL_RE.match(value) or ".." in value:
                return "not a valid email address"
        elif fmt == "uuid":
            uuid.UUID(value)
        elif fmt == "url":
            parsed = urlparse(value)
            if not parsed.scheme or not (parsed.netloc or parsed.path):
                return "missing scheme or host"
        elif fmt == "ipv4":
            ipaddress.IPv4Address(value)
        elif fmt == "ipv6":
            ipaddress.IPv6Address(value)
        elif fmt == "datetime":
            datetime.fromisoformat(value)
        elif fmt == "date":
            date.fromisoformat(value)
    except (ValueError, TypeError) as exc:
        return str(exc)
    return None


# --------------------------------------------------------------------------- #
# Numbers
# --------------------------------------------------------------------------- #

class _NumberType(Schema):
    kind = "number"
    type_name = "number"

    def __init__(self) -> None:
        super().__init__()
        self.gt: Optional[float] = None
        self.ge: Optional[float] = None
        self.lt: Optional[float] = None
        self.le: Optional[float] = None
        self.multiple: Optional[float] = None
        self._coerce = False

    def greater_than(self, n: float) -> "_NumberType":
        c = self.clone(); c.gt = n; return c

    def min(self, n: float) -> "_NumberType":
        c = self.clone(); c.ge = n; return c

    def less_than(self, n: float) -> "_NumberType":
        c = self.clone(); c.lt = n; return c

    def max(self, n: float) -> "_NumberType":
        c = self.clone(); c.le = n; return c

    def multiple_of(self, n: float) -> "_NumberType":
        c = self.clone(); c.multiple = n; return c

    def positive(self) -> "_NumberType":
        return self.greater_than(0)

    def non_negative(self) -> "_NumberType":
        return self.min(0)

    def negative(self) -> "_NumberType":
        return self.less_than(0)

    def non_positive(self) -> "_NumberType":
        return self.max(0)

    def finite(self) -> "_NumberType":
        import math

        def _is_finite(v: Any) -> bool:
            return math.isfinite(v)

        return self.refine(_is_finite, "expected a finite number", "finite")

    def _bounds_check(self, value: float, path: tuple, issues: List[Issue]) -> None:
        if self.gt is not None and not value > self.gt:
            self._issue(path, "gt", f"expected > {self.gt}, received {value}",
                        expected=self.gt, received=value, issues=issues)
        if self.ge is not None and not value >= self.ge:
            self._issue(path, "ge", f"expected >= {self.ge}, received {value}",
                        expected=self.ge, received=value, issues=issues)
        if self.lt is not None and not value < self.lt:
            self._issue(path, "lt", f"expected < {self.lt}, received {value}",
                        expected=self.lt, received=value, issues=issues)
        if self.le is not None and not value <= self.le:
            self._issue(path, "le", f"expected <= {self.le}, received {value}",
                        expected=self.le, received=value, issues=issues)
        if self.multiple is not None and value % self.multiple != 0:
            self._issue(path, "multiple_of",
                        f"expected a multiple of {self.multiple}, received {value}",
                        expected=self.multiple, received=value, issues=issues)

    def _constraints_spec(self) -> dict:
        out = {}
        for key, val in (("gt", self.gt), ("ge", self.ge), ("lt", self.lt),
                         ("le", self.le), ("multiple_of", self.multiple)):
            if val is not None:
                out[key] = val
        if self._coerce:
            out["coerce"] = True
        return out


class IntegerType(_NumberType):
    kind = "integer"
    type_name = "integer"

    def coerce(self) -> "IntegerType":
        c = self.clone(); c._coerce = True
        return c.preprocess(IntegerType._coerce_value)

    @staticmethod
    def _coerce_value(value: Any) -> Any:
        if isinstance(value, bool):
            return int(value)
        if isinstance(value, int):
            return value
        if isinstance(value, float) and value.is_integer():
            return int(value)
        if isinstance(value, str):
            text = value.strip()
            return int(text, 10)
        return value

    def port(self) -> "IntegerType":
        return self.min(1).max(65535)

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        # bool is a subclass of int — reject it explicitly for integer schemas.
        if isinstance(value, bool) or not isinstance(value, int):
            self._issue(
                path, "type",
                f"expected integer, received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID
        self._bounds_check(value, path, issues)
        return value

    def to_spec(self) -> dict:
        return self._base_spec("integer", self._constraints_spec() or None)


class FloatType(_NumberType):
    kind = "number"
    type_name = "number"

    def coerce(self) -> "FloatType":
        c = self.clone(); c._coerce = True
        return c.preprocess(FloatType._coerce_value)

    @staticmethod
    def _coerce_value(value: Any) -> Any:
        if isinstance(value, bool):
            return float(value)
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            return float(value.strip())
        return value

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            self._issue(
                path, "type",
                f"expected number, received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID
        value = float(value)
        self._bounds_check(value, path, issues)
        return value

    def to_spec(self) -> dict:
        return self._base_spec("number", self._constraints_spec() or None)


# --------------------------------------------------------------------------- #
# Boolean
# --------------------------------------------------------------------------- #

class BooleanType(Schema):
    type_name = "boolean"

    def __init__(self) -> None:
        super().__init__()
        self._coerce = False

    def coerce(self) -> "BooleanType":
        c = self.clone(); c._coerce = True
        return c.preprocess(BooleanType._coerce_value)

    @staticmethod
    def _coerce_value(value: Any) -> Any:
        if isinstance(value, bool):
            return value
        if isinstance(value, int) and value in (0, 1):
            return bool(value)
        if isinstance(value, str):
            text = value.strip().lower()
            if text in _TRUE:
                return True
            if text in _FALSE:
                return False
        return value

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if not isinstance(value, bool):
            self._issue(
                path, "type",
                f"expected boolean, received {type(value).__name__}",
                received=value, issues=issues,
            )
            return INVALID
        return value

    def to_spec(self) -> dict:
        constraints = {"coerce": True} if self._coerce else None
        return self._base_spec("boolean", constraints)


# --------------------------------------------------------------------------- #
# Literal / Enum
# --------------------------------------------------------------------------- #

class LiteralType(Schema):
    """Exact equality against a fixed scalar value."""

    type_name = "literal"

    def __init__(self, value: Any) -> None:
        super().__init__()
        self.value = value

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if value != self.value or type(value) is not type(self.value):
            self._issue(
                path, "literal",
                f"expected literal {self.value!r}, received {value!r}",
                expected=self.value, received=value, issues=issues,
            )
            return INVALID
        return value

    def to_spec(self) -> dict:
        spec = self._base_spec("literal")
        spec["value"] = self.value
        return spec


class EnumType(Schema):
    """Membership in a closed set of scalar values."""

    type_name = "enum"

    def __init__(self, values: Sequence[Any]) -> None:
        super().__init__()
        if not values:
            raise ValueError("enumeration requires at least one value")
        self.values = list(values)

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        if value not in self.values:
            self._issue(
                path, "enum",
                f"expected one of {self.values!r}, received {value!r}",
                expected=self.values, received=value, issues=issues,
            )
            return INVALID
        return value

    def to_spec(self) -> dict:
        spec = self._base_spec("enum")
        spec["values"] = list(self.values)
        return spec
