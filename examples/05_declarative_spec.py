"""05 — Declarative JSON specs: no Python needed to describe a schema.

Specs are plain JSON, so they can live in config files or be driven by the
`typeforge` CLI. This example builds a spec, parses data through it and
exports standard JSON Schema.

Run:  python examples/05_declarative_spec.py
"""

from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import typeforge as tf  # noqa: E402

spec = {
    "type": "object",
    "fields": {
        "username": {"type": "string", "constraints": {"min": 3, "max": 20}},
        "email": {"type": "string", "constraints": {"format": "email"}},
        "age": {
            "type": "integer",
            "constraints": {"ge": 0, "coerce": True},
            "optional": True,
        },
    },
    "extra": "reject",
}

schema = tf.from_spec(spec)
print("parse:", schema.parse({"username": "qiqi", "email": "qi@example.com"}))

# Round-trip: runtime schema -> declarative spec
print("\nspec:", json.dumps(schema.to_spec(), ensure_ascii=False))

# Export to JSON Schema 2020-12 for interop with other tooling
print("\njson schema:")
print(json.dumps(tf.to_json_schema(schema), indent=2, ensure_ascii=False))

print(
    "\nCLI usage:\n"
    "  typeforge validate -s spec.json -d data.json\n"
    "  typeforge jsonschema -s spec.json\n"
)
