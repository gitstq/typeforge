"""Structured validation issues and the public :class:`TypeForgeError`.

The error model is deliberately data-only: every issue carries a JSON-style
path, a machine-readable code and a human message, so callers can render
terminal output, return JSON over an API or localise messages themselves.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, List, Tuple


def format_path(path: Tuple[Any, ...]) -> str:
    """Render a path tuple as a JSONPath-ish expression (``$.a[0].b``)."""
    out = "$"
    for part in path:
        if isinstance(part, int):
            out += f"[{part}]"
        elif isinstance(part, str) and part.isidentifier():
            out += f".{part}"
        else:
            out += f"[{part!r}]"
    return out


@dataclass
class Issue:
    """A single validation failure.

    Attributes:
        path: Location of the failing value relative to the parsed root.
        code: Stable, machine-readable error code (e.g. ``type``, ``min``).
        message: Human-readable explanation in English.
        expected: What the schema expected (type name / constraint value).
        received: The offending raw value.
    """

    path: Tuple[Any, ...]
    code: str
    message: str
    expected: Any = None
    received: Any = None

    @property
    def path_str(self) -> str:
        return format_path(self.path)

    def to_dict(self) -> dict:
        data = {
            "path": list(self.path),
            "path_str": self.path_str,
            "code": self.code,
            "message": self.message,
            "received_type": type(self.received).__name__,
        }
        if self.expected is not None:
            data["expected"] = self.expected
        return data


class TypeForgeError(ValueError):
    """Raised by :meth:`Schema.parse` when one or more issues are found."""

    def __init__(self, issues: List[Issue]):
        self.issues: List[Issue] = list(issues)
        super().__init__(self.format_text())

    def __iter__(self):
        return iter(self.issues)

    def __len__(self) -> int:
        return len(self.issues)

    def to_list(self) -> List[dict]:
        """Return issues as JSON-serialisable dictionaries."""
        return [issue.to_dict() for issue in self.issues]

    def format_text(self, indent: str = "  ") -> str:
        lines = [f"{len(self.issues)} validation issue(s) found:"]
        for issue in self.issues:
            lines.append(
                f"{indent}- {issue.path_str} [{issue.code}]: {issue.message}"
            )
        return "\n".join(lines)

    def __str__(self) -> str:  # pragma: no cover - trivial delegation
        return self.format_text()
