import unittest

import typeforge as tf


class TestObject(unittest.TestCase):
    def setUp(self):
        self.schema = tf.object({
            "name": tf.str().min(1),
            "age": tf.integer().min(0),
        })

    def test_parse_ok(self):
        self.assertEqual(
            self.schema.parse({"name": "Qi", "age": 3}),
            {"name": "Qi", "age": 3},
        )

    def test_required_and_paths(self):
        result = self.schema.safe_parse({"age": -1})
        codes = {i.path_str: i.code for i in result.issues}
        self.assertIn("$.name", codes)
        self.assertEqual(codes["$.name"], "required")
        self.assertEqual(codes["$.age"], "ge")

    def test_extra_policies(self):
        data = {"name": "a", "age": 1, "x": 9}
        self.assertEqual(
            self.schema.parse(data), {"name": "a", "age": 1}
        )
        reject = tf.object(
            {"name": tf.str()}, extra="reject"
        )
        self.assertFalse(reject.is_valid(data))
        passthrough = tf.object(
            {"name": tf.str()}, extra="passthrough"
        )
        self.assertEqual(passthrough.parse(data), data)
        with self.assertRaises(ValueError):
            tf.object({}, extra="bogus")

    def test_optional_default(self):
        s = tf.object({
            "a": tf.str().optional(),
            "b": tf.integer().default(5),
            "c": tf.list_(tf.str()).default(list),
        })
        out = s.parse({})
        self.assertEqual(out, {"b": 5, "c": []})
        # default factory produces independent instances
        first = s.parse({})["c"]
        first.append("x")
        self.assertEqual(s.parse({})["c"], [])

    def test_nullable(self):
        s = tf.object({"note": tf.str().nullable()})
        self.assertIsNone(s.parse({"note": None})["note"])
        self.assertFalse(s.is_valid({}))

    def test_partial_pick_omit_extend(self):
        base = tf.object({"a": tf.str(), "b": tf.integer(), "c": tf.boolean()})
        self.assertEqual(base.partial().parse({}), {})
        self.assertEqual(set(base.pick("a", "b").fields), {"a", "b"})
        self.assertEqual(set(base.omit("c").fields), {"a", "b"})
        ext = base.extend({"d": tf.number()})
        self.assertEqual(set(ext.fields), {"a", "b", "c", "d"})
        with self.assertRaises(KeyError):
            base.pick("zzz")

    def test_non_object_rejected(self):
        self.assertFalse(self.schema.is_valid([1, 2]))


class TestArray(unittest.TestCase):
    def test_homogeneous(self):
        s = tf.list_(tf.integer())
        self.assertEqual(s.parse([1, 2]), [1, 2])
        result = s.safe_parse([1, "x"])
        self.assertEqual(result.issues[0].path_str, "$[1]")

    def test_bounds(self):
        s = tf.list_(tf.str()).min_len(1).max_len(2)
        self.assertFalse(s.is_valid([]))
        self.assertFalse(s.is_valid(["a", "b", "c"]))
        self.assertTrue(s.is_valid(["a"]))
        self.assertTrue(tf.list_(tf.str()).nonempty().is_valid(["a"]))

    def test_unique(self):
        s = tf.list_(tf.integer()).unique_values()
        self.assertTrue(s.is_valid([1, 2, 3]))
        result = s.safe_parse([1, 1])
        self.assertEqual(result.issues[0].code, "duplicate")

    def test_type_reject(self):
        self.assertEqual(tf.list_(tf.str()).safe_parse("ab").issues[0].code, "type")


class TestTuple(unittest.TestCase):
    def test_fixed(self):
        s = tf.tuple_([tf.str(), tf.integer()])
        self.assertEqual(s.parse(["a", 1]), ("a", 1))
        self.assertFalse(s.is_valid(["a"]))
        self.assertFalse(s.is_valid(["a", 1, 2]))

    def test_rest(self):
        s = tf.tuple_([tf.str()], rest=tf.integer())
        self.assertEqual(s.parse(["a", 1, 2]), ("a", 1, 2))


class TestRecord(unittest.TestCase):
    def test_record(self):
        s = tf.record(tf.str(), tf.integer())
        self.assertEqual(s.parse({"a": 1, "b": 2}), {"a": 1, "b": 2})
        result = s.safe_parse({"a": "x"})
        self.assertEqual(result.issues[0].path_str, "$.a")

    def test_non_mapping(self):
        self.assertFalse(tf.record(tf.str(), tf.str()).is_valid([1]))


if __name__ == "__main__":
    unittest.main()
