"""02 — Nested objects, arrays, tuples, unions and discriminated unions.

Run:  python examples/02_nested_models.py
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import typeforge as tf  # noqa: E402

Order = tf.object(
    {
        "id": tf.str().uuid(),
        "items": tf.list_(
            tf.object(
                {
                    "sku": tf.str().pattern(r"^SKU-\d+$"),
                    "qty": tf.integer().min(1),
                }
            )
        ).min_len(1),
        "coupon": tf.tuple_([tf.str(), tf.number()]).optional(),
        "contact": tf.union([tf.str().email(), tf.null()]),
    }
)

data = {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "items": [
        {"sku": "SKU-1", "qty": 2},
        {"sku": "SKU-23", "qty": 1},
    ],
    "coupon": ("WELCOME10", 0.1),
    "contact": None,
}
print("order ok:", Order.is_valid(data))

# Discriminated (tagged) union — one schema per event type ------------------
Event = tf.discriminated_union(
    "type",
    {
        "click": tf.object(
            {"type": tf.literal("click"), "x": tf.integer(), "y": tf.integer()}
        ),
        "submit": tf.object(
            {"type": tf.literal("submit"), "form_id": tf.str()}
        ),
    },
)
print("event:", Event.parse({"type": "click", "x": 12, "y": 88}))

# Derived schemas -----------------------------------------------------------
Patch = Order.partial()
print("partial patch accepted:", Patch.parse({}))
