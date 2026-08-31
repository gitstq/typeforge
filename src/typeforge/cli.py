"""Command line interface: validate data, load env config, emit JSON Schema."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .env import load_env
from .errors import TypeForgeError
from .json_schema import schema_to_json_schema
from .spec import from_spec

EXIT_OK = 0
EXIT_INVALID = 1
EXIT_ERROR = 2


def _read_json(path: str) -> dict:
    if path == "-":
        return json.load(sys.stdin)
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _print_issues_text(error: TypeForgeError) -> None:
    sys.stderr.write(error.format_text() + "\n")


def _print_issues_json(error: TypeForgeError) -> None:
    sys.stderr.write(
        json.dumps({"success": False, "issues": error.to_list()},
                   ensure_ascii=False, indent=2)
        + "\n"
    )


def _cmd_validate(args: argparse.Namespace) -> int:
    try:
        spec = _read_json(args.schema)
        data = _read_json(args.data)
    except (OSError, json.JSONDecodeError) as exc:
        sys.stderr.write(f"error: failed to read input: {exc}\n")
        return EXIT_ERROR
    try:
        schema = from_spec(spec)
        result = schema.safe_parse(data)
    except (TypeError, KeyError, ValueError) as exc:
        sys.stderr.write(f"error: invalid schema spec: {exc}\n")
        return EXIT_ERROR

    if result.success:
        if args.format == "json":
            sys.stdout.write(
                json.dumps({"success": True, "data": result.value},
                           ensure_ascii=False, indent=2, default=str)
                + "\n"
            )
        else:
            sys.stdout.write("OK: data is valid.\n")
            sys.stdout.write(
                json.dumps(result.value, ensure_ascii=False, indent=2, default=str)
                + "\n"
            )
        return EXIT_OK

    error = TypeForgeError(result.issues)
    if args.format == "json":
        _print_issues_json(error)
    else:
        _print_issues_text(error)
    return EXIT_INVALID


def _cmd_env(args: argparse.Namespace) -> int:
    try:
        spec = _read_json(args.schema)
        schema = from_spec(spec)
        config = load_env(
            schema,
            env_file=args.env_file,
            prefix=args.prefix,
        )
    except TypeForgeError as exc:
        if args.format == "json":
            _print_issues_json(exc)
        else:
            _print_issues_text(exc)
        return EXIT_INVALID
    except (OSError, json.JSONDecodeError, TypeError, KeyError) as exc:
        sys.stderr.write(f"error: {exc}\n")
        return EXIT_ERROR

    sys.stdout.write(
        json.dumps(config, ensure_ascii=False, indent=2, default=str) + "\n"
    )
    return EXIT_OK


def _cmd_jsonschema(args: argparse.Namespace) -> int:
    try:
        spec = _read_json(args.schema)
        schema = from_spec(spec)
        exported = schema_to_json_schema(schema)
    except (OSError, json.JSONDecodeError, TypeError, KeyError) as exc:
        sys.stderr.write(f"error: {exc}\n")
        return EXIT_ERROR
    sys.stdout.write(
        json.dumps(exported, ensure_ascii=False, indent=2, default=str) + "\n"
    )
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="typeforge",
        description="Zero-dependency runtime data validation "
                    "(spec -> validate / env / JSON Schema).",
    )
    parser.add_argument("--version", action="version", version=f"typeforge {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="validate a JSON file against a spec")
    p_val.add_argument("--schema", "-s", required=True, help="path to spec JSON ('-' for stdin)")
    p_val.add_argument("--data", "-d", required=True, help="path to data JSON ('-' for stdin)")
    p_val.add_argument("--format", "-f", choices=("text", "json"), default="text")
    p_val.set_defaults(func=_cmd_validate)

    p_env = sub.add_parser("env", help="load and validate environment variables")
    p_env.add_argument("--schema", "-s", required=True, help="path to spec JSON")
    p_env.add_argument("--env-file", "-e", default=".env", help="path to .env (default: .env)")
    p_env.add_argument("--prefix", "-p", default="", help="env key prefix to strip")
    p_env.add_argument("--format", "-f", choices=("text", "json"), default="json")
    p_env.set_defaults(func=_cmd_env)

    p_js = sub.add_parser("jsonschema", help="export a spec to JSON Schema 2020-12")
    p_js.add_argument("--schema", "-s", required=True, help="path to spec JSON")
    p_js.set_defaults(func=_cmd_jsonschema)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
