#!/usr/bin/env python3
"""ADR-001 and structural guards for bloodbot, plus self-tests.

Usage:
  python3 tools/ci/test_guards.py              # run self-tests against synthetic temp repos
  python3 tools/ci/test_guards.py --check [DIR] # run all guards against DIR (default: repo root)
"""

from __future__ import annotations

import pathlib
import re
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]

ALLOWED_TERM_WRITERS = {
    "src/app.blood",
    "src/net/stream_loop.blood",
    "src/tui/term.blood",
}
ALLOWED_SCREEN_CREATORS = {
    "src/app.blood",
    "src/tui/screen.blood",
}
TERM_WRITE_RE = re.compile(r"C\.term_write")
NEW_SCREEN_RE = re.compile(r"\bnew_screen\(")
SEED_SCREEN_RE = re.compile(r"\bseed_screen\(")
PAINT_DIFF_RE = re.compile(r"\bpaint_diff\(")
STREAM_HANDOFF_RE = re.compile(r"stream_handoff|StreamHandoff")
ALT_SCREEN_RE = re.compile(r"\?(?:1049|1047|47)(?![0-9])")
EXECUTE_TOOL_RESULT_RE = re.compile(r"\bexecute_tool_result\(")
CLI_TURN_OWNED_DEF_RE = re.compile(r"\bfn\s+cli_turn_owned\s*\(")


def _iter_blood_files(base: pathlib.Path, rel_dir: str = "src") -> list[tuple[str, str]]:
    target = base / rel_dir
    if not target.is_dir():
        return []
    out: list[tuple[str, str]] = []
    for path in sorted(target.rglob("*.blood")):
        rel = path.relative_to(base).as_posix()
        out.append((rel, path.read_text(encoding="utf-8", errors="replace")))
    return out


def _strip_comments_and_strings(code: str) -> str:
    """Replace // line comments and "..." string literals with spaces, preserving newlines."""
    out: list[str] = []
    i = 0
    n = len(code)
    in_str = False
    in_comment = False
    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ""
        if in_comment:
            if ch == "\n":
                in_comment = False
                out.append("\n")
            else:
                out.append(" ")
            i += 1
        elif in_str:
            if ch == "\\" and i + 1 < n:
                out.append("  ")
                i += 2
            elif ch == '"':
                in_str = False
                out.append(" ")
                i += 1
            elif ch == "\n":
                out.append("\n")
                i += 1
            else:
                out.append(" ")
                i += 1
        else:
            if ch == "/" and nxt == "/":
                in_comment = True
                out.append("  ")
                i += 2
            elif ch == '"':
                in_str = True
                out.append(" ")
                i += 1
            else:
                out.append(ch)
                i += 1
    return "".join(out)


def extract_function_body(code: str, fn_def_re: re.Pattern[str]) -> str | None:
    """Extract the brace-delimited body of a Blood function definition.

    Handles Blood's optional `needs { ... }` and `fails { ... }` clauses before
    the function body's opening `{`.
    """
    cleaned = _strip_comments_and_strings(code)
    match = fn_def_re.search(cleaned)
    if not match:
        return None
    # Walk forward to the matching ')' of the parameter list.
    paren_idx = cleaned.find("(", match.start())
    if paren_idx == -1:
        return None
    depth = 0
    i = paren_idx
    n = len(cleaned)
    while i < n:
        if cleaned[i] == "(":
            depth += 1
        elif cleaned[i] == ")":
            depth -= 1
            if depth == 0:
                i += 1
                break
        i += 1
    else:
        return None

    # After ')', skip `needs { ... }` and `fails { ... }` clauses to reach body '{'.
    while i < n:
        ch = cleaned[i]
        if ch == "{":
            # Look back at the immediately preceding non-whitespace word.
            prev_word_match = re.search(r"([A-Za-z_][A-Za-z0-9_]*)\s*$", cleaned[:i])
            prev_word = prev_word_match.group(1) if prev_word_match else ""
            if prev_word in {"needs", "fails"}:
                bdepth = 0
                while i < n:
                    if cleaned[i] == "{":
                        bdepth += 1
                    elif cleaned[i] == "}":
                        bdepth -= 1
                        if bdepth == 0:
                            i += 1
                            break
                    i += 1
                continue
            body_start = i
            bdepth = 0
            while i < n:
                if cleaned[i] == "{":
                    bdepth += 1
                elif cleaned[i] == "}":
                    bdepth -= 1
                    if bdepth == 0:
                        return code[body_start : i + 1]
                i += 1
            return None
        i += 1
    return None


