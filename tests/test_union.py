import unittest

import typeforge as tf


class TestUnion(unittest.TestCase):
    def test_first_match_wins(self):
        s = tf.union([tf.integer(), tf.str()])
        self.assertEqual(s.parse(3), 3)
        self.assertEqual(s.parse("x"), "x")
        self.assertFalse(s.is_valid([]))

    def test_issue_code(self):
        s = tf.union([tf.integer(), tf.boolean()])
        result = s.safe_parse("nope")
        self.assertEqual(result.issues[0].code, "union")

    def test_empty_union(self):
        with self.assertRaises(ValueError):
            tf.union([])

    def test_discriminated_union_ok(self):
        event = tf.discriminated_union("kind", {
            "click": tf.object({
                "kind": tf.literal("click"),
                "x": tf.integer(),
            }),
            "close": tf.object({
                "kind": tf.literal("close"),
                "reason": tf.str().optional(),
            }),
        })
        self.assertEqual(event.parse({"kind": "click", "x": 9})["x"], 9)
        self.assertEqual(
            event.parse({"kind": "close"})["kind"], "close"
        )

    def test_discriminated_failures(self):
        event = tf.discriminated_union("kind", {
            "a": tf.object({"kind": tf.literal("a")}),
        })
        self.assertEqual(
            event.safe_parse({}).issues[0].code, "required"
        )
        bad = event.safe_parse({"kind": "zzz"})
        self.assertEqual(bad.issues[0].code, "value")
        self.assertEqual(event.safe_parse([]).issues[0].code, "type")

    def test_intersection(self):
        a = tf.object({"x": tf.integer()})
        b = tf.object({"y": tf.str()})
        merged = tf.intersection(a, b)
        self.assertEqual(merged.parse({"x": 1, "y": "z"}),
                         {"x": 1, "y": "z"})
        self.assertFalse(merged.is_valid({"x": 1}))


if __name__ == "__main__":
    unittest.main()
