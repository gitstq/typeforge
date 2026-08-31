"""04 — Typed application configuration from environment variables.

Run:  python examples/04_env_config.py
"""

from pathlib import Path
import os
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import typeforge as tf  # noqa: E402

Config = tf.object(
    {
        "app_name": tf.str().default("typeforge-demo"),
        "http": tf.object(
            {
                "host": tf.str().default("0.0.0.0"),
                "port": tf.integer().coerce().port(),
                "tls": tf.boolean().coerce().default(False),
            }
        ),
        "cors_origins": tf.list_(tf.str()),  # supplied as JSON in env
    }
)

# 1) Scaffold a starter .env from the schema
template = tf.dump_env_template(Config, prefix="APP_")
print("=== generated .env template ===")
print(template)

# 2) Load a real .env (process env takes precedence)
with tempfile.TemporaryDirectory() as tmp:
    env_path = os.path.join(tmp, ".env")
    with open(env_path, "w", encoding="utf-8") as f:
        f.write(
            "APP_HTTP__PORT=8443\n"
            'APP_CORS_ORIGINS=["https://a.example", "https://b.example"]\n'
        )
    config = tf.load_env(Config, env_file=env_path, prefix="APP_", environ={})
    print("=== parsed config ===")
    print(config)
