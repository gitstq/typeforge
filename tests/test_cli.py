import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from typeforge.cli import EXIT_INVALID, EXIT_OK, EXIT_ERROR, main


class CliTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir_ = self.tmp.name
        self.spec_path = os.path.join(self.dir_, "spec.json")
        self.data_path = os.path.join(self.dir_, "data.json")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, payload):
        path = os.path.join(self.dir_, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f)
        return path

    def run_cli(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(argv)
        return code, out.getvalue(), err.getvalue()


class TestValidate(CliTestBase):
    SPEC = {
        "type": "object",
        "fields": {
            "name": {"type": "string", "constraints": {"min": 1}},
            "age": {"type": "integer", "constraints": {"ge": 0, "coerce": True}},
        },
    }

    def test_ok_text(self):
        sp = self.write("spec.json", self.SPEC)
        dp = self.write("data.json", {"name": "Qi", "age": "3"})
        code, out, _ = self.run_cli(["validate", "-s", sp, "-d", dp])
        self.assertEqual(code, EXIT_OK)
        self.assertIn("OK", out)

    def test_bad_json_output(self):
        sp = self.write("spec.json", self.SPEC)
        dp = self.write("data.json", {"name": "", "age": "x"})
        code, _, err = self.run_cli(
            ["validate", "-s", sp, "-d", dp, "-f", "json"])
        self.assertEqual(code, EXIT_INVALID)
        payload = json.loads(err)
        self.assertFalse(payload["success"])
        self.assertEqual(len(payload["issues"]), 2)

    def test_missing_file(self):
        code, _, err = self.run_cli(
            ["validate", "-s", "/nope/spec.json", "-d", "/nope/data.json"])
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("error", err)

    def test_bad_spec(self):
        sp = self.write("spec.json", {"type": "wat"})
        dp = self.write("data.json", {})
        code, _, _ = self.run_cli(["validate", "-s", sp, "-d", dp])
        self.assertEqual(code, EXIT_ERROR)


class TestJsonSchema(CliTestBase):
    def test_export(self):
        sp = self.write("spec.json", {
            "type": "object",
            "fields": {"a": {"type": "string"}},
        })
        code, out, _ = self.run_cli(["jsonschema", "-s", sp])
        self.assertEqual(code, EXIT_OK)
        payload = json.loads(out)
        self.assertIn("$schema", payload)
        self.assertEqual(payload["type"], "object")


class TestEnvCommand(CliTestBase):
    def test_env_load(self):
        sp = self.write("spec.json", {
            "type": "object",
            "fields": {
                "PORT": {"type": "integer", "constraints": {"coerce": True}},
                "DEBUG": {"type": "boolean", "constraints": {"coerce": True}},
            },
        })
        env_path = os.path.join(self.dir_, ".env")
        with open(env_path, "w", encoding="utf-8") as f:
            f.write("PORT=9000\nDEBUG=true\n")
        code, out, err = self.run_cli(
            ["env", "-s", sp, "-e", env_path])
        self.assertEqual(code, EXIT_OK, err)
        self.assertEqual(json.loads(out)["PORT"], 9000)


if __name__ == "__main__":
    unittest.main()
