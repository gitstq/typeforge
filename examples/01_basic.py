"""01 — Basic validation: fluent schema, parse() vs safe_parse().

Run:  python examples/01_basic.py
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import typeforge as tf  # noqa: E402

UserSchema = tf.object(
    {
        "name": tf.str().min(1).max(40).describe("display name"),
        "age": tf.integer().min(0).max(150),
        "email": tf.str().email(),
        "role": tf.enumeration(["admin", "member"]).default("member"),
    },
    extra="reject",
)

# Happy path ---------------------------------------------------------------
user = UserSchema.parse(
    {"name": "Qiqi", "age": 28, "email": "qiqi@example.com"}
)
print("parsed:", user)

# Error path: collect every issue instead of raising -----------------------
result = UserSchema.safe_parse(
    {"name": "", "age": -1, "email": "not-an-email", "hacker": True}
)
assert not result.success
print("\nissues:")
for issue in result.issues:
    print(f"  {issue.path_str:10} [{issue.code}] {issue.message}")
