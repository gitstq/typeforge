import unittest

import typeforge as tf
from typeforge.errors import TypeForgeError


class TestString(unittest.TestCase):
    def test_basic(self):
        s = tf.str()
        self.assertEqual(s.parse("hello"), "hello")
        self.assertIsInstance(s.safe_parse(1).issues[0], tf.Issue)

    def test_length_constraints(self):
        s = tf.str().min(2).max(4)
        self.assertEqual(s.parse("abc"), "abc")
        for bad in ("a", "abcde"):
            self.assertFalse(s.is_valid(bad))
        self.assertEqual(tf.str().length(3).parse("abc"), "abc")
        self.assertFalse(tf.str().nonempty().is_valid(""))

    def test_pattern(self):
        s = tf.str().pattern(r"^\d{3}$")
        self.assertTrue(s.is_valid("123"))
        self.assertEqual(s.safe_parse("12").issues[0].code, "pattern")

    def test_formats(self):
        self.assertTrue(tf.str().email().is_valid("a.b@example.io"))
        self.assertFalse(tf.str().email().is_valid("nope@"))
        self.assertTrue(tf.str().uuid().is_valid(
            "123e4567-e89b-12d3-a456-426614174000"))
        self.assertTrue(tf.str().url().is_valid("https://example.com/a"))
        self.assertFalse(tf.str().url().is_valid("example"))
        self.assertTrue(tf.str().ipv4().is_valid("127.0.0.1"))
        self.assertFalse(tf.str().ipv4().is_valid("999.1.1.1"))
        self.assertTrue(tf.str().datetime().is_valid("2026-08-31T10:00:00"))
        self.assertTrue(tf.str().iso_date().is_valid("2026-08-31"))

    def test_affixes_and_contains(self):
        s = tf.str().starts_with("foo").ends_with("bar").contains("oba")
        self.assertTrue(s.is_valid("foobabar"))
        self.assertFalse(s.is_valid("xxxbar"))

    def test_normalisation(self):
        self.assertEqual(tf.str().stripped().parse("  x "), "x")
        self.assertEqual(tf.str().lower().parse("AbC"), "abc")
        self.assertEqual(tf.str().upper().parse("AbC"), "ABC")

    def test_coerce(self):
        self.assertEqual(tf.str().coerce().parse(42), "42")
        self.assertEqual(tf.str().coerce().parse(True), "true")


class TestNumbers(unittest.TestCase):
    def test_integer_rejects_bool(self):
        self.assertFalse(tf.integer().is_valid(True))
        self.assertTrue(tf.integer().is_valid(3))

    def test_integer_bounds(self):
        s = tf.integer().min(1).max(10)
        self.assertTrue(s.is_valid(1))
        self.assertTrue(s.is_valid(10))
        self.assertFalse(s.is_valid(0))
        self.assertFalse(s.is_valid(11))

    def test_gt_lt_multiple(self):
        s = tf.integer().greater_than(0).less_than(5).multiple_of(2)
        self.assertTrue(s.is_valid(4))
        self.assertFalse(s.is_valid(0))
        self.assertFalse(s.is_valid(3))

    def test_sugar(self):
        self.assertTrue(tf.integer().positive().is_valid(1))
        self.assertTrue(tf.integer().non_negative().is_valid(0))
        self.assertTrue(tf.integer().negative().is_valid(-1))
        self.assertTrue(tf.integer().non_positive().is_valid(0))
        self.assertTrue(tf.integer().port().is_valid(8080))
        self.assertFalse(tf.integer().port().is_valid(0))

    def test_integer_coerce(self):
        s = tf.integer().coerce()
        self.assertEqual(s.parse("42"), 42)
        self.assertEqual(s.parse(3.0), 3)
        self.assertFalse(s.is_valid("x"))

    def test_float(self):
        s = tf.number().min(0).max(1)
        self.assertTrue(s.is_valid(0.5))
        self.assertTrue(s.is_valid(1))
        self.assertFalse(s.is_valid(True))
        self.assertAlmostEqual(tf.number().coerce().parse("0.25"), 0.25)

    def test_finite(self):
        import math
        self.assertFalse(tf.number().finite().is_valid(float("inf")))
        self.assertTrue(tf.number().finite().is_valid(math.e))


class TestBoolean(unittest.TestCase):
    def test_strict(self):
        self.assertTrue(tf.boolean().is_valid(True))
        self.assertFalse(tf.boolean().is_valid(1))

    def test_coerce(self):
        s = tf.boolean().coerce()
        for v in ("true", "YES", "1", "on", 1):
            self.assertIs(s.parse(v), True)
        for v in ("false", "No", "0", "off", 0):
            self.assertIs(s.parse(v), False)
        self.assertFalse(s.is_valid("maybe"))


class TestLiteralEnum(unittest.TestCase):
    def test_literal(self):
        s = tf.literal("x")
        self.assertEqual(s.parse("x"), "x")
        self.assertFalse(s.is_valid("y"))
        # strict type equality: 1 vs True
        self.assertFalse(tf.literal(1).is_valid(True))

    def test_enum(self):
        s = tf.enumeration(["a", "b", 2])
        self.assertEqual(s.parse("a"), "a")
        self.assertEqual(s.parse(2), 2)
        self.assertFalse(s.is_valid("c"))
        with self.assertRaises(ValueError):
            tf.enumeration([])


class TestAnyNeverNull(unittest.TestCase):
    def test_any(self):
        self.assertEqual(tf.any_().parse(123), 123)
        self.assertIsNone(tf.any_().parse(None))

    def test_never(self):
        self.assertFalse(tf.never().is_valid("x"))

    def test_null(self):
        self.assertIsNone(tf.null().parse(None))
        self.assertFalse(tf.null().is_valid(0))


if __name__ == "__main__":
    unittest.main()
