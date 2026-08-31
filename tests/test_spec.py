import unittest

import typeforge as tf


class TestSpecRoundTrip(unittest.TestCase):
    def assert_equivalent(self, schema, value):
        spec = schema.to_spec()
        rebuilt = tf.from_spec(spec)
        self.assertEqual(schema.parse(value), rebuilt.parse(value), spec)

    def test_primitives(self):
        self.assert_equivalent(tf.str().min(1).max(20).email(), "a@b.io")
        self.assert_equivalent(tf.integer().min(0).max(9).coerce(), "5")
        self.assert_equivalent(tf.number().coerce(), "1.5")
        self.assert_equivalent(tf.boolean().coerce(), "yes")
        self.assert_equivalent(tf.literal("x"), "x")
        self.assert_equivalent(tf.enumeration([1, 2, 3]), 2)

    def test_nested(self):
        schema = tf.object({
            "name": tf.str(),
            "tags": tf.list_(tf.str()).min_len(1).unique_values(),
            "pair": tf.tuple_([tf.str(), tf.integer()]),
            "meta": tf.record(tf.str(), tf.boolean()),
            "choice": tf.union([tf.str(), tf.integer()]),
        }, extra="reject")
        value = {
            "name": "n",
            "tags": ["a", "b"],
            "pair": ["x", 1],
            "meta": {"ok": True},
            "choice": 4,
        }
        self.assert_equivalent(schema, value)

    def test_discriminated(self):
        schema = tf.discriminated_union("t", {
            "a": tf.object({"t": tf.literal("a"), "v": tf.integer()}),
            "b": tf.object({"t": tf.literal("b")}),
        })
        self.assert_equivalent(schema, {"t": "a", "v": 1})

    def test_wrappers(self):
        schema = tf.object({
            "a": tf.str().optional(),
            "b": tf.integer().default(3),
            "c": tf.list_(tf.str()).default(list),
            "d": tf.str().nullable(),
        })
        out = tf.from_spec(schema.to_spec()).parse({"d": None})
        self.assertEqual(out, {"b": 3, "c": [], "d": None})

    def test_string_constraints(self):
        schema = tf.from_spec({
            "type": "string",
            "constraints": {
                "pattern": "^v\\d+$", "strip": True, "case": "lower",
                "starts_with": "v",
            },
        })
        self.assertEqual(schema.parse("  V2  "), "v2")

    def test_unknown_type(self):
        with self.assertRaises(ValueError):
            tf.from_spec({"type": "wat"})

    def test_bad_spec_shape(self):
        with self.assertRaises(TypeError):
            tf.from_spec("not-a-dict")
        with self.assertRaises(KeyError):
            tf.from_spec({"type": "literal"})
        with self.assertRaises(KeyError):
            tf.from_spec({"type": "enum", "values": []})
        with self.assertRaises(KeyError):
            tf.from_spec({"type": "array"})


if __name__ == "__main__":
    unittest.main()
