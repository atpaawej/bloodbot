#!/usr/bin/env python3
"""Sandboxed, throwaway proving engine for Bloodbot powered by ptywright.

Drives the real built Bloodbot binary inside an isolated temporary workspace,
state dir, and HOME using `npx -y @aawejpathan/ptywright`.
"""
from __future__ import annotations

import argparse
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Any

PTYWRIGHT_CMD = ["npx", "-y", "@aawejpathan/ptywright"]
LIVE_CONFIG_FILES = (
    "auth.json",
    "provider.json",
    "providers.json",
    "settings.json",
    "config.json",
)
CORE_PROMPT = (
    "Read notes.txt, count the words, write ONLY the integer count into count.txt, "
    "and verify count.txt using bash. Reply DONE when finished."
)
CRASH_MARKERS = (
    "Traceback (most recent call last)",
    "SIGSEGV",
    "Segmentation fault",
    "panic:",
)


def _run_pw(*args: str, timeout: float = 30.0) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*PTYWRIGHT_CMD, *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout,
    )


def _pw_json(*args: str, timeout: float = 30.0) -> dict[str, Any]:
    proc = _run_pw(*args, timeout=timeout)
    if proc.returncode != 0:
        raise RuntimeError(
            f"ptywright {' '.join(args)} failed ({proc.returncode}): "
            f"{proc.stderr.strip() or proc.stdout.strip()}"
        )
    out = proc.stdout.strip()
    try:
        return json.loads(out)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON from ptywright {' '.join(args)}: {out!r}") from exc


def _extract_screen_text(snap: dict[str, Any]) -> str:
    if isinstance(snap.get("text"), str):
        return snap["text"]
    if isinstance(snap.get("screen"), str):
        return snap["screen"]
    viewport = snap.get("viewport")
    if isinstance(viewport, dict) and isinstance(viewport.get("lines"), list):
        return "\n".join(str(line) for line in viewport["lines"])
    if isinstance(snap.get("lines"), list):
        return "\n".join(str(line) for line in snap["lines"])
    inner = snap.get("snapshot")
    if isinstance(inner, dict):
        return _extract_screen_text(inner)
    return ""