def check_term_write(root: pathlib.Path) -> list[str]:
    bad = [
        rel
        for rel, text in _iter_blood_files(root, "src")
        if TERM_WRITE_RE.search(text) and rel not in ALLOWED_TERM_WRITERS
    ]
    if bad:
        return [f"FAIL: unauthorized C.term_write call(s) in: {' '.join(bad)}"]
    return []


def _check_screen_creator(root: pathlib.Path, pattern: re.Pattern[str], label: str) -> list[str]:
    bad = [
        rel
        for rel, text in _iter_blood_files(root, "src")
        if pattern.search(text)
        and rel not in ALLOWED_SCREEN_CREATORS
        and not rel.startswith("src/tests/")
    ]
    if bad:
        return [
            f"FAIL: ADR-001 violation — {label} only allowed in src/app.blood, "
            f"src/tui/screen.blood, and src/tests/: {' '.join(bad)}"
        ]
    return []


def check_new_screen(root: pathlib.Path) -> list[str]:
    return _check_screen_creator(root, NEW_SCREEN_RE, "new_screen(")


def check_seed_screen(root: pathlib.Path) -> list[str]:
    return _check_screen_creator(root, SEED_SCREEN_RE, "seed_screen(")


def check_main_paint_diff(root: pathlib.Path) -> list[str]:
    main_path = root / "src/main.blood"
    if not main_path.is_file():
        return []
    text = main_path.read_text(encoding="utf-8", errors="replace")
    if PAINT_DIFF_RE.search(text):
        return ["FAIL: ADR-001 violation — paint_diff( must not appear in src/main.blood"]
    return []


def check_stream_handoff(root: pathlib.Path) -> list[str]:
    hits: list[str] = []
    for rel, text in _iter_blood_files(root, "src"):
        for lineno, line in enumerate(text.splitlines(), start=1):
            if STREAM_HANDOFF_RE.search(line):
                hits.append(f"{rel}:{lineno}:{line}")
    if hits:
        return [
            "FAIL: ADR-001 violation — stream_handoff/StreamHandoff must not appear in src/: "
            + "; ".join(hits)
        ]
    return []


def check_no_blocking_tool_in_cli_turn_owned(root: pathlib.Path) -> list[str]:
    app_path = root / "src/app.blood"
    if not app_path.is_file():
        return []
    text = app_path.read_text(encoding="utf-8", errors="replace")
    body = extract_function_body(text, CLI_TURN_OWNED_DEF_RE)
    if body is None:
        return []
    cleaned_body = _strip_comments_and_strings(body)
    if EXECUTE_TOOL_RESULT_RE.search(cleaned_body):
        return [
            "FAIL: non-blocking tool violation — direct execute_tool_result( must not appear "
            "inside cli_turn_owned() in src/app.blood"
        ]
    return []


def check_no_alt_screen_escapes(root: pathlib.Path) -> list[str]:
    hits: list[str] = []
    for rel, text in _iter_blood_files(root, "src/tui"):
        for lineno, line in enumerate(text.splitlines(), start=1):
            if ALT_SCREEN_RE.search(line):
                hits.append(f"{rel}:{lineno}:{line.strip()}")
    if hits:
        return [
            "FAIL: ADR-001 violation — alternate-screen escape (?1049/?1047/?47) must not "
            "appear in src/tui/: " + "; ".join(hits)
        ]
    return []


ALL_GUARDS = [
    check_term_write,
    check_new_screen,
    check_seed_screen,
    check_main_paint_diff,
    check_stream_handoff,
    check_no_blocking_tool_in_cli_turn_owned,
    check_no_alt_screen_escapes,
]


def run_all_guards(root: pathlib.Path) -> list[str]:
    errors: list[str] = []
    for guard in ALL_GUARDS:
        errors.extend(guard(root))
    return errors


