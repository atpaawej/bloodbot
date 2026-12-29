#!/usr/bin/env python3
"""Playwright / Chrome DevTools-style real-PTY session driver + stdio MCP server for Bloodbot.

Zero required external dependencies: pure Python 3 stdlib + tools/ci/terminal_screen.py.
Optional Pillow / rsvg-convert / inkscape for PNG screenshots with clean SVG fallback.
"""
from __future__ import annotations

import argparse
import errno
import fcntl
import html
import http.server
import json
import os
import pty
import re
import select
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import threading
import time
import urllib.parse
from pathlib import Path
from typing import Any

# Allow importing terminal_screen whether run as script or imported as module.
_THIS_DIR = str(Path(__file__).resolve().parent)
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from terminal_screen import Screen  # noqa: E402

KEY_MAP: dict[str, bytes] = {
    "Enter": b"\r",
    "Return": b"\r",
    "Esc": b"\x1b",
    "Escape": b"\x1b",
    "Tab": b"\t",
    "Up": b"\x1b[A",
    "Down": b"\x1b[B",
    "Right": b"\x1b[C",
    "Left": b"\x1b[D",
    "Backspace": b"\x7f",
    "Ctrl+C": b"\x03",
    "Ctrl+D": b"\x04",
    "Ctrl+E": b"\x05",
    "Ctrl+O": b"\x0f",
    "Ctrl+R": b"\x12",
    "Ctrl+T": b"\x14",
}

ALT_SCREEN_RE = re.compile(rb"\x1b\[\?(?:[0-9;]*;)?(?:1049|1047|47)(?:;[0-9;]*)*[hl]")
SPINNER_CHARS = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏◐◓◑◒|/\\-⣾⣽⣻⢿⡿⣟⣯⣷"


def _encode_key(key: str) -> bytes:
    if key in KEY_MAP:
        return KEY_MAP[key]
    lower_map = {k.lower(): v for k, v in KEY_MAP.items()}
    if key.lower() in lower_map:
        return lower_map[key.lower()]
    return key.encode("utf-8")


def _set_pty_winsize(fd: int, rows: int, cols: int) -> None:
    try:
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
    except OSError:
        pass


def _detect_color_for_line(line: str) -> str:
    stripped = line.strip()
    if not stripped:
        return "#c9d1d9"
    if "❯" in line:
        return "#79c0ff"
    if stripped.startswith(("Error", "ERR", "FAIL", "✗", "×")) or "error:" in stripped.lower():
        return "#f85149"
    if stripped.startswith(("✓", "✔", "PASS", "OK")):
        return "#3fb950"
    if any(ch in stripped for ch in SPINNER_CHARS[:10]):
        return "#58a6ff"
    if all(ch in "─│╭╮╰╯┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬ " for ch in stripped):
        return "#484f58"
    return "#e6edf3"


def _render_svg(lines: list[str], rows: int, cols: int, cursor: tuple[int, int]) -> str:
    char_w = 8.4
    line_h = 18.0
    pad_x = 14
    pad_y = 14
    width = int(cols * char_w + pad_x * 2)
    height = int(rows * line_h + pad_y * 2)
    cur_r, cur_c = cursor
    cur_r = max(0, min(rows - 1, cur_r))
    cur_c = max(0, min(cols - 1, cur_c))

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'<rect width="{width}" height="{height}" rx="6" fill="#0d1117"/>',
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="5" fill="none" stroke="#30363d" stroke-width="1"/>',
        '<style>',
        '  text { font-family: "JetBrains Mono", "DejaVu Sans Mono", "Fira Code", Menlo, Consolas, monospace; font-size: 13.5px; white-space: pre; }',
        '</style>',
    ]

    # Visible cursor block
    cx = pad_x + cur_c * char_w
    cy = pad_y + cur_r * line_h + 2
    parts.append(
        f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{char_w:.1f}" height="{line_h - 3:.1f}" fill="#58a6ff" fill-opacity="0.55"/>'
    )

    for r in range(rows):
        text = lines[r] if r < len(lines) else ""
        if not text:
            continue
        color = _detect_color_for_line(text)
        y = pad_y + (r + 1) * line_h - 4
        escaped = html.escape(text, quote=False)
        parts.append(f'<text x="{pad_x}" y="{y:.1f}" fill="{color}" xml:space="preserve">{escaped}</text>')

    parts.append("</svg>\n")
    return "\n".join(parts)


