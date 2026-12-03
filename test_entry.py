"""Tests for the Bitcoin prediction entry (TDD-lite, stdlib only).

Kit requirements tested:
  1. /output/entry.txt is UTF-8 text of 1-280 characters, not only whitespace.
  2. The entry states ONE specific USD price for the stated close.
  3. The entry gives reasoning (more than just a number).
  4. Determinism: two runs produce byte-identical output.
  5. main.py imports only the standard library.
"""
import ast
import os
import subprocess
import sys
import tempfile

ENTRY_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_PY = os.path.join(ENTRY_DIR, "main.py")


def run_main(out_dir):
    env = dict(os.environ)
    env["OUTPUT_DIR"] = out_dir
    result = subprocess.run(
        [sys.executable, MAIN_PY],
        capture_output=True, text=True, env=env, timeout=30,
    )
    assert result.returncode == 0, f"main.py exited {result.returncode}: {result.stderr}"
    return os.path.join(out_dir, "entry.txt")


def read_entry(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    return raw, raw.decode("utf-8")


def test_entry_is_valid_utf8_and_length():
    with tempfile.TemporaryDirectory() as tmp:
        path = run_main(tmp)
        raw, text = read_entry(path)
        assert 1 <= len(text) <= 280, f"entry is {len(text)} chars, must be 1-280"
        assert text.strip(), "entry is only whitespace"
        assert raw == text.encode("utf-8"), "entry is not clean UTF-8"


def test_entry_states_one_specific_usd_price():
    with tempfile.TemporaryDirectory() as tmp:
        path = run_main(tmp)
        _, text = read_entry(path)
        assert "$55,500" in text, "entry must state the specific predicted price $55,500"
        assert text.count("$") >= 1
        for vague in ("around $", "about $", "roughly $", "between $", "$55,000-$", "55k-"):
            assert vague not in text, f"entry hedges with {vague!r}"


def test_entry_gives_reasoning():
    with tempfile.TemporaryDirectory() as tmp:
        path = run_main(tmp)
        _, text = read_entry(path)
        assert len(text) > 60, "entry too short to carry reasoning"
        assert "51,289" in text, "entry must ground the call in the real intraday low"
        assert "54,500" in text, "entry must ground the call in the real bounce level"


def test_determinism_two_runs_identical():
    with tempfile.TemporaryDirectory() as tmp:
        a = run_main(os.path.join(tmp, "a"))
        b = run_main(os.path.join(tmp, "b"))
        with open(a, "rb") as fh:
            raw_a = fh.read()
        with open(b, "rb") as fh:
            raw_b = fh.read()
        assert raw_a == raw_b, "two runs produced different bytes"


def test_stdlib_only():
    with open(MAIN_PY, "r", encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    allowed = set(sys.stdlib_module_names)
    extra = imported - allowed
    assert not extra, f"non-stdlib imports: {sorted(extra)}"


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"FAIL {test.__name__}: {exc}")
    print(f"{len(tests) - failed}/{len(tests)} tests passed")
    sys.exit(1 if failed else 0)
