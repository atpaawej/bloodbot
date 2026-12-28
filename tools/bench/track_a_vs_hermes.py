#!/usr/bin/env python3
"""Track A: Deterministic local harness benchmark — bloodbot vs Hermes Agent.

Zero API cost. Uses an isolated local OpenAI-compatible HTTP stand-in.
Measures cold start, wall-clock time, peak RSS (ru_maxrss), tool-loop overhead,
large-output (32 KB+) overhead, pre-flight HTTP requests, and turn-1 payload size.
"""

import json
import os
import statistics
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BLOODBOT_BIN = "/home/aawej/bloodbot/build/bloodbot"
HERMES_BIN = "/home/aawej/.local/bin/hermes"
LARGE_OUT_CMD = "python3 -c 'print(\"X\" * 40000)'"


def stats(vals):
    if not vals:
        return {}
    s = sorted(vals)
    p95_idx = min(len(s) - 1, int(round(0.95 * (len(s) - 1))))
    return {
        "n": len(s),
        "min": round(s[0], 1),
        "median": round(statistics.median(s), 1),
        "p95": round(s[p95_idx], 1),
        "max": round(s[-1], 1),
    }


class MockServer:
    def __init__(self):
        self.scenario = "plain"
        self.agent = "bloodbot"
        self.reset()
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                outer.get_paths.append(self.path)
                if self.path.endswith("/models") or "/models/" in self.path:
                    body = json.dumps({"data": [{"id": "bench-model", "object": "model"}]}).encode()
                else:
                    body = b"{}"
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(n)
                now = time.perf_counter()
                try:
                    data = json.loads(raw) if raw else {}
                except Exception:
                    data = {}

                # Ignore tiny probe POSTs (e.g. Hermes sends 22-byte probe)
                is_chat = self.path.endswith("/chat/completions") and len(raw) > 200
                if not is_chat:
                    outer.other_posts.append((self.path, len(raw)))
                    body = json.dumps({
                        "id": "probe",
                        "object": "chat.completion",
                        "choices": [{"index": 0, "message": {"role": "assistant", "content": "OK"}, "finish_reason": "stop"}],
                        "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
                    }).encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                if outer.first_chat_at is None:
                    outer.first_chat_at = now
                step = outer.chat_steps
                outer.chat_steps += 1
                outer.posts.append({
                    "path": self.path,
                    "raw_bytes": len(raw),
                    "stream": bool(data.get("stream")),
                    "n_tools": len(data.get("tools", [])),
                    "tool_names": [t.get("function", {}).get("name") for t in data.get("tools", [])],
                    "sys_bytes": sum(len(json.dumps(m)) for m in data.get("messages", []) if m.get("role") == "system"),
                    "tools_bytes": len(json.dumps(data.get("tools", []))),
                    "at": now,
                    "last_role": data.get("messages", [{}])[-1].get("role") if data.get("messages") else None,
                    "last_content_len": len(str(data.get("messages", [{}])[-1].get("content", ""))) if data.get("messages") else 0,
                })

                tool_call = outer.next_tool_call(step)
                if data.get("stream"):
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.end_headers()
                    if tool_call is not None:
                        tc_name, tc_args = tool_call
                        c1 = {
                            "id": f"c{step}",
                            "object": "chat.completion.chunk",
                            "choices": [{
                                "index": 0,
                                "delta": {
                                    "role": "assistant",
                                    "tool_calls": [{
                                        "index": 0,
                                        "id": f"call_{step}",
                                        "type": "function",
                                        "function": {"name": tc_name, "arguments": json.dumps(tc_args)},
                                    }],
                                },
                                "finish_reason": None,
                            }],
                        }
                        c2 = {
                            "id": f"c{step}",
                            "object": "chat.completion.chunk",
                            "choices": [{"index": 0, "delta": {}, "finish_reason": "tool_calls"}],
                        }
                    else:
                        c1 = {
                            "id": f"c{step}",
                            "object": "chat.completion.chunk",
                            "choices": [{"index": 0, "delta": {"role": "assistant", "content": "BENCH_OK"}, "finish_reason": None}],
                        }
                        c2 = {
                            "id": f"c{step}",
                            "object": "chat.completion.chunk",
                            "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                        }
                    payload = f"data: {json.dumps(c1)}\n\ndata: {json.dumps(c2)}\n\ndata: [DONE]\n\n".encode()
                    self.wfile.write(payload)
                    self.wfile.flush()
                else:
                    if tool_call is not None:
                        tc_name, tc_args = tool_call
                        msg = {
                            "role": "assistant",
                            "content": None,
                            "tool_calls": [{
                                "id": f"call_{step}",
                                "type": "function",
                                "function": {"name": tc_name, "arguments": json.dumps(tc_args)},
                            }],
                        }
                        fr = "tool_calls"
                    else:
                        msg = {"role": "assistant", "content": "BENCH_OK"}
                        fr = "stop"
                    body = json.dumps({
                        "id": f"c{step}",
                        "object": "chat.completion",
                        "choices": [{"index": 0, "message": msg, "finish_reason": fr}],
                        "usage": {"prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110},
                    }).encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def reset(self):
        self.get_paths = []
        self.other_posts = []
        self.posts = []
        self.first_chat_at = None
        self.chat_steps = 0

    def next_tool_call(self, step):
        if self.scenario == "plain":
            return None
        if self.scenario == "large_out":
            if step == 0:
                if self.agent == "bloodbot":
                    return ("bash", {"command": LARGE_OUT_CMD})
                return ("terminal", {"command": LARGE_OUT_CMD})
            return None
        if self.scenario == "tool_loop":
            if self.agent == "bloodbot":
                seq = [
                    ("write", {"path": "bench.txt", "content": "hello bench\n"}),
                    ("read", {"path": "bench.txt"}),
                    ("edit", {"path": "bench.txt", "old_text": "hello", "new_text": "HELLO"}),
                    ("bash", {"command": "cat bench.txt"}),
                ]
            else:
                seq = [
                    ("write_file", {"path": "bench.txt", "content": "hello bench\n"}),
                    ("read_file", {"path": "bench.txt"}),
                    ("terminal", {"command": "sed -i 's/hello/HELLO/' bench.txt"}),
                    ("terminal", {"command": "cat bench.txt"}),
                ]
            if step < len(seq):
                return seq[step]
            return None
        return None

    def close(self):
        self.server.shutdown()


def run_once(mock, agent, scenario, clean_home=False):
    mock.agent = agent
    mock.scenario = scenario
    mock.reset()
    with tempfile.TemporaryDirectory() as d:
        ws = os.path.join(d, "ws")
        st = os.path.join(d, "st")
        fake_home = os.path.join(d, "home")
        os.makedirs(ws)
        os.makedirs(st)
        os.makedirs(fake_home)

        if agent == "bloodbot":
            cmd = [BLOODBOT_BIN, "run benchmark task"]
            env = os.environ.copy()
            env.update({
                "BLOODBOT_BASE_URL": f"http://127.0.0.1:{mock.port}/v1",
                "BLOODBOT_API_KEY": "sk-local-bench",
                "BLOODBOT_MODEL": "bench-model",
                "BLOODBOT_WORKSPACE": ws,
                "BLOODBOT_STATE_DIR": st,
                "NO_COLOR": "1",
            })
            if clean_home:
                env["HOME"] = fake_home
        else:
            cmd = [
                HERMES_BIN, "chat", "--safe-mode",
                "--provider", "custom",
                "--base-url", f"http://127.0.0.1:{mock.port}/v1",
                "--api-key", "sk-local-bench",
                "-m", "bench-model",
                "--in", ws,
                "-Q", "-q", "run benchmark task",
            ]
            env = os.environ.copy()
            env["NO_COLOR"] = "1"

        t0 = time.perf_counter()
        proc = subprocess.Popen(
            cmd,
            env=env,
            cwd=ws,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            out_buf = []
            err_buf = []

            def _rd(stream, buf):
                buf.append(stream.read())

            to = threading.Thread(target=_rd, args=(proc.stdout, out_buf), daemon=True)
            te = threading.Thread(target=_rd, args=(proc.stderr, err_buf), daemon=True)
            to.start()
            te.start()
            _, status, ru = os.wait4(proc.pid, 0)
            to.join(timeout=2)
            te.join(timeout=2)
            t1 = time.perf_counter()
            rc = os.waitstatus_to_exitcode(status)
            rss_kb = ru.ru_maxrss
        except Exception:
            proc.kill()
            raise

        cold_ms = (mock.first_chat_at - t0) * 1000.0 if mock.first_chat_at else None
        wall_ms = (t1 - t0) * 1000.0
        post0 = mock.posts[0] if mock.posts else {}
        tool_out_len = mock.posts[1]["last_content_len"] if len(mock.posts) > 1 else None
        return {
            "rc": rc,
            "wall_ms": round(wall_ms, 1),
            "cold_ms": round(cold_ms, 1) if cold_ms is not None else None,
            "rss_mb": round(rss_kb / 1024.0, 2),
            "n_get": len(mock.get_paths),
            "n_chat_posts": len(mock.posts),
            "n_other_posts": len(mock.other_posts),
            "turn1_bytes": post0.get("raw_bytes"),
            "sys_bytes": post0.get("sys_bytes"),
            "tools_bytes": post0.get("tools_bytes"),
            "n_tools": post0.get("n_tools"),
            "tool_names": post0.get("tool_names"),
            "tool_out_bytes_sent_back": tool_out_len,
            "out_tail": (out_buf[0].decode("utf-8", "replace") if out_buf else "").strip()[-80:],
            "err_tail": (err_buf[0].decode("utf-8", "replace") if err_buf else "").strip()[-120:],
        }


def run_suite(mock, label, agent, scenario, n, clean_home=False):
    runs = []
    for _ in range(n):
        runs.append(run_once(mock, agent, scenario, clean_home=clean_home))
    ok = [r for r in runs if r["rc"] == 0]
    first = runs[0]
    summary = {
        "label": label,
        "agent": agent,
        "scenario": scenario,
        "passed": f"{len(ok)}/{len(runs)}",
        "wall_ms": stats([r["wall_ms"] for r in ok]),
        "cold_ms": stats([r["cold_ms"] for r in ok if r["cold_ms"] is not None]),
        "rss_mb": stats([r["rss_mb"] for r in ok]),
        "n_get": first["n_get"],
        "n_other_posts": first["n_other_posts"],
        "n_chat_posts": first["n_chat_posts"],
        "turn1_bytes": first["turn1_bytes"],
        "sys_bytes": first["sys_bytes"],
        "tools_bytes": first["tools_bytes"],
        "n_tools": first["n_tools"],
        "tool_out_bytes_sent_back": first["tool_out_bytes_sent_back"],
    }
    if len(ok) != len(runs):
        summary["sample_failure"] = next(r for r in runs if r["rc"] != 0)
    print(json.dumps(summary), flush=True)
    return summary


def main():
    mock = MockServer()
    try:
        run_suite(mock, "bloodbot (default HOME)", "bloodbot", "plain", n=10, clean_home=False)
        run_suite(mock, "bloodbot (clean HOME)", "bloodbot", "plain", n=10, clean_home=True)
        run_suite(mock, "hermes (--safe-mode)", "hermes", "plain", n=5)
        run_suite(mock, "bloodbot (clean HOME)", "bloodbot", "tool_loop", n=10, clean_home=True)
        run_suite(mock, "hermes (--safe-mode)", "hermes", "tool_loop", n=3)
        run_suite(mock, "bloodbot (clean HOME)", "bloodbot", "large_out", n=10, clean_home=True)
        run_suite(mock, "hermes (--safe-mode)", "hermes", "large_out", n=3)
    finally:
        mock.close()


if __name__ == "__main__":
    main()