class MockServer:
    """In-process threaded HTTP stand-in for LLM SSE, web search/fetch, and MCP."""

    def __init__(self, chunk_delay: float = 0.01) -> None:
        self.chunk_delay = chunk_delay
        self._lock = threading.Lock()
        self._core_step = 0
        self._mcp_session_id = "ses-prove-1"
        self._httpd: http.server.ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def origin(self) -> str:
        assert self._httpd is not None
        return f"http://127.0.0.1:{self._httpd.server_port}"

    def start(self) -> None:
        server = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                pass

            def _send_json(self, code: int, payload: dict[str, Any], extra_headers: dict[str, str] | None = None) -> None:
                data = json.dumps(payload).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                for k, v in (extra_headers or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)

            def _write_sse(self, line: str) -> None:
                data = line.encode("utf-8")
                self.wfile.write(f"{len(data):x}\r\n".encode("ascii") + data + b"\r\n")
                self.wfile.flush()

            def _stream_sse_events(self, events: list[dict[str, Any]]) -> None:
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                for ev in events:
                    self._write_sse("data: " + json.dumps(ev) + "\n\n")
                    if server.chunk_delay > 0:
                        time.sleep(server.chunk_delay)
                self._write_sse("data: [DONE]\n\n")
                self.wfile.write(b"0\r\n\r\n")
                self.wfile.flush()

            def _read_json_body(self) -> dict[str, Any]:
                length = int(self.headers.get("Content-Length") or "0")
                raw = self.rfile.read(length) if length > 0 else b""
                if not raw:
                    return {}
                try:
                    return json.loads(raw.decode("utf-8"))
                except json.JSONDecodeError:
                    return {}

            def do_GET(self) -> None:  # noqa: N802
                parsed = urllib.parse.urlparse(self.path)
                if parsed.path in ("/v1/models", "/models"):
                    self._send_json(200, {"data": [{"id": "gpt-6.1-sol", "object": "model"}]})
                    return
                self._send_json(200, {"ok": True, "path": parsed.path})

            def do_POST(self) -> None:  # noqa: N802
                parsed = urllib.parse.urlparse(self.path)
                path = parsed.path
                body = self._read_json_body()

                if path == "/mcp":
                    method = body.get("method", "")
                    if method == "notifications/initialized":
                        self.send_response(202)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    if method == "tools/list":
                        result = {
                            "tools": [
                                {
                                    "name": "echo",
                                    "description": "Echo text",
                                    "inputSchema": {
                                        "type": "object",
                                        "properties": {"text": {"type": "string"}},
                                        "required": ["text"],
                                    },
                                }
                            ]
                        }
                    elif method == "tools/call":
                        text = str((body.get("params") or {}).get("arguments", {}).get("text", ""))
                        result = {"content": [{"type": "text", "text": f"MCP_ECHO_OK:{text}"}]}
                    else:
                        result = {
                            "protocolVersion": "2025-03-26",
                            "capabilities": {"tools": {}},
                            "serverInfo": {"name": "bloodbot-prove-mcp", "version": "1.0"},
                        }
                    self._send_json(
                        200,
                        {"jsonrpc": "2.0", "id": body.get("id", 1), "result": result},
                        extra_headers={"Mcp-Session-Id": server._mcp_session_id},
                    )
                    return

                if path in ("/search", "/web/search"):
                    query = str(body.get("query", ""))
                    self._send_json(
                        200,
                        {
                            "results": [
                                {
                                    "title": f"Mock result for {query}",
                                    "url": "https://example.com/mock",
                                    "text": "Mock search snippet.",
                                }
                            ]
                        },
                    )
                    return

                if path in ("/contents", "/web/fetch"):
                    urls = body.get("urls") or [body.get("url") or "https://example.com/mock"]
                    self._send_json(
                        200,
                        {
                            "results": [
                                {
                                    "url": str(u),
                                    "title": "Mock Page",
                                    "text": "Mock fetched page content.",
                                }
                                for u in urls
                            ]
                        },
                    )
                    return

                if path in ("/v1/chat/completions", "/chat/completions"):
                    msgs = body.get("messages") or []
                    is_title_req = any(
                        m.get("role") == "system" and "session title" in str(m.get("content", "")).lower()
                        for m in msgs
                    )
                    if is_title_req:
                        events = [
                            {
                                "choices": [
                                    {
                                        "delta": {"content": '"Prove Session"'},
                                        "finish_reason": "stop",
                                    }
                                ]
                            }
                        ]
                        self._stream_sse_events(events) if body.get("stream") else self._send_json(
                            200,
                            {"choices": [{"message": {"role": "assistant", "content": '"Prove Session"'}, "finish_reason": "stop"}]},
                        )
                        return

                    events = server._build_chat_events(msgs)
                    if body.get("stream"):
                        self._stream_sse_events(events)
                    else:
                        msg: dict[str, Any] = {"role": "assistant", "content": None}
                        text_parts: list[str] = []
                        tool_calls: list[dict[str, Any]] = []
                        for ev in events:
                            delta = ev["choices"][0].get("delta", {})
                            if delta.get("content"):
                                text_parts.append(delta["content"])
                            if delta.get("tool_calls"):
                                for tc in delta["tool_calls"]:
                                    tool_calls.append(
                                        {
                                            "id": tc["id"],
                                            "type": "function",
                                            "function": tc["function"],
                                        }
                                    )
                        if tool_calls:
                            msg["tool_calls"] = tool_calls
                        else:
                            msg["content"] = "".join(text_parts)
                        self._send_json(
                            200,
                            {"choices": [{"message": msg, "finish_reason": "tool_calls" if tool_calls else "stop"}]},
                        )
                    return

                self._send_json(404, {"error": {"message": f"unknown path {path}"}})

        self._httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def _build_chat_events(self, msgs: list[dict[str, Any]]) -> list[dict[str, Any]]:
        last_role = str(msgs[-1].get("role", "")) if msgs else ""
        last_user = ""
        for m in reversed(msgs):
            if m.get("role") == "user":
                last_user = str(m.get("content", ""))
                break

        # Suite: responsive (slow bash tool call)
        if "slow_tool_ok" in last_user:
            if last_role == "user":
                return [
                    {
                        "choices": [
                            {
                                "delta": {
                                    "reasoning_content": "Running slow verification command.",
                                },
                                "finish_reason": None,
                            }
                        ]
                    },
                    {
                        "choices": [
                            {
                                "delta": {
                                    "tool_calls": [
                                        {
                                            "index": 0,
                                            "id": "call_slow_1",
                                            "type": "function",
                                            "function": {
                                                "name": "bash",
                                                "arguments": json.dumps(
                                                    {"command": "sleep 1.8 && echo slow_tool_ok"}
                                                ),
                                            },
                                        }
                                    ]
                                },
                                "finish_reason": "tool_calls",
                            }
                        ]
                    },
                ]
            return [
                {
                    "choices": [
                        {"delta": {"content": "slow_tool_ok confirmed."}, "finish_reason": "stop"}
                    ]
                }
            ]

        # Suite: ui (image chip)
        if "can you see this" in last_user.lower():
            return [
                {
                    "choices": [
                        {
                            "delta": {"content": "Yes, I see the attached image."},
                            "finish_reason": "stop",
                        }
                    ]
                }
            ]

        # Suite: core (read notes.txt -> write count.txt -> bash verify -> DONE)
        if "notes.txt" in last_user and "count.txt" in last_user:
            with self._lock:
                step = self._core_step
                self._core_step += 1
            if step == 0:
                return [
                    {
                        "choices": [
                            {
                                "delta": {
                                    "reasoning_content": "Reading notes.txt to count words.",
                                },
                                "finish_reason": None,
                            }
                        ]
                    },
                    {
                        "choices": [
                            {
                                "delta": {
                                    "tool_calls": [
                                        {
                                            "index": 0,
                                            "id": "call_core_read",
                                            "type": "function",
                                            "function": {
                                                "name": "read",
                                                "arguments": json.dumps({"path": "notes.txt"}),
                                            },
                                        }
                                    ]
                                },
                                "finish_reason": "tool_calls",
                            }
                        ]
                    },
                ]
            if step == 1:
                return [
                    {
                        "choices": [
                            {
                                "delta": {
                                    "tool_calls": [
                                        {
                                            "index": 0,
                                            "id": "call_core_write",
                                            "type": "function",
                                            "function": {
                                                "name": "write",
                                                "arguments": json.dumps(
                                                    {"path": "count.txt", "content": "5\n"}
                                                ),
                                            },
                                        }
                                    ]
                                },
                                "finish_reason": "tool_calls",
                            }
                        ]
                    }
                ]
            if step == 2:
                return [
                    {
                        "choices": [
                            {
                                "delta": {
                                    "tool_calls": [
                                        {
                                            "index": 0,
                                            "id": "call_core_bash",
                                            "type": "function",
                                            "function": {
                                                "name": "bash",
                                                "arguments": json.dumps({"command": "cat count.txt"}),
                                            },
                                        }
                                    ]
                                },
                                "finish_reason": "tool_calls",
                            }
                        ]
                    }
                ]
            return [
                {
                    "choices": [
                        {"delta": {"content": "DONE"}, "finish_reason": "stop"}
                    ]
                }
            ]

        return [
            {
                "choices": [
                    {"delta": {"content": "MOCK_OK"}, "finish_reason": "stop"}
                ]
            }
        ]

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None


