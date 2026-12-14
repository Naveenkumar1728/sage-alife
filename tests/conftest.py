"""Make the repository root and this directory importable.

``import sage`` needs the repository root. ``import sage_testkit`` needs this
directory; the helper is not imported as ``tests.helpers`` because an
unrelated ``tests`` package in site-packages shadows a namespace package of
the same name.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
for _path in (str(HERE), str(REPO_ROOT)):
    if _path not in sys.path:
        sys.path.insert(0, _path)
