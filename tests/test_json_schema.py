import json
import unittest

import typeforge as tf


class TestJsonSchemaExport(unittest.TestCase):
    def test_primitives(self):
        self.assertEqual(
            tf.to_json_schema(tf.integer().min(1).max(9))["type"], "integer"
        )
        body = tf.to_json_schema(tf.integer().greater_than(0), include_dialect=False)
        self.assertEqual(body["exclusiveMinimum"], 0)
        body = tf.to_json_schema(tf.str().email().min(2), include_dialect=False)
        self.assertEqual(body["format"], "email")
        self.assertEqual(body["minLength"], 2)
        self.assertEqual(
            tf.to_json_schema(tf.literal("x"), include_dialect=False),
            {"const": "x"},
        )
        self.assertEqual(
            tf.to_json_schema(tf.enumeration(["a", "b"]), include_dialect=False),
            {"enum": ["a", "b"]},
        )

    def test_object_required(self):
        schema = tf.object({
            "a": tf.str(),
            "b": tf.integer().optional(),
            "c": tf.boolean().default(False),
        }, extra="reject")
        body = tf.to_json_schema(schema, include_dialect=False)
        self.assertEqual(body["required"], ["a"])
        self.assertFalse(body["additionalProperties"])
        self.assertIn("properties", body)

    def test_array_tuple_record(self):
        body = tf.to_json_schema(
            tf.list_(tf.integer()).min_len(1).unique_values(), include_dialect=False
        )
        self.assertEqual(body["items"], {"type": "integer"})
        self.assertEqual(body["minItems"], 1)
        self.assertTrue(body["uniqueItems"])

        tup = tf.to_json_schema(
            tf.tuple_([tf.str(), tf.integer()]), include_dialect=False
        )
        self.assertEqual(len(tup["prefixItems"]), 2)
        self.assertEqual(tup["minItems"], 2)

        rec = tf.to_json_schema(
            tf.record(tf.str(), tf.integer()), include_dialect=False
        )
        self.assertEqual(rec["additionalProperties"], {"type": "integer"})

    def test_union_and_nullable(self):
        body = tf.to_json_schema(
            tf.union([tf.str(), tf.integer()]), include_dialect=False
        )
        self.assertIn("anyOf", body)
        nullable = tf.to_json_schema(tf.str().nullable(), include_dialect=False)
        self.assertIn("anyOf", nullable)

    def test_dialect_and_serializable(self):
        out = tf.to_json_schema(tf.object({"a": tf.str()}))
        self.assertTrue(out["$schema"].startswith("https://json-schema.org/"))
        json.dumps(out)  # must be JSON-serialisable


if __name__ == "__main__":
    unittest.main()