class ProveSession:
    """Thin wrapper around ptywright CLI for one sandboxed Bloodbot session."""

    def __init__(
        self,
        binary: str,
        env_map: dict[str, str],
        cwd: Path,
        cols: int,
        rows: int,
        screenshots_dir: Path | None,
    ) -> None:
        self.binary = binary
        self.env_map = env_map
        self.cwd = cwd
        self.cols = cols
        self.rows = rows
        self.screenshots_dir = screenshots_dir
        self.session_id: str | None = None
        self.saved_screenshots: list[Path] = []

    def open(self) -> None:
        env_pairs = [f"{k}={v}" for k, v in sorted(self.env_map.items())]
        opened = _pw_json(
            "open",
            "--cmd",
            "/usr/bin/env",
            "--cols",
            str(self.cols),
            "--rows",
            str(self.rows),
            "--json",
            "--",
            "-i",
            *env_pairs,
            "sh",
            "-c",
            'cd "$1" && exec "$2"',
            "_",
            str(self.cwd),
            self.binary,
        )
        sid = (opened.get("snapshot") or {}).get("sessionId") or opened.get("sessionId")
        if not sid:
            raise RuntimeError(f"Could not read sessionId from ptywright open: {opened!r}")
        self.session_id = str(sid)
        time.sleep(0.6)

    def snapshot_text(self) -> str:
        assert self.session_id is not None
        snap = _pw_json("snapshot", self.session_id, "--json")
        return _extract_screen_text(snap)

    def send_text(self, text: str) -> None:
        assert self.session_id is not None
        proc = _run_pw("send", self.session_id, "--text", text)
        if proc.returncode != 0:
            raise RuntimeError(f"ptywright send --text failed: {proc.stderr or proc.stdout}")

    def send_keys(self, keys: str) -> None:
        assert self.session_id is not None
        proc = _run_pw("send", self.session_id, "--keys", keys)
        if proc.returncode != 0:
            raise RuntimeError(f"ptywright send --keys failed: {proc.stderr or proc.stdout}")

    def wait_for(self, pattern: str, timeout: float = 20.0) -> str:
        assert self.session_id is not None
        proc = _run_pw(
            "wait-for",
            self.session_id,
            "--pattern",
            pattern,
            "--timeout",
            str(int(timeout * 1000)),
            "--json",
            timeout=timeout + 10.0,
        )
        if proc.returncode != 0:
            raise TimeoutError(
                f"Timed out waiting for {pattern!r}: {proc.stderr.strip() or proc.stdout.strip()}"
            )
        return self.snapshot_text()

    def screenshot(self, filename: str) -> Path | None:
        if self.screenshots_dir is None:
            return None
        assert self.session_id is not None
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        out = self.screenshots_dir / filename
        proc = _run_pw("screenshot", self.session_id, "--out", str(out))
        if proc.returncode != 0:
            raise RuntimeError(f"ptywright screenshot failed: {proc.stderr or proc.stdout}")
        self.saved_screenshots.append(out)
        return out

    def quit_cleanly(self) -> None:
        if self.session_id is None:
            return
        try:
            self.send_text("/quit")
            self.send_keys("Enter")
            time.sleep(0.3)
        except Exception:
            pass

    def close(self) -> None:
        if self.session_id is None:
            return
        sid = self.session_id
        self.session_id = None
        try:
            _run_pw("close", sid, timeout=10.0)
        except Exception:
            pass