def _write(root: pathlib.Path, rel: str, content: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _make_clean_repo(root: pathlib.Path) -> None:
    _write(root, "src/app.blood", """
priv fn cli_turn_owned(text: str) -> bool
    needs { Store, Tools }
    fails { BotError } {
    let out = run_tool_live(text)
    // execute_tool_result("commented out")
    let _msg = "execute_tool_result(in string literal)"
    let _s = new_screen(80, 24)
    let _t = seed_screen(80, 24)
    C.term_write("ok")
    out
}
""")
    _write(root, "src/net/stream_loop.blood", 'pub fn f() { C.term_write("ok") }\n')
    _write(root, "src/tui/term.blood", 'pub fn write(s: str) { C.term_write(s) }\n')
    _write(root, "src/tui/screen.blood", "pub fn mk() { new_screen(1, 1); seed_screen(1, 1) }\n")
    _write(root, "src/tests/screen_test.blood", "pub fn t() { new_screen(1, 1); seed_screen(1, 1) }\n")
    _write(root, "src/main.blood", "pub fn main() { run_cli() }\n")
    _write(root, "src/tui/render.blood", 'pub fn clear() { "\\x1b[2J" }\n')


class GuardSelfTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        _make_clean_repo(self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_clean_repo_passes_all_guards(self) -> None:
        self.assertEqual(run_all_guards(self.root), [])

    def test_term_write_guard_rejects_unauthorized_file(self) -> None:
        _write(self.root, "src/rogue.blood", 'pub fn f() { C.term_write("bad") }\n')
        errors = check_term_write(self.root)
        self.assertTrue(errors)
        self.assertIn("src/rogue.blood", errors[0])

    def test_new_screen_guard_rejects_unauthorized_file(self) -> None:
        _write(self.root, "src/main.blood", "pub fn main() { new_screen(80, 24) }\n")
        errors = check_new_screen(self.root)
        self.assertTrue(errors)
        self.assertIn("src/main.blood", errors[0])

    def test_seed_screen_guard_rejects_unauthorized_file(self) -> None:
        _write(self.root, "src/main.blood", "pub fn main() { seed_screen(80, 24) }\n")
        errors = check_seed_screen(self.root)
        self.assertTrue(errors)
        self.assertIn("src/main.blood", errors[0])

    def test_main_paint_diff_guard_rejects_paint_diff(self) -> None:
        _write(self.root, "src/main.blood", "pub fn main() { paint_diff(a, b) }\n")
        errors = check_main_paint_diff(self.root)
        self.assertTrue(errors)
        self.assertIn("paint_diff(", errors[0])

    def test_stream_handoff_guard_rejects_lowercase_and_type(self) -> None:
        _write(self.root, "src/net/bad.blood", 'let p = "stream_handoff.json"\n')
        errors = check_stream_handoff(self.root)
        self.assertTrue(errors)
        self.assertIn("src/net/bad.blood", errors[0])

        _write(self.root, "src/net/bad.blood", "struct StreamHandoff { x: u64 }\n")
        errors = check_stream_handoff(self.root)
        self.assertTrue(errors)
        self.assertIn("StreamHandoff", errors[0])

    def test_cli_turn_owned_guard_rejects_direct_execute_tool_result(self) -> None:
        _write(self.root, "src/app.blood", """
priv fn cli_turn_owned(text: str) -> bool
    needs { Tools }
    fails { BotError } {
    let tool_res = execute_tool_result("read_file", "{}", cfg)
    tool_res.ok
}
""")
        errors = check_no_blocking_tool_in_cli_turn_owned(self.root)
        self.assertTrue(errors)
        self.assertIn("execute_tool_result(", errors[0])

    def test_cli_turn_owned_guard_ignores_other_functions(self) -> None:
        _write(self.root, "src/app.blood", """
priv fn cli_turn_owned(text: str) -> bool
    needs { Tools }
    fails { BotError } {
    run_tool_live(text)
}

priv fn cli_turn_batch(text: str) -> bool {
    let r = execute_tool_result("read_file", "{}", cfg)
    r.ok
}
""")
        self.assertEqual(check_no_blocking_tool_in_cli_turn_owned(self.root), [])

    def test_alt_screen_guard_rejects_1049_1047_and_47(self) -> None:
        for seq in ("?1049h", "?1049l", "?1047h", "?47l"):
            with self.subTest(seq=seq):
                _write(self.root, "src/tui/render.blood", f'pub fn f() {{ "\\x1b[{seq}" }}\n')
                errors = check_no_alt_screen_escapes(self.root)
                self.assertTrue(errors, f"expected guard to reject {seq}")
                self.assertIn("src/tui/render.blood", errors[0])

    def test_alt_screen_guard_allows_non_alt_sequences(self) -> None:
        _write(self.root, "src/tui/render.blood", 'pub fn f() { "\\x1b[?2004h\\x1b[?25l" }\n')
        self.assertEqual(check_no_alt_screen_escapes(self.root), [])


def main(argv: list[str]) -> int:
    if len(argv) >= 1 and argv[0] == "--check":
        root = pathlib.Path(argv[1]).resolve() if len(argv) >= 2 else REPO_ROOT
        errors = run_all_guards(root)
        if errors:
            for err in errors:
                print(err, file=sys.stderr)
            return 1
        print(f"OK: all {len(ALL_GUARDS)} ADR-001/structural guards passed on {root}")
        return 0
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(GuardSelfTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
