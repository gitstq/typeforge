"""Schema base classes and the parse execution engine.

Everything in TypeForge is a :class:`Schema`. Builder methods (``optional``,
``default``, ``refine`` ...) return *cloned* schemas so schemas can be safely
reused and nested without accidental shared mutation.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Callable, List, Optional, Tuple

from .errors import Issue, TypeForgeError

# --------------------------------------------------------------------------- #
# Sentinels / result containers
# --------------------------------------------------------------------------- #

class _Missing:
    """Sentinel meaning 'no value was supplied' (distinct from ``None``)."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __repr__(self) -> str:
        return "<MISSING>"

    def __bool__(self) -> bool:
        return False


MISSING = _Missing()


class _Invalid:
    """Sentinel returned by a node whose value failed validation."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __repr__(self) -> str:
        return "<INVALID>"


INVALID = _Invalid()


@dataclass
class ParseResult:
    """Outcome of :meth:`Schema.safe_parse`."""

    success: bool
    value: Any = None
    issues: List[Issue] = None  # type: ignore[assignment]

    @property
    def error(self) -> Optional[TypeForgeError]:
        return None if self.success else TypeForgeError(self.issues or [])

    def raise_if_failed(self) -> Any:
        if not self.success:
            raise TypeForgeError(self.issues or [])
        return self.value

    def __bool__(self) -> bool:
        return self.success


# A refinement is (predicate, message, code).
Refinement = Tuple[Callable[[Any], bool], str, str]

# Built-in factories that can be serialised by name in the declarative spec.
_FACTORY_BUILTINS = {"list", "dict", "set", "tuple", "str", "int", "float", "bool"}


class Schema:
    """Abstract base schema.

    Subclasses implement :meth:`_validate`, which appends issues to the shared
    accumulator and returns the (possibly coerced) value.
    """

    type_name: str = "unknown"
    # Types whose own _validate accepts None (AnyType / NullType).
    _accepts_none: bool = False

    def __init__(self) -> None:
        self._optional: bool = False
        self._nullable: bool = False
        self._has_default: bool = False
        self._default: Any = MISSING
        self._default_factory: Optional[Callable[[], Any]] = None
        self._description: Optional[str] = None
        self._label: Optional[str] = None
        self._preprocessors: List[Callable[[Any], Any]] = []
        self._transforms: List[Callable[[Any], Any]] = []
        self._refinements: List[Refinement] = []

    # ------------------------------------------------------------------ #
    # Builder methods — every one returns a cloned, derived schema
    # ------------------------------------------------------------------ #

    def clone(self) -> "Schema":
        child = copy.copy(self)
        child._preprocessors = list(self._preprocessors)
        child._transforms = list(self._transforms)
        child._refinements = list(self._refinements)
        return child

    def optional(self) -> "Schema":
        """A missing key is omitted from the parsed object instead of erroring."""
        child = self.clone()
        child._optional = True
        return child

    def nullable(self) -> "Schema":
        """Accept ``None`` as a valid value."""
        child = self.clone()
        child._nullable = True
        return child

    def default(self, value: Any) -> "Schema":
        """Use ``value`` (or the result of calling it) when a value is missing."""
        child = self.clone()
        child._has_default = True
        if callable(value) and not isinstance(value, (str, bytes, list, dict, set, tuple)):
            child._default_factory = value
            child._default = MISSING
        else:
            child._default = value
            child._default_factory = None
        return child

    def describe(self, text: str) -> "Schema":
        """Attach a human description (also emitted in JSON Schema output)."""
        child = self.clone()
        child._description = text
        return child

    def label(self, name: str) -> "Schema":
        """Attach a display label used in generated error messages."""
        child = self.clone()
        child._label = name
        return child

    def preprocess(self, fn: Callable[[Any], Any]) -> "Schema":
        """Run ``fn`` against the raw value *before* type/constraint checks."""
        child = self.clone()
        child._preprocessors.append(fn)
        return child

    def transform(self, fn: Callable[[Any], Any]) -> "Schema":
        """Run ``fn`` against the value *after* a successful validation."""
        child = self.clone()
        child._transforms.append(fn)
        return child

    def refine(
        self,
        fn: Callable[[Any], bool],
        message: str = "failed custom validation",
        code: str = "custom",
    ) -> "Schema":
        """Add a custom predicate executed after built-in checks pass."""
        child = self.clone()
        child._refinements.append((fn, message, code))
        return child

    # ------------------------------------------------------------------ #
    # Subclass hook
    # ------------------------------------------------------------------ #

    def _validate(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        raise NotImplementedError

    def _issue(
        self,
        path: tuple,
        code: str,
        message: str,
        expected: Any = None,
        received: Any = None,
        issues: Optional[List[Issue]] = None,
    ) -> None:
        issue = Issue(
            path=tuple(path),
            code=code,
            message=message,
            expected=expected if expected is not None else self.type_name,
            received=received,
        )
        if issues is None:
            raise TypeForgeError([issue])
        issues.append(issue)

    # ------------------------------------------------------------------ #
    # Engine
    # ------------------------------------------------------------------ #

    def _resolve_missing(self) -> Any:
        if self._has_default:
            if self._default_factory is not None:
                return self._default_factory()
            return copy.deepcopy(self._default)
        return MISSING

    def _parse(self, value: Any, path: tuple, issues: List[Issue]) -> Any:
        # 1) missing value handling ----------------------------------------
        if value is MISSING or isinstance(value, _Missing):
            value = self._resolve_missing()
            if value is MISSING:
                if self._optional:
                    return MISSING
                self._issue(
                    path,
                    "required",
                    f"{self._label or 'value'} is required",
                    received=None,
                    issues=issues,
                )
                return INVALID

        # 2) null handling --------------------------------------------------
        if value is None and not self._accepts_none:
            if self._nullable:
                return None
            self._issue(
                path,
                "type",
                f"expected {self.type_name}, received null",
                received=value,
                issues=issues,
            )
            return INVALID

        # 3) preprocessors --------------------------------------------------
        for fn in self._preprocessors:
            try:
                value = fn(value)
            except Exception as exc:  # noqa: BLE001 - coercion errors become issues
                self._issue(
                    path,
                    "preprocess",
                    f"failed to preprocess value: {exc}",
                    received=value,
                    issues=issues,
                )
                return INVALID

        # 4) type + constraint validation ----------------------------------
        value = self._validate(value, path, issues)
        if value is INVALID:
            return INVALID

        # 5) custom refinements --------------------------------------------
        for predicate, message, code in self._refinements:
            try:
                ok = predicate(value)
            except Exception as exc:  # noqa: BLE001
                self._issue(
                    path,
                    code,
                    f"{message} (predicate raised: {exc})",
                    received=value,
                    issues=issues,
                )
                return INVALID
            if not ok:
                self._issue(path, code, message, received=value, issues=issues)
                return INVALID

        # 6) post-validation transforms ------------------------------------
        for fn in self._transforms:
            try:
                value = fn(value)
            except Exception as exc:  # noqa: BLE001
                self._issue(
                    path,
                    "transform",
                    f"transform failed: {exc}",
                    received=value,
                    issues=issues,
                )
                return INVALID
        return value

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #

    def parse(self, value: Any) -> Any:
        """Validate and transform; raise :class:`TypeForgeError` on failure."""
        issues: List[Issue] = []
        parsed = self._parse(value, (), issues)
        if issues:
            raise TypeForgeError(issues)
        return parsed

    def safe_parse(self, value: Any) -> ParseResult:
        """Validate without raising; always returns a :class:`ParseResult`."""
        issues: List[Issue] = []
        parsed = self._parse(value, (), issues)
        if issues:
            return ParseResult(False, None, issues)
        return ParseResult(True, parsed, [])

    # Convenience aliases
    def is_valid(self, value: Any) -> bool:
        return self.safe_parse(value).success

    # ------------------------------------------------------------------ #
    # Introspection hooks (implemented by concrete schemas / spec module)
    # ------------------------------------------------------------------ #

    def _base_spec(self, type_name: str, constraints: Optional[dict] = None) -> dict:
        """Shared serialiser for the declarative JSON Spec format."""
        spec: dict = {"type": type_name}
        if constraints:
            spec["constraints"] = constraints
        if self._optional:
            spec["optional"] = True
        if self._nullable:
            spec["nullable"] = True
        if self._has_default:
            if self._default_factory is not None:
                # Built-in empty-container factories can round-trip by name;
                # arbitrary callables cannot be serialised.
                factory_name = getattr(self._default_factory, "__name__", "")
                if factory_name in _FACTORY_BUILTINS:
                    spec["default_factory"] = factory_name
            else:
                spec["default"] = self._default
        if self._description:
            spec["description"] = self._description
        if self._label:
            spec["label"] = self._label
        return spec

    def to_spec(self) -> dict:  # pragma: no cover - overridden everywhere
        raise NotImplementedError

    def to_json_schema(self) -> dict:
        from .json_schema import schema_to_json_schema

        return schema_to_json_schema(self)