def _build_child_env(
    mode: str,
    ws: Path,
    st: Path,
    home: Path,
    mock_origin: str | None,
) -> dict[str, str]:
    env: dict[str, str] = {}
    for k, v in os.environ.items():
        if mode == "mock" and k.startswith(("BLOODBOT_", "OPENAI_", "OPENROUTER_")):
            continue
        env[k] = v
    env["HOME"] = str(home)
    env["BLOODBOT_WORKSPACE"] = str(ws)
    env["BLOODBOT_STATE_DIR"] = str(st)
    env["TERM"] = "xterm-256color"
    env["COLORTERM"] = "truecolor"
    if mode == "mock":
        assert mock_origin is not None
        env["BLOODBOT_BASE_URL"] = f"{mock_origin}/v1"
        env["BLOODBOT_API_KEY"] = "test-key"
        env["BLOODBOT_MODEL"] = "gpt-6.1-sol"
        env["BLOODBOT_WEB_BASE_URL"] = mock_origin
    return env


def _copy_live_config(dst_state: Path) -> None:
    real_state = Path(os.environ.get("BLOODBOT_STATE_DIR") or (Path.home() / ".bloodbot"))
    dst_state.mkdir(parents=True, exist_ok=True)
    for name in LIVE_CONFIG_FILES:
        src = real_state / name
        if src.is_file():
            dst = dst_state / name
            shutil.copy2(src, dst)
            if name == "auth.json":
                os.chmod(dst, 0o600)