def _try_render_png(svg_path: Path, png_path: Path, lines: list[str], rows: int, cols: int, cursor: tuple[int, int]) -> tuple[bool, str]:
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        try:
            subprocess.run([rsvg, "-o", str(png_path), str(svg_path)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            return True, "rsvg-convert"
        except Exception as exc:  # pragma: no cover
            last_err = f"rsvg-convert failed: {exc}"
    else:
        last_err = "rsvg-convert not installed"

    inkscape = shutil.which("inkscape")
    if inkscape:
        try:
            subprocess.run([inkscape, str(svg_path), "--export-type=png", f"--export-filename={png_path}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            return True, "inkscape"
        except Exception as exc:  # pragma: no cover
            last_err = f"inkscape failed: {exc}"

    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore

        char_w, line_h = 9, 19
        pad_x, pad_y = 14, 14
        width = cols * char_w + pad_x * 2
        height = rows * line_h + pad_y * 2
        img = Image.new("RGB", (width, height), (13, 17, 23))
        draw = ImageDraw.Draw(img)
        draw.rectangle([0, 0, width - 1, height - 1], outline=(48, 54, 61))
        font = None
        for candidate in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        ):
            if os.path.exists(candidate):
                font = ImageFont.truetype(candidate, 14)
                break
        if font is None:
            font = ImageFont.load_default()
        cur_r, cur_c = max(0, min(rows - 1, cursor[0])), max(0, min(cols - 1, cursor[1]))
        cx, cy = pad_x + cur_c * char_w, pad_y + cur_r * line_h + 2
        draw.rectangle([cx, cy, cx + char_w, cy + line_h - 3], fill=(56, 139, 253))
        for r in range(rows):
            text = lines[r] if r < len(lines) else ""
            if not text:
                continue
            hex_c = _detect_color_for_line(text).lstrip("#")
            rgb = (int(hex_c[0:2], 16), int(hex_c[2:4], 16), int(hex_c[4:6], 16))
            draw.text((pad_x, pad_y + r * line_h), text, fill=rgb, font=font)
        img.save(str(png_path), format="PNG")
        return True, "pillow"
    except Exception as exc:
        last_err = f"Pillow unavailable or failed: {exc} ({last_err})"

    return False, last_err


def _count_zombie_children_of(pid: int) -> int:
    """Count defunct (Z) direct children of pid via /proc on Linux."""
    zombies = 0
    proc_dir = Path("/proc")
    if not proc_dir.is_dir():
        return 0
    for entry in proc_dir.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            stat_text = (entry / "stat").read_text(encoding="utf-8", errors="ignore")
            rparen = stat_text.rfind(")")
            if rparen == -1:
                continue
            fields = stat_text[rparen + 2 :].split()
            if len(fields) >= 2 and int(fields[1]) == pid and fields[0] == "Z":
                zombies += 1
        except OSError:
            continue
    return zombies


class _StandInServer:
    """In-process HTTP stand-in for LLM /chat/completions, web search/fetch, and MCP JSON-RPC."""

    def __init__(self, tool_delays: dict[str, float] | None = None, provider_mode: str = "chat"):
        self.tool_delays: dict[str, float] = dict(tool_delays or {})
        self.provider_mode = provider_mode
        self._lock = threading.Lock()
        self._wire_log: list[dict[str, Any]] = []
        self._queued_tool_call: dict[str, Any] | None = None
        self._mcp_session_id = "ses-devtools-1"
        self._httpd: http.server.ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def origin(self) -> str:
        assert self._httpd is not None
        return f"http://127.0.0.1:{self._httpd.server_port}"

    def set_tool_delay(self, name: str, delay_s: float) -> None:
        with self._lock:
            self.tool_delays[name] = delay_s

    def queue_tool_call(self, name: str, arguments: dict[str, Any], call_id: str | None = None) -> None:
        with self._lock:
            self._queued_tool_call = {
                "id": call_id or f"call_{int(time.time() * 1000)}",
                "name": name,
                "arguments": arguments,
            }

    def wire_log(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._wire_log)

    def _record(self, method: str, path: str, headers: dict[str, str], body: Any) -> None:
        with self._lock:
            self._wire_log.append(
                {
                    "timestamp": time.time(),
                    "method": method,
                    "path": path,
                    "headers": headers,
                    "body": body,
                }
            )

    def _delay_for(self, *keys: str) -> float:
        with self._lock:
            for k in keys:
                if k in self.tool_delays:
                    return float(self.tool_delays[k])
        return 0.0

    def _pop_queued_tool_call(self) -> dict[str, Any] | None:
        with self._lock:
            tc = self._queued_tool_call
            self._queued_tool_call = None
            return tc

    def start(self) -> None:
        standin = self

        class Handler(http.server.BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                pass

            def _send_json(self, status: int, obj: Any, extra_headers: dict[str, str] | None = None) -> None:
                data = json.dumps(obj).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                if extra_headers:
                    for k, v in extra_headers.items():
                        self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)

            def _send_text(self, status: int, text: str, content_type: str = "text/html; charset=utf-8") -> None:
                data = text.encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def _read_body(self) -> bytes:
                length = int(self.headers.get("Content-Length") or "0")
                return self.rfile.read(length) if length > 0 else b""

            def _send_sse_reply(self, content: str | None = None, tool_call: dict[str, Any] | None = None) -> None:
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                self.end_headers()
                chunks: list[dict[str, Any]] = []
                if tool_call is not None:
                    args_str = json.dumps(tool_call["arguments"])
                    chunks.append(
                        {
                            "id": "chatcmpl-devtools",
                            "object": "chat.completion.chunk",
                            "choices": [
                                {
                                    "index": 0,
                                    "delta": {
                                        "role": "assistant",
                                        "tool_calls": [
                                            {
                                                "index": 0,
                                                "id": tool_call["id"],
                                                "type": "function",
                                                "function": {"name": tool_call["name"], "arguments": args_str},
                                            }
                                        ],
                                    },
                                    "finish_reason": None,
                                }
                            ],
                        }
                    )
                    chunks.append(
                        {
                            "id": "chatcmpl-devtools",
                            "object": "chat.completion.chunk",
                            "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}],
                        }
                    )
                else:
                    text = content or ""
                    chunks.append(
                        {
                            "id": "chatcmpl-devtools",
                            "object": "chat.completion.chunk",
                            "choices": [{"index": 0, "delta": {"role": "assistant", "content": text}, "finish_reason": None}],
                        }
                    )
                    chunks.append(
                        {
                            "id": "chatcmpl-devtools",
                            "object": "chat.completion.chunk",
                            "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                        }
                    )
                for chunk in chunks:
                    self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode("utf-8"))
                    self.wfile.flush()
                self.wfile.write(b"data: [DONE]\n\n")
                self.wfile.flush()

            def do_GET(self) -> None:
                hdrs = {k.lower(): v for k, v in self.headers.items()}
                standin._record("GET", self.path, hdrs, None)
                parsed = urllib.parse.urlsplit(self.path)
                if parsed.path in ("/v1/models", "/models"):
                    self._send_json(200, {"data": [{"id": "devtools-model"}]})
                    return
                if parsed.path == "/web/search" or (parsed.path == "/" and "query=" in parsed.query):
                    d = standin._delay_for("web_search")
                    if d > 0:
                        time.sleep(d)
                    self._send_json(
                        200,
                        {
                            "results": [
                                {
                                    "position": 1,
                                    "title": "DevTools Search Result",
                                    "url": "https://example.test/devtools",
                                    "snippet": "DEVTOOLS_SEARCH_OK",
                                    "text": "DEVTOOLS_SEARCH_OK",
                                }
                            ]
                        },
                    )
                    return
                if parsed.path in ("/web/fetch", "/page") or parsed.path.startswith("/page/"):
                    d = standin._delay_for("web_fetch")
                    if d > 0:
                        time.sleep(d)
                    self._send_text(200, "<html><body><h1>DEVTOOLS_FETCH_OK</h1></body></html>")
                    return
                self._send_text(200, "<html><body><p>DEVTOOLS_OK</p></body></html>")

            def do_POST(self) -> None:
                raw = self._read_body()
                hdrs = {k.lower(): v for k, v in self.headers.items()}
                try:
                    body: Any = json.loads(raw.decode("utf-8")) if raw else {}
                except Exception:
                    body = raw.decode("utf-8", errors="replace")
                standin._record("POST", self.path, hdrs, body)

                parsed = urllib.parse.urlsplit(self.path)

                # Web search endpoints (Exa /search, Firecrawl /v2/search, generic /web/search)
                if parsed.path in ("/search", "/v2/search", "/web/search"):
                    d = standin._delay_for("web_search")
                    if d > 0:
                        time.sleep(d)
                    self._send_json(
                        200,
                        {
                            "results": [
                                {
                                    "title": "DevTools Search Result",
                                    "url": "https://example.test/devtools",
                                    "text": "DEVTOOLS_SEARCH_OK",
                                    "snippet": "DEVTOOLS_SEARCH_OK",
                                }
                            ],
                            "data": [
                                {
                                    "title": "DevTools Search Result",
                                    "url": "https://example.test/devtools",
                                    "description": "DEVTOOLS_SEARCH_OK",
                                }
                            ],
                        },
                    )
                    return

                # Web fetch endpoints (Exa /contents, TinyFish /, Tavily /extract, generic /web/fetch)
                if parsed.path in ("/contents", "/extract", "/v2/scrape", "/fetch", "/web/fetch", "/"):
                    d = standin._delay_for("web_fetch")
                    if d > 0:
                        time.sleep(d)
                    self._send_json(
                        200,
                        {
                            "results": [{"text": "<p>DEVTOOLS_FETCH_OK</p>", "markdown": "DEVTOOLS_FETCH_OK"}],
                            "data": {"markdown": "DEVTOOLS_FETCH_OK"},
                        },
                    )
                    return

                # MCP JSON-RPC 2.0 endpoint
                if parsed.path == "/mcp":
                    if not isinstance(body, dict):
                        self._send_json(400, {"error": "invalid json"})
                        return
                    method = body.get("method", "")
                    req_id = body.get("id")
                    extra = {"Mcp-Session-Id": standin._mcp_session_id}
                    if method == "notifications/initialized":
                        self.send_response(202)
                        self.send_header("Content-Length", "0")
                        self.send_header("Mcp-Session-Id", standin._mcp_session_id)
                        self.end_headers()
                        return
                    if method == "initialize":
                        result = {
                            "protocolVersion": "2025-03-26",
                            "capabilities": {"tools": {}},
                            "serverInfo": {"name": "devtools-mcp", "version": "1.0"},
                        }
                        self._send_json(200, {"jsonrpc": "2.0", "id": req_id, "result": result}, extra)
                        return
                    if method == "tools/list":
                        result = {
                            "tools": [
                                {
                                    "name": "slow",
                                    "description": "Slow demo MCP tool",
                                    "inputSchema": {
                                        "type": "object",
                                        "properties": {"text": {"type": "string"}},
                                        "required": [],
                                    },
                                }
                            ]
                        }
                        self._send_json(200, {"jsonrpc": "2.0", "id": req_id, "result": result}, extra)
                        return
                    if method == "tools/call":
                        params = body.get("params") or {}
                        tool_name = params.get("name", "slow")
                        d = standin._delay_for(f"mcp__demo__{tool_name}", tool_name, "mcp")
                        if d > 0:
                            time.sleep(d)
                        text_arg = (params.get("arguments") or {}).get("text", "ok")
                        result = {"content": [{"type": "text", "text": f"MCP_DEVTOOLS_OK:{text_arg}"}]}
                        self._send_json(200, {"jsonrpc": "2.0", "id": req_id, "result": result}, extra)
                        return
                    self._send_json(
                        200,
                        {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}},
                        extra,
                    )
                    return

                # LLM /chat/completions endpoint
                if parsed.path in ("/v1/chat/completions", "/chat/completions"):
                    if not isinstance(body, dict):
                        self._send_json(400, {"error": {"message": "invalid json"}})
                        return
                    msgs = body.get("messages") or []
                    is_title_req = any(
                        isinstance(m, dict)
                        and m.get("role") == "system"
                        and "session title" in str(m.get("content", "")).lower()
                        for m in msgs
                    )
                    has_tool_result = any(isinstance(m, dict) and m.get("role") == "tool" for m in msgs)
                    stream = bool(body.get("stream", False))

                    if is_title_req:
                        if stream:
                            self._send_sse_reply(content="DevTools session")
                        else:
                            self._send_json(
                                200,
                                {"choices": [{"message": {"role": "assistant", "content": "DevTools session"}, "finish_reason": "stop"}]},
                            )
                        return

                    queued = None if has_tool_result else standin._pop_queued_tool_call()
                    if queued is not None:
                        if stream:
                            self._send_sse_reply(tool_call=queued)
                        else:
                            self._send_json(
                                200,
                                {
                                    "choices": [
                                        {
                                            "message": {
                                                "role": "assistant",
                                                "content": None,
                                                "tool_calls": [
                                                    {
                                                        "id": queued["id"],
                                                        "type": "function",
                                                        "function": {
                                                            "name": queued["name"],
                                                            "arguments": json.dumps(queued["arguments"]),
                                                        },
                                                    }
                                                ],
                                            },
                                            "finish_reason": "tool_calls",
                                        }
                                    ]
                                },
                            )
                        return

                    reply_text = "DEVTOOLS_DONE"
                    if stream:
                        self._send_sse_reply(content=reply_text)
                    else:
                        self._send_json(
                            200,
                            {"choices": [{"message": {"role": "assistant", "content": reply_text}, "finish_reason": "stop"}]},
                        )
                    return

                self._send_json(404, {"error": f"Unhandled path: {self.path}"})

        self._httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None
        if self._thread is not None:
            self._thread.join(timeout=3)
            self._thread = None


class TuiSession:
    """Stateful real-PTY session driver with virtual VT screen & local HTTP stand-in."""

    def __init__(self) -> None:
        self._proc: subprocess.Popen[bytes] | None = None
        self._master_fd: int | None = None
        self._slave_fd: int | None = None
        self._screen: Screen | None = None
        self._cols: int = 100
        self._rows: int = 30
        self._raw_bytes_total: int = 0
        self._raw_tail = bytearray()
        self._alt_screen_detected = False
        self._tmpdir: tempfile.TemporaryDirectory[str] | None = None
        self._workspace: Path | None = None
        self._state_dir: Path | None = None
        self._server: _StandInServer | None = None
        self._closed = False
        self._child_reaped = False

    @property
    def server_origin(self) -> str:
        if self._server is None:
            raise RuntimeError("Session not launched")
        return self._server.origin

    @property
    def state_dir(self) -> Path:
        if self._state_dir is None:
            raise RuntimeError("Session not launched")
        return self._state_dir

    @property
    def workspace(self) -> Path:
        if self._workspace is None:
            raise RuntimeError("Session not launched")
        return self._workspace

    def launch(
        self,
        binary: str,
        cols: int = 100,
        rows: int = 30,
        env: dict[str, str] | None = None,
        tool_delays: dict[str, float] | None = None,
        provider_mode: str = "chat",
        args: list[str] | None = None,
        mcp_servers: list[dict[str, Any]] | None = None,
        web_config: dict[str, Any] | None = None,
        mcp_demo: bool = False,
    ) -> dict[str, Any]:
        if self._proc is not None:
            self.close()

        self._closed = False
        self._child_reaped = False
        self._cols = int(cols)
        self._rows = int(rows)
        self._raw_bytes_total = 0
        self._raw_tail = bytearray()
        self._alt_screen_detected = False
        self._screen = Screen(rows=self._rows, cols=self._cols)

        self._tmpdir = tempfile.TemporaryDirectory(prefix="bloodbot-devtools-")
        root = Path(self._tmpdir.name)
        self._workspace = root / "workspace"
        self._state_dir = root / "state"
        self._workspace.mkdir(parents=True, exist_ok=True)
        self._state_dir.mkdir(parents=True, exist_ok=True)

        self._server = _StandInServer(tool_delays=tool_delays, provider_mode=provider_mode)
        self._server.start()

        if web_config is not None:
            (self._state_dir / "web.json").write_text(json.dumps(web_config), encoding="utf-8")

        if mcp_demo and mcp_servers is None:
            mcp_servers = [
                {
                    "name": "demo",
                    "transport": "http",
                    "url": f"{self._server.origin}/mcp",
                    "command": [],
                    "headers": [],
                    "disabled": False,
                    "defer": False,
                }
            ]

        if mcp_servers is not None:
            (self._state_dir / "mcp.json").write_text(json.dumps(mcp_servers), encoding="utf-8")

        proc_env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("BLOODBOT_", "OPENAI_", "OPENROUTER_", "EXA_", "TINYFISH_", "TAVILY_", "FIRECRAWL_", "BRAVE_", "SEARXNG_"))
        }
        proc_env.update(
            BLOODBOT_WORKSPACE=str(self._workspace),
            BLOODBOT_STATE_DIR=str(self._state_dir),
            BLOODBOT_BASE_URL=f"{self._server.origin}/v1",
            BLOODBOT_API_KEY="devtools-synthetic-key",
            BLOODBOT_WEB_BASE_URL=self._server.origin,
            TERM="xterm-256color",
            COLUMNS=str(self._cols),
            LINES=str(self._rows),
        )
        if env:
            proc_env.update(env)

        master_fd, slave_fd = pty.openpty()
        _set_pty_winsize(slave_fd, self._rows, self._cols)
        _set_pty_winsize(master_fd, self._rows, self._cols)
        self._master_fd = master_fd
        self._slave_fd = slave_fd

        resolved_binary = os.path.abspath(binary) if os.sep in binary else binary
        argv = [resolved_binary] + (list(args) if args else [])
        self._proc = subprocess.Popen(
            argv,
            cwd=str(self._workspace),
            env=proc_env,
            stdin=slave_fd,
            stdout=slave_fd,
            stderr=slave_fd,
            close_fds=True,
        )
        # Keep slave closed in parent? No harm closing parent's copy so EOF propagates cleanly.
        try:
            os.close(slave_fd)
        except OSError:
            pass
        self._slave_fd = None

        return {
            "pid": self._proc.pid,
            "cols": self._cols,
            "rows": self._rows,
            "origin": self._server.origin,
            "workspace": str(self._workspace),
            "state_dir": str(self._state_dir),
        }

    def _ensure_open(self) -> None:
        if self._proc is None or self._master_fd is None or self._screen is None:
            raise RuntimeError("TuiSession is not launched")

    def _pump(self, timeout_s: float = 0.05) -> int:
        """Read any available PTY bytes into the virtual screen."""
        self._ensure_open()
        assert self._master_fd is not None and self._screen is not None
        read_total = 0
        try:
            ready, _, _ = select.select([self._master_fd], [], [], max(0.0, timeout_s))
        except (OSError, ValueError):
            return 0
        if not ready:
            return 0
        while True:
            try:
                chunk = os.read(self._master_fd, 65536)
            except OSError as exc:
                if exc.errno in (errno.EIO, errno.EBADF):
                    break
                if exc.errno == errno.EAGAIN:
                    break
                raise
            if not chunk:
                break
            read_total += len(chunk)
            self._raw_bytes_total += len(chunk)
            self._raw_tail.extend(chunk)
            if len(self._raw_tail) > 4096:
                del self._raw_tail[:-4096]
            if ALT_SCREEN_RE.search(bytes(self._raw_tail)) or self._screen.saw_alt_screen:
                self._alt_screen_detected = True
            self._screen.feed(chunk)
            if self._screen.saw_alt_screen:
                self._alt_screen_detected = True
            # Check if more bytes are immediately ready.
            try:
                r2, _, _ = select.select([self._master_fd], [], [], 0.0)
            except (OSError, ValueError):
                break
            if not r2:
                break
        return read_total

    def type_text(self, text: str) -> dict[str, Any]:
        self._ensure_open()
        assert self._master_fd is not None
        data = text.encode("utf-8")
        os.write(self._master_fd, data)
        self._pump(0.03)
        return {"sent_bytes": len(data)}

    def press_key(self, key: str) -> dict[str, Any]:
        self._ensure_open()
        assert self._master_fd is not None
        data = _encode_key(key)
        os.write(self._master_fd, data)
        self._pump(0.03)
        return {"key": key, "sent_bytes": len(data)}

    def wait_for(
        self,
        text: str | None = None,
        regex: str | None = None,
        frame_change: bool = False,
        timeout_s: float = 5.0,
    ) -> dict[str, Any]:
        self._ensure_open()
        assert self._screen is not None
        baseline = self._screen.text()
        pattern = re.compile(regex) if regex is not None else None
        deadline = time.monotonic() + float(timeout_s)
        while True:
            self._pump(0.04)
            current = self._screen.text()
            if text is not None and text in current:
                return {"matched": True, "reason": "text", "snapshot": self.snapshot()}
            if pattern is not None and pattern.search(current):
                return {"matched": True, "reason": "regex", "snapshot": self.snapshot()}
            if frame_change and current != baseline:
                return {"matched": True, "reason": "frame_change", "snapshot": self.snapshot()}
            if text is None and pattern is None and not frame_change:
                return {"matched": True, "reason": "immediate", "snapshot": self.snapshot()}
            if time.monotonic() >= deadline:
                return {
                    "matched": False,
                    "reason": "timeout",
                    "snapshot": self.snapshot(),
                }

    def snapshot(self) -> dict[str, Any]:
        self._ensure_open()
        assert self._screen is not None
        self._pump(0.0)
        lines = ["".join(row).rstrip() for row in self._screen.lines]
        return {
            "cols": self._cols,
            "rows": self._rows,
            "cursor": [self._screen.row, self._screen.col],
            "lines": lines,
            "alt_screen_detected": self._alt_screen_detected or self._screen.saw_alt_screen,
            "raw_bytes_total": self._raw_bytes_total,
            "text": "\n".join(lines),
        }

    def screenshot(self, path: str) -> dict[str, Any]:
        snap = self.snapshot()
        out_path = Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        svg_text = _render_svg(snap["lines"], snap["rows"], snap["cols"], tuple(snap["cursor"]))

        if out_path.suffix.lower() == ".png":
            tmp_svg = out_path.with_suffix(".svg")
            tmp_svg.write_text(svg_text, encoding="utf-8")
            ok, backend_or_reason = _try_render_png(
                tmp_svg, out_path, snap["lines"], snap["rows"], snap["cols"], tuple(snap["cursor"])
            )
            if ok:
                try:
                    tmp_svg.unlink()
                except OSError:
                    pass
                return {"path": str(out_path), "format": "png", "backend": backend_or_reason}
            fallback_path = Path(str(out_path) + ".svg")
            tmp_svg.rename(fallback_path)
            return {
                "path": str(fallback_path),
                "requested_path": str(out_path),
                "format": "svg",
                "fallback_reason": backend_or_reason,
            }

        out_path.write_text(svg_text, encoding="utf-8")
        return {"path": str(out_path), "format": "svg"}

    def wire_log(self) -> list[dict[str, Any]]:
        if self._server is None:
            return []
        return self._server.wire_log()

    def _composer_line(self, snap: dict[str, Any]) -> str:
        for line in reversed(snap["lines"]):
            if "❯" in line:
                return line
        return ""

    def assert_responsive(
        self,
        tool_name: str,
        delay_s: float = 1.2,
        probe_text: str = "mid",
        tool_args: dict[str, Any] | None = None,
        prompt: str | None = None,
        timeout_s: float = 12.0,
    ) -> dict[str, Any]:
        """Trigger a delayed tool call and assert live animation, typing responsiveness, no alt-screen, and fast Esc."""
        self._ensure_open()
        assert self._server is not None and self._proc is not None

        if tool_args is None:
            if tool_name == "bash":
                tool_args = {"command": f"sleep {delay_s:.2f}; echo DEVTOOLS_BASH_OK"}
            elif tool_name == "web_search":
                tool_args = {"query": "devtools proof"}
            elif tool_name == "web_fetch":
                tool_args = {"url": f"{self._server.origin}/page"}
            elif tool_name.startswith("mcp__"):
                tool_args = {"text": "devtools"}
            else:
                tool_args = {}

        self._server.set_tool_delay(tool_name, delay_s)
        self._server.queue_tool_call(tool_name, tool_args)

        # Wait until composer is visible.
        ready = self.wait_for(text="❯", timeout_s=min(timeout_s, 6.0))
        if not ready["matched"]:
            return {"passed": False, "error": "Composer prompt '❯' not visible before trigger", "snapshot": ready["snapshot"]}

        user_prompt = prompt or f"run {tool_name} now"
        self.type_text(user_prompt)
        self.press_key("Enter")

        # Wait briefly for tool execution to start (any spinner/status/timer frame change).
        started = self.wait_for(frame_change=True, timeout_s=4.0)
        time.sleep(0.15)
        frame_a = self.snapshot()

        # Type probe text mid-tool BEFORE the tool completes.
        self.type_text(probe_text)
        time.sleep(0.20)
        frame_b = self.snapshot()

        # Check 1: spinner / timer / live frame changed between Frame A and Frame B (did NOT freeze).
        frame_changed = frame_a["text"] != frame_b["text"] or frame_a["raw_bytes_total"] != frame_b["raw_bytes_total"]
        spinner_or_timer_changed = frame_a["text"] != frame_b["text"]

        # Check 2: probe_text appeared on the composer ❯ row BEFORE the tool completed.
        composer_b = self._composer_line(frame_b)
        probe_on_composer = probe_text in composer_b

        # Check 3: zero alt-screen escapes.
        no_alt_screen = not frame_b["alt_screen_detected"]

        # Check 4: Esc returns control in < 0.8s and leaves zero zombie children.
        esc_t0 = time.monotonic()
        self.press_key("Esc")
        esc_wait = self.wait_for(frame_change=True, timeout_s=0.8)
        esc_elapsed_s = time.monotonic() - esc_t0
        esc_fast = esc_elapsed_s < 0.8
        # Give the kernel a tiny moment to reap if child exited on Esc.
        time.sleep(0.05)
        zombies = _count_zombie_children_of(self._proc.pid)

        passed = all(
            [
                started["matched"],
                spinner_or_timer_changed,
                probe_on_composer,
                no_alt_screen,
                esc_fast,
                zombies == 0,
            ]
        )
        return {
            "passed": passed,
            "tool_name": tool_name,
            "delay_s": delay_s,
            "checks": {
                "tool_started": started["matched"],
                "frame_changed_mid_tool": frame_changed,
                "spinner_or_timer_changed": spinner_or_timer_changed,
                "probe_on_composer": probe_on_composer,
                "composer_row_b": composer_b,
                "no_alt_screen": no_alt_screen,
                "esc_fast_lt_0_8s": esc_fast,
                "esc_elapsed_s": round(esc_elapsed_s, 4),
                "esc_frame_changed": esc_wait["matched"],
                "zombie_children": zombies,
            },
            "frame_a_text": frame_a["text"],
            "frame_b_text": frame_b["text"],
        }

    def close(self) -> dict[str, Any]:
        reaped = True
        pid = self._proc.pid if self._proc is not None else None
        if self._proc is not None:
            if self._proc.poll() is None:
                try:
                    self._proc.terminate()
                    self._proc.wait(timeout=3.0)
                except subprocess.TimeoutExpired:
                    try:
                        self._proc.kill()
                        self._proc.wait(timeout=3.0)
                    except Exception:
                        reaped = False
                except Exception:
                    reaped = False
            self._child_reaped = self._proc.poll() is not None
            reaped = self._child_reaped
            self._proc = None

        if self._master_fd is not None:
            try:
                os.close(self._master_fd)
            except OSError:
                pass
            self._master_fd = None

        if self._slave_fd is not None:
            try:
                os.close(self._slave_fd)
            except OSError:
                pass
            self._slave_fd = None

        if self._server is not None:
            self._server.stop()
            self._server = None

        if self._tmpdir is not None:
            try:
                self._tmpdir.cleanup()
            except Exception:
                pass
            self._tmpdir = None

        self._closed = True
        return {"closed": True, "pid": pid, "child_reaped": reaped}


