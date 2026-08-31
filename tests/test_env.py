import os
import tempfile
import unittest

import typeforge as tf
from typeforge.env import parse_dotenv


class TestParseDotenv(unittest.TestCase):
    def test_basic_lines(self):
        text = (
            "# a comment\n"
            "A=1\n"
            "export B=hello\n"
            "EMPTY=\n"
            "SINGLE='raw value'\n"
            'DOUBLE="line\\nbreak"\n'
            "INLINE=value  # tail comment\n"
            "BADLINE\n"
        )
        env = parse_dotenv(text)
        self.assertEqual(env["A"], "1")
        self.assertEqual(env["B"], "hello")
        self.assertEqual(env["EMPTY"], "")
        self.assertEqual(env["SINGLE"], "raw value")
        self.assertEqual(env["DOUBLE"], "line\nbreak")
        self.assertEqual(env["INLINE"], "value")
        self.assertNotIn("BADLINE", env)
        self.assertNotIn("# a comment", env)


class TestLoadEnv(unittest.TestCase):
    def setUp(self):
        self.schema = tf.object({
            "host": tf.str(),
            "port": tf.integer().min(1),
            "debug": tf.boolean().default(False),
            "ratio": tf.number().default(0.5),
        })

    def test_flat_coercion(self):
        env = {"HOST": "127.0.0.1", "PORT": "8080", "DEBUG": "true", "RATIO": "0.9"}
        cfg = tf.load_env(self.schema, env_file=False, environ=env)
        self.assertEqual(cfg["port"], 8080)
        self.assertIs(cfg["debug"], True)
        self.assertAlmostEqual(cfg["ratio"], 0.9)

    def test_defaults_and_missing(self):
        cfg = tf.load_env(self.schema, env_file=False,
                          environ={"HOST": "h", "PORT": "1"})
        self.assertFalse(cfg["debug"])
        self.assertFalse(self.schema.safe_parse({}).success)

    def test_prefix_and_nested(self):
        schema = tf.object({
            "db": tf.object({
                "user": tf.str(),
                "pool": tf.integer().min(1),
            }),
            "scopes": tf.list_(tf.str()),
        })
        env = {
            "APP_DB__USER": "root",
            "APP_DB__POOL": "8",
            "APP_SCOPES": '["read", "write"]',
        }
        cfg = tf.load_env(schema, env_file=False, environ=env, prefix="APP_")
        self.assertEqual(cfg["db"], {"user": "root", "pool": 8})
        self.assertEqual(cfg["scopes"], ["read", "write"])

    def test_env_file_override(self):
        schema = tf.object({"a": tf.str(), "b": tf.str()})
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, ".env")
            with open(path, "w", encoding="utf-8") as f:
                f.write("A=file\nB=file\n")
            cfg = tf.load_env(schema, env_file=path,
                              environ={"B": "process"})
            self.assertEqual(cfg, {"a": "file", "b": "process"})

    def test_missing_file_is_ok(self):
        cfg = tf.load_env(
            tf.object({"a": tf.str().optional()}),
            env_file="/nonexistent/.env", environ={},
        )
        self.assertEqual(cfg, {})

    def test_rejects_non_object(self):
        with self.assertRaises(TypeError):
            tf.load_env(tf.str(), env_file=False, environ={})


class TestTemplate(unittest.TestCase):
    def test_template_lists_keys(self):
        schema = tf.object({
            "host": tf.str().describe("hostname"),
            "port": tf.integer().default(8080),
            "db": tf.object({"user": tf.str()}),
        })
        text = tf.dump_env_template(schema, prefix="APP_")
        self.assertIn("APP_HOST=", text)
        self.assertIn("hostname", text)
        self.assertIn("APP_PORT=8080", text)
        self.assertIn("APP_DB__USER=", text)


if __name__ == "__main__":
    unittest.main()
