#!/usr/bin/env python3
"""Self-tests for tools/ci/tui_devtools.py (no build/bloodbot binary required)."""
from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from tui_devtools import TuiSession  # noqa: E402


def _write_mock_tui(tmpdir: Path) -> Path:
    script = tmpdir / "mock_tui.py"
    script.write_text(
        textwrap.dedent(
            """\
            #!/usr/bin/env python3
            import os, sys, termios, tty, select

            fd = sys.stdin.fileno()
            old = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                sys.stdout.write("\\x1b[2J\\x1b[HBloodbot Mock TUI\\r\\n❯ ")
                sys.stdout.flush()
                buf = ""
                while True:
                    r, _, _ = select.select([fd], [], [], 0.05)
                    if not r:
                        continue
                    ch = os.read(fd, 128)
                    if not ch:
                        break
                    if ch in (b"\\x03", b"\\x04"):
                        sys.stdout.write("\\r\\nBYE\\r\\n")
                        sys.stdout.flush()
                        break
                    if ch == b"\\x1b":
                        sys.stdout.write("\\r\\n[ESC]\\r\\n❯ ")
                        sys.stdout.flush()
                        continue
                    if ch in (b"\\r", b"\\n"):
                        sys.stdout.write(f"\\r\\nECHO:{buf}\\r\\n❯ ")
                        sys.stdout.flush()
                        buf = ""
                        continue
                    if ch == b"\\x7f":
                        if buf:
                            buf = buf[:-1]
                            sys.stdout.write("\\b \\b")
                            sys.stdout.flush()
                        continue
                    text = ch.decode("utf-8", errors="replace")
                    buf += text
                    sys.stdout.write(text)
                    sys.stdout.flush()
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old)
            """
        ),
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return script


def test_session_lifecycle_and_svg() -> None:
    with tempfile.TemporaryDirectory(prefix="devtools-test-") as td:
        tmp = Path(td)
        mock = _write_mock_tui(tmp)
        session = TuiSession()
        info = session.launch(str(mock), cols=80, rows=20, tool_delays={"web_search": 0.15})
        try:
            assert info["pid"] > 0
            assert info["cols"] == 80 and info["rows"] == 20

            res = session.wait_for(text="❯", timeout_s=3.0)
            assert res["matched"], f"prompt did not appear: {res}"

            session.type_text("hello world")
            session.press_key("Enter")
            echo_res = session.wait_for(text="ECHO:hello world", timeout_s=3.0)
            assert echo_res["matched"], f"echo missing: {echo_res}"

            session.press_key("Esc")
            esc_res = session.wait_for(text="[ESC]", timeout_s=3.0)
            assert esc_res["matched"], f"esc missing: {esc_res}"

            snap = session.snapshot()
            assert snap["cols"] == 80 and snap["rows"] == 20
            assert len(snap["lines"]) == 20
            assert snap["alt_screen_detected"] is False
            assert snap["raw_bytes_total"] > 0
            assert "ECHO:hello world" in snap["text"]
            assert isinstance(snap["cursor"], list) and len(snap["cursor"]) == 2

            # Screenshot as SVG — valid XML containing visible text.
            svg_path = tmp / "shot.svg"
            shot = session.screenshot(str(svg_path))
            assert shot["format"] == "svg" and svg_path.exists()
            svg_content = svg_path.read_text(encoding="utf-8")
            root = ET.fromstring(svg_content)
            assert root.tag.endswith("svg")
            assert "ECHO:hello world" in svg_content

            # Screenshot as PNG — either real PNG or explicit SVG fallback.
            png_path = tmp / "shot.png"
            png_shot = session.screenshot(str(png_path))
            assert png_shot["format"] in ("png", "svg")
            assert Path(png_shot["path"]).exists()
            if png_shot["format"] == "svg":
                assert "fallback_reason" in png_shot

            # Wire log captures HTTP request body & enforces configured delay.
            t0 = time.monotonic()
            req = urllib.request.Request(
                f"{session.server_origin}/search",
                data=json.dumps({"query": "bloodbot devtools"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            elapsed = time.monotonic() - t0
            assert elapsed >= 0.12, f"expected delay >= 0.12s, got {elapsed:.3f}s"
            assert payload["results"][0]["text"] == "DEVTOOLS_SEARCH_OK"

            log = session.wire_log()
            assert len(log) == 1
            assert log[0]["method"] == "POST"
            assert log[0]["path"] == "/search"
            assert log[0]["body"]["query"] == "bloodbot devtools"

            # MCP endpoint works with delay & JSON-RPC format.
            mcp_req = urllib.request.Request(
                f"{session.server_origin}/mcp",
                data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(mcp_req, timeout=3.0) as resp:
                mcp_payload = json.loads(resp.read().decode("utf-8"))
            assert mcp_payload["result"]["tools"][0]["name"] == "slow"
        finally:
            closed = session.close()
            assert closed["closed"] is True
            assert closed["child_reaped"] is True


def test_mcp_stdio_roundtrip() -> None:
    devtools_py = THIS_DIR / "tui_devtools.py"
    proc = subprocess.Popen(
        [sys.executable, str(devtools_py), "--mcp"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert proc.stdin is not None and proc.stdout is not None
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        ]
        for msg in messages:
            proc.stdin.write(json.dumps(msg) + "\n")
        proc.stdin.flush()
        proc.stdin.close()

        lines = [line.strip() for line in proc.stdout.readlines() if line.strip()]
        assert len(lines) == 2, f"Expected 2 responses (no reply for notification), got: {lines}"
        init_resp = json.loads(lines[0])
        assert init_resp["id"] == 1
        assert init_resp["result"]["serverInfo"]["name"] == "bloodbot-tui-devtools"

        list_resp = json.loads(lines[1])
        assert list_resp["id"] == 2
        tool_names = {t["name"] for t in list_resp["result"]["tools"]}
        expected = {
            "tui_launch",
            "tui_type",
            "tui_key",
            "tui_wait",
            "tui_snapshot",
            "tui_screenshot",
            "tui_wire_log",
            "tui_assert_responsive",
            "tui_close",
        }
        assert expected == tool_names, f"Tool mismatch: {tool_names ^ expected}"
        proc.wait(timeout=5)
        assert proc.returncode == 0
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=3)


def main() -> int:
    tests = [
        ("session_lifecycle_and_svg", test_session_lifecycle_and_svg),
        ("mcp_stdio_roundtrip", test_mcp_stdio_roundtrip),
    ]
    for name, fn in tests:
        fn()
        print(f"[PASS] {name}")
    print(f"All {len(tests)} tui_devtools self-tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