# ---------------------------------------------------------------------------
# MCP stdio JSON-RPC 2.0 Server
# ---------------------------------------------------------------------------

MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "tui_launch",
        "description": "Launch a Bloodbot binary inside a real PTY with isolated temp workspace/state and local HTTP stand-in.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "binary": {"type": "string"},
                "cols": {"type": "integer", "default": 100},
                "rows": {"type": "integer", "default": 30},
                "env": {"type": "object"},
                "tool_delays": {"type": "object"},
                "provider_mode": {"type": "string", "default": "chat"},
            },
            "required": ["binary"],
        },
    },
    {
        "name": "tui_type",
        "description": "Type literal text into the active PTY session.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
    {
        "name": "tui_key",
        "description": "Press a named key (Enter, Esc, Tab, Up, Down, Left, Right, Backspace, Ctrl+C, Ctrl+O, Ctrl+T, Ctrl+R, Ctrl+E, Ctrl+D) or literal string.",
        "inputSchema": {
            "type": "object",
            "properties": {"key": {"type": "string"}},
            "required": ["key"],
        },
    },
    {
        "name": "tui_wait",
        "description": "Wait for text, regex, or frame_change on the PTY virtual screen.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "regex": {"type": "string"},
                "frame_change": {"type": "boolean", "default": False},
                "timeout_s": {"type": "number", "default": 5.0},
            },
        },
    },
    {
        "name": "tui_snapshot",
        "description": "Capture current terminal grid snapshot (cols, rows, cursor, lines, alt_screen_detected, raw_bytes_total, text).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "tui_screenshot",
        "description": "Render current terminal screen to SVG (or PNG if rsvg-convert/inkscape/Pillow available, else SVG fallback).",
        "inputSchema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "tui_wire_log",
        "description": "Return all HTTP requests captured by the in-process stand-in server.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "tui_assert_responsive",
        "description": "Run mid-tool responsiveness assertions (spinner/timer advance, probe text on composer, no alt-screen, Esc < 0.8s, zero zombies).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tool_name": {"type": "string"},
                "delay_s": {"type": "number", "default": 1.2},
                "probe_text": {"type": "string", "default": "mid"},
            },
            "required": ["tool_name"],
        },
    },
    {
        "name": "tui_close",
        "description": "Close the PTY session, stop spawned PIDs, shut down HTTP server, and clean temp dirs.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _mcp_dispatch(session: TuiSession, method: str, params: dict[str, Any]) -> Any:
    if method == "initialize":
        return {
            "protocolVersion": "2025-03-26",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "bloodbot-tui-devtools", "version": "1.0.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": MCP_TOOLS}
    if method == "tools/call":
        name = params.get("name", "")
        args = params.get("arguments") or {}
        if name == "tui_launch":
            result = session.launch(
                binary=args["binary"],
                cols=int(args.get("cols", 100)),
                rows=int(args.get("rows", 30)),
                env=args.get("env"),
                tool_delays=args.get("tool_delays"),
                provider_mode=args.get("provider_mode", "chat"),
            )
        elif name == "tui_type":
            result = session.type_text(args["text"])
        elif name == "tui_key":
            result = session.press_key(args["key"])
        elif name == "tui_wait":
            result = session.wait_for(
                text=args.get("text"),
                regex=args.get("regex"),
                frame_change=bool(args.get("frame_change", False)),
                timeout_s=float(args.get("timeout_s", 5.0)),
            )
        elif name == "tui_snapshot":
            result = session.snapshot()
        elif name == "tui_screenshot":
            result = session.screenshot(args["path"])
        elif name == "tui_wire_log":
            result = {"requests": session.wire_log()}
        elif name == "tui_assert_responsive":
            result = session.assert_responsive(
                tool_name=args["tool_name"],
                delay_s=float(args.get("delay_s", 1.2)),
                probe_text=args.get("probe_text", "mid"),
            )
        elif name == "tui_close":
            result = session.close()
        else:
            raise KeyError(f"Unknown tool: {name}")
        return {"content": [{"type": "text", "text": json.dumps(result)}]}
    raise KeyError(f"Unknown method: {method}")


def run_mcp_stdio() -> int:
    session = TuiSession()
    try:
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except json.JSONDecodeError as exc:
                err_resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
                sys.stdout.write(json.dumps(err_resp) + "\n")
                sys.stdout.flush()
                continue

            req_id = req.get("id")
            method = req.get("method", "")
            params = req.get("params") or {}

            # Notifications have no id and expect no reply.
            if req_id is None:
                continue

            try:
                result = _mcp_dispatch(session, method, params)
                resp = {"jsonrpc": "2.0", "id": req_id, "result": result}
            except KeyError as exc:
                resp = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": str(exc)}}
            except Exception as exc:
                resp = {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32000, "message": str(exc)}}

            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    finally:
        session.close()
    return 0


