import unittest

import typeforge as tf
from typeforge.errors import TypeForgeError
from typeforge.types import ParseResult


class TestBuildersAreImmutable(unittest.TestCase):
    def test_chain_does_not_mutate_base(self):
        base = tf.str()
        chained = base.min(2)
        self.assertIsNone(base.min_len)
        self.assertEqual(chained.min_len, 2)
        # schemas are reusable across parses
        self.assertTrue(chained.is_valid("ab"))
        self.assertTrue(chained.is_valid("abc"))


class TestParseResult(unittest.TestCase):
    def test_success(self):
        r = tf.integer().safe_parse(1)
        self.assertIsInstance(r, ParseResult)
        self.assertTrue(r.success)
        self.assertEqual(r.value, 1)
        self.assertIsNone(r.error)
        self.assertEqual(r.raise_if_failed(), 1)

    def test_failure(self):
        r = tf.integer().safe_parse("x")
        self.assertFalse(r.success)
        self.assertIsNotNone(r.error)
        with self.assertRaises(TypeForgeError):
            r.raise_if_failed()

    def test_parse_raises(self):
        with self.assertRaises(TypeForgeError) as ctx:
            tf.integer().parse("x")
        self.assertEqual(len(ctx.exception.issues), 1)
        self.assertIsInstance(ctx.exception.to_list(), list)


class TestPipeline(unittest.TestCase):
    def test_preprocess_runs_first(self):
        s = tf.integer().preprocess(lambda v: v.replace("$", "")).coerce()
        self.assertEqual(s.parse("$42"), 42)

    def test_transform_runs_after(self):
        s = tf.str().transform(str.upper)
        self.assertEqual(s.parse("abc"), "ABC")

    def test_pipeline_order(self):
        s = (
            tf.str()
            .preprocess(lambda v: f"[{v}]")
            .transform(lambda v: v + "!")
        )
        self.assertEqual(s.parse("x"), "[x]!")

    def test_refine(self):
        s = tf.integer().refine(lambda v: v % 2 == 0, "must be even", "even")
        self.assertTrue(s.is_valid(2))
        result = s.safe_parse(3)
        self.assertEqual(result.issues[0].code, "even")
        self.assertEqual(result.issues[0].message, "must be even")

    def test_refine_predicate_exception_becomes_issue(self):
        def boom(_):
            raise RuntimeError("nope")

        result = tf.integer().refine(boom).safe_parse(1)
        self.assertEqual(result.issues[0].code, "custom")

    def test_transform_exception_becomes_issue(self):
        s = tf.str().transform(lambda v: v.encode("ascii"))
        result = s.safe_parse("中文")
        self.assertEqual(result.issues[0].code, "transform")

    def test_describe_label(self):
        s = tf.str().describe("a name").label("Name")
        spec = s.to_spec()
        self.assertEqual(spec["description"], "a name")
        self.assertEqual(spec["label"], "Name")

    def test_callable_default(self):
        s = tf.object({"items": tf.list_(tf.str()).default(list)})
        self.assertEqual(s.parse({}), {"items": []})

    def test_deeply_nested_paths(self):
        s = tf.object({
            "outer": tf.object({
                "inner": tf.list_(tf.integer()),
            }),
        })
        result = s.safe_parse({"outer": {"inner": [1, "x"]}})
        self.assertEqual(result.issues[0].path_str, "$.outer.inner[1]")


if __name__ == "__main__":
    unittest.main()
