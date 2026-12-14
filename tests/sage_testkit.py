"""Shared test helpers.

Not a test module -- pytest will not collect it.

These tests use plain ``assert`` and the helpers below rather than the pytest
API (``pytest.raises``, ``pytest.mark.parametrize``). They still run under
pytest exactly as CLAUDE.md §9 requires; keeping the pytest API out of them also
means they can be executed by a bare interpreter, which is useful while the
dependency set is still being settled (IMPLEMENTATION_PLAN.md §2).
"""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SAGE_DIR = REPO_ROOT / "sage"
CONFIGS_DIR = REPO_ROOT / "configs"
BASELINE_CONFIG = CONFIGS_DIR / "baseline.toml"


def assert_raises(exc_type, fn, *args, **kwargs):
    """Assert that ``fn(*args, **kwargs)`` raises ``exc_type``. Returns it."""
    try:
        fn(*args, **kwargs)
    except exc_type as exc:
        return exc
    except Exception as exc:  # noqa: BLE001 - the point is to report the wrong type
        raise AssertionError(
            f"expected {exc_type.__name__}, got {type(exc).__name__}: {exc}"
        ) from exc
    raise AssertionError(f"expected {exc_type.__name__}, but nothing was raised")


def rel_error(got, want):
    """Relative error, falling back to absolute error when ``want`` is ~0."""
    scale = abs(want)
    if scale < 1e-300:
        return abs(got - want)
    return abs(got - want) / scale