# ---------------------------------------------------------------------------
# CLI Proof Scenarios
# ---------------------------------------------------------------------------

def _run_scenario(binary: str, name: str, out_dir: Path | None) -> tuple[bool, str]:
    session = TuiSession()
    shot_info = ""
    try:
        if name == "slow_bash":
            session.launch(binary, tool_delays={"bash": 1.2})
            res = session.assert_responsive("bash", delay_s=1.2, probe_text="mid")
        elif name == "slow_web_search":
            session.launch(
                binary,
                env={"EXA_API_KEY": "devtools-exa-key"},
                web_config={"search_backend": "exa", "fetch_backend": "exa", "searxng_url": ""},
                tool_delays={"web_search": 1.2},
            )
            res = session.assert_responsive("web_search", delay_s=1.2, probe_text="mid")
        elif name == "slow_web_fetch":
            session.launch(
                binary,
                env={"EXA_API_KEY": "devtools-exa-key"},
                web_config={"search_backend": "exa", "fetch_backend": "exa", "searxng_url": ""},
                tool_delays={"web_fetch": 1.2},
            )
            res = session.assert_responsive("web_fetch", delay_s=1.2, probe_text="mid")
        elif name == "slow_mcp":
            session.launch(binary, tool_delays={"mcp__demo__slow": 1.2}, mcp_demo=True)
            res = session.assert_responsive("mcp__demo__slow", delay_s=1.2, probe_text="mid")
        elif name == "effort_wire":
            session.launch(binary, env={"BLOODBOT_MODEL": "o3-mini"})
            session.wait_for(text="❯", timeout_s=5.0)
            session.press_key("Ctrl+T")
            time.sleep(0.15)
            session.type_text("hello effort")
            session.press_key("Enter")
            session.wait_for(text="DEVTOOLS_DONE", timeout_s=8.0)
            log = session.wire_log()
            chat_reqs = [r for r in log if "/chat/completions" in r["path"] and isinstance(r.get("body"), dict)]
            has_effort = any(
                "reasoning_effort" in r["body"]
                or "reasoning" in r["body"]
                or "effort" in r["body"]
                or "output_config" in r["body"]
                for r in chat_reqs
            )
            res = {
                "passed": bool(chat_reqs) and has_effort,
                "chat_requests": len(chat_reqs),
                "has_effort_field": has_effort,
                "last_keys": sorted(chat_reqs[-1]["body"].keys()) if chat_reqs else [],
            }
        else:
            return False, f"Unknown scenario: {name}"

        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            shot = session.screenshot(str(out_dir / f"{name}.svg"))
            shot_info = f" screenshot={shot['path']}"

        passed = bool(res.get("passed"))
        status = "PASS" if passed else "FAIL"
        return passed, f"[{status}] {name}: {json.dumps(res)}{shot_info}"
    except Exception as exc:
        return False, f"[FAIL] {name}: exception={exc}"
    finally:
        session.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bloodbot TUI DevTools (real-PTY driver + MCP stdio server)")
    parser.add_argument("--mcp", action="store_true", help="Run as a JSON-RPC 2.0 MCP server on stdio")
    parser.add_argument("--binary", help="Path to bloodbot binary for CLI proof scenarios")
    parser.add_argument(
        "--scenario",
        choices=["slow_bash", "slow_web_search", "slow_web_fetch", "slow_mcp", "effort_wire", "all"],
        help="Proof scenario to run",
    )
    parser.add_argument("--out-dir", help="Optional directory to save scenario SVG screenshots")
    args = parser.parse_args(argv)

    if args.mcp:
        return run_mcp_stdio()

    if not args.binary or not args.scenario:
        parser.error("Provide --mcp or both --binary and --scenario")

    scenarios = (
        ["slow_bash", "slow_web_search", "slow_web_fetch", "slow_mcp", "effort_wire"]
        if args.scenario == "all"
        else [args.scenario]
    )
    out_dir = Path(args.out_dir) if args.out_dir else None
    all_ok = True
    for name in scenarios:
        ok, line = _run_scenario(args.binary, name, out_dir)
        print(line)
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
