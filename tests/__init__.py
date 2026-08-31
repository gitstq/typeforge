"""Test package.

The src/ layout means ``import typeforge`` only resolves automatically after
``pip install``. To keep ``python -m unittest discover -s tests`` working
straight from a fresh clone, prepend ``src`` to ``sys.path`` here.
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if _SRC.is_dir() and str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