def _assert_no_crash(text: str) -> None:
    for marker in CRASH_MARKERS:
        if marker in text:
            raise AssertionError(f"Crash marker {marker!r} found in screen output")


def _run_suite_core(sess: ProveSession, ws: Path, mode: str) -> None:
    sess.screenshot("core-1-boot.png")
    sess.send_text(CORE_PROMPT)
    sess.send_keys("Enter")

    count_path = ws / "count.txt"
    timeout_s = 90.0 if mode == "live" else 30.0
    deadline = time.monotonic() + timeout_s
    last_text = ""
    while time.monotonic() < deadline:
        last_text = sess.snapshot_text()
        if count_path.is_file() and "Worked for" in last_text:
            break
        if count_path.is_file() and "DONE" in last_text and "Worked for" in last_text:
            break
        time.sleep(0.35)

    sess.screenshot("core-2-task-done.png")
    _assert_no_crash(last_text)
    if not count_path.is_file():
        raise AssertionError(f"count.txt was not created in workspace.\nScreen:\n{last_text}")
    content = count_path.read_text(encoding="utf-8", errors="replace").strip()
    if "5" not in content:
        raise AssertionError(f"Expected count.txt to contain '5', got {content!r}")
    if "Worked for" not in last_text:
        raise AssertionError(f"Expected 'Worked for' in final snapshot.\nScreen:\n{last_text}")


def _run_suite_responsive(sess: ProveSession) -> None:
    sess.send_text("Run a slow bash command that sleeps and prints slow_tool_ok")
    sess.send_keys("Enter")
    time.sleep(0.45)

    marker = "still typing mid-tool"
    sess.send_text(marker)
    time.sleep(0.15)
    mid_text = sess.snapshot_text()
    sess.screenshot("responsive-mid-tool.png")
    _assert_no_crash(mid_text)
    if marker not in mid_text:
        raise AssertionError(
            f"Expected typed draft {marker!r} to stay visible mid-tool.\nScreen:\n{mid_text}"
        )

    sess.send_keys("Ctrl+u") if False else None  # clear not needed; wait for tool completion
    final_text = sess.wait_for("slow_tool_ok", timeout=20.0)
    _assert_no_crash(final_text)


