import unittest

from typeforge.errors import Issue, TypeForgeError, format_path


class TestErrorModel(unittest.TestCase):
    def test_format_path(self):
        self.assertEqual(format_path(()), "$")
        self.assertEqual(format_path(("a",)), "$.a")
        self.assertEqual(format_path(("a", 0, "b")), "$.a[0].b")
        self.assertEqual(format_path(("x-y",)), "$['x-y']")

    def test_issue_to_dict(self):
        issue = Issue(("a", 0), "type", "bad", expected="integer", received="x")
        d = issue.to_dict()
        self.assertEqual(d["path"], ["a", 0])
        self.assertEqual(d["path_str"], "$.a[0]")
        self.assertEqual(d["code"], "type")
        self.assertEqual(d["received_type"], "str")
        self.assertEqual(d["expected"], "integer")

    def test_error_rendering(self):
        err = TypeForgeError([
            Issue((), "type", "root bad"),
            Issue(("a",), "min", "too small"),
        ])
        text = err.format_text()
        self.assertIn("2 validation issue(s)", text)
        self.assertIn("$.a [min]", text)
        self.assertEqual(len(err), 2)
        self.assertEqual(len(list(err)), 2)
        self.assertEqual(err.to_list()[1]["code"], "min")


if __name__ == "__main__":
    unittest.main()
