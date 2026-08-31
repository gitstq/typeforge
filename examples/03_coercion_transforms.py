"""03 — Dirty data: coercion, preprocess, transform and custom refinements.

Run:  python examples/03_coercion_transforms.py
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import typeforge as tf  # noqa: E402

# Query-string / form data arrives as strings — coerce() normalises it.
PageParams = tf.object(
    {
        "page": tf.integer().coerce().min(1).default(1),
        "page_size": tf.integer().coerce().min(1).max(100).default(20),
        "active": tf.boolean().coerce().default(False),
        "tag": tf.str().stripped().lower(),
    }
)
print(PageParams.parse(
    {"page": "3", "page_size": "50", "active": "on", "tag": "  Python "}
))

# Pipeline: preprocess -> validate -> refine -> transform
Slug = (
    tf.str()
    .stripped()
    .lower()
    .refine(lambda v: " " not in v, "slug must not contain spaces", "slug")
    .transform(lambda v: v.replace("_", "-"))
)
print("slug:", Slug.parse("  Hello_World  "))

# Derived values with transform
Cents = tf.number().coerce().transform(lambda v: round(v * 100))
print("cents:", Cents.parse("12.345"))