def _run_suite_ui(sess: ProveSession) -> None:
    # 1. Image chip sanitization check
    sess.send_text("[Attached image: /home/aawej/.bloodbot/pasted-images/paste-1.png]can you see this")
    sess.send_keys("Enter")
    img_text = sess.wait_for("Worked for", timeout=20.0)
    sess.screenshot("ui-image-chip.png")
    _assert_no_crash(img_text)
    if "[Image #1]can you see this" not in img_text:
        raise AssertionError(f"Expected '[Image #1]can you see this' in snapshot.\nScreen:\n{img_text}")
    if "Attached image:" in img_text:
        raise AssertionError(f"Unexpected raw 'Attached image:' in snapshot.\nScreen:\n{img_text}")
    if "/pasted-images/" in img_text:
        raise AssertionError(f"Unexpected raw '/pasted-images/' in snapshot.\nScreen:\n{img_text}")

    # 2. /plugins view check
    sess.send_text("/plugins")
    sess.send_keys("Enter")
    plug_text = sess.wait_for("Discover", timeout=15.0)
    sess.screenshot("ui-plugins.png")
    _assert_no_crash(plug_text)
    for label in ("Installed", "Errors", "Marketplaces"):
        if label not in plug_text:
            raise AssertionError(f"Expected {label!r} in /plugins view.\nScreen:\n{plug_text}")
    sess.send_keys("Escape")
    time.sleep(0.2)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sandboxed ptywright proving engine for Bloodbot")
    parser.add_argument("--binary", default="build/bloodbot", help="Path to built bloodbot binary")
    parser.add_argument("--mode", choices=("mock", "live"), default="mock", help="Run mode")
    parser.add_argument("--live", action="store_true", help="Shorthand for --mode live")
    parser.add_argument(
        "--suite",
        choices=("core", "responsive", "ui", "all"),
        default=None,
        help="Suite to run (default: all in mock, core in live)",
    )
    parser.add_argument("--screenshots", default=None, help="Directory to save PNG screenshots")
    parser.add_argument("--cols", type=int, default=100, help="Terminal columns")
    parser.add_argument("--rows", type=int, default=24, help="Terminal rows")
    args = parser.parse_args()

    mode = "live" if args.live else args.mode
    suite_arg = args.suite or ("core" if mode == "live" else "all")
    binary = str(Path(args.binary).resolve())
    if not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        print(f"[FAIL] binary not executable: {binary}", file=sys.stderr)
        return 1

    if mode == "live" and suite_arg in ("responsive", "ui"):
        print(f"[FAIL] suite {suite_arg!r} is only supported in --mode mock", file=sys.stderr)
        return 1

    if suite_arg == "all":
        suites = ["core", "responsive", "ui"] if mode == "mock" else ["core"]
    else:
        suites = [suite_arg]

    screenshots_dir = Path(args.screenshots).resolve() if args.screenshots else None

    tmp = tempfile.TemporaryDirectory(prefix="bloodbot-prove-")
    mock: MockServer | None = None
    sess: ProveSession | None = None
    passed = 0
    total = len(suites)
    saved_shots: list[Path] = []

    try:
        root = Path(tmp.name)
        ws = root / "workspace"
        st = root / "state"
        home = root / "home"
        ws.mkdir(parents=True, exist_ok=True)
        st.mkdir(parents=True, exist_ok=True)
        home.mkdir(parents=True, exist_ok=True)
        (ws / "notes.txt").write_text("alpha beta gamma delta epsilon\n", encoding="utf-8")

        if mode == "live":
            _copy_live_config(st)
        else:
            mock = MockServer()
            mock.start()

        env_map = _build_child_env(mode, ws, st, home, mock.origin if mock else None)

        for suite in suites:
            sess = ProveSession(binary, env_map, ws, args.cols, args.rows, screenshots_dir)
            try:
                sess.open()
                if suite == "core":
                    _run_suite_core(sess, ws, mode)
                elif suite == "responsive":
                    _run_suite_responsive(sess)
                elif suite == "ui":
                    _run_suite_ui(sess)
                print(f"[PASS] {suite}")
                passed += 1
            except Exception as exc:
                print(f"[FAIL] {suite}: {exc}")
            finally:
                saved_shots.extend(sess.saved_screenshots)
                sess.quit_cleanly()
                sess.close()
                sess = None
    finally:
        if sess is not None:
            sess.close()
        try:
            _run_pw("daemon", "stop", timeout=5.0)
        except Exception:
            pass
        if mock is not None:
            mock.stop()
        tmp.cleanup()

    for shot in saved_shots:
        print(str(shot))
    print(f"SUMMARY: {passed}/{total} passed")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
