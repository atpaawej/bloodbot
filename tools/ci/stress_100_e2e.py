#!/usr/bin/env python3
"""Isolated consecutive-turn PTY reliability proof; Python stdlib only."""
import argparse
import fcntl
import http.server
import json
import math
import os
from pathlib import Path
import pty
import re
import select
import statistics
import subprocess
import termios
import threading
import time
from bloodbot_e2e import sandbox, stop
from terminal_screen import Screen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', default='build/bloodbot')
    parser.add_argument('--turns', type=int, default=100)
    args = parser.parse_args()
    if args.turns < 1:
        parser.error('--turns must be positive')
    errors, latencies, rss = [], [], {}
    completed = 0
    restored = integrity = False
    code = None
    screen = Screen()
    stages = {}
    handler_errors = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *unused):
            pass

        def do_POST(self):
            try:
                assert self.path == '/v1/chat/completions', self.path
                body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                prompt = next(m['content'] for m in reversed(body['messages']) if m['role'] == 'user')
                turn = int(re.fullmatch(r'stress turn (\d+)', prompt).group(1))
                stage = stages.get(turn, 0)
                marker = f'TURN_{turn:03d}_OK'
                msg = {'role': 'assistant', 'content': marker}
                if turn % 10 == 0 and stage < 2:
                    name = ('write', 'read')[stage]
                    arguments = {'path': f'proof-{turn}.txt'}
                    if stage == 0:
                        arguments['content'] = marker + '\n'
                    else:
                        assert any(m['role'] == 'tool' for m in body['messages'])
                    msg = {'role': 'assistant', 'content': None, 'tool_calls': [
                        {'id': f'call_{turn}_{stage}', 'type': 'function', 'function':
                         {'name': name, 'arguments': json.dumps(arguments)}}]}
                elif turn % 10 == 0:
                    assert marker in json.dumps(body['messages'][-1]), 'read result missing marker'
                stages[turn] = stage + 1
                payload = json.dumps({'choices': [{'message': msg, 'finish_reason': 'stop'}]}).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
            except Exception as exc:
                handler_errors.append(repr(exc))
                self.send_error(500, 'stress stand-in failed')

    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sandbox(f'http://127.0.0.1:{server.server_port}/v1') as (env, workspace, state):
            master, slave = pty.openpty()
            original = termios.tcgetattr(slave)
            child = None
            raw = bytearray()

            def session():
                os.setsid()
                fcntl.ioctl(0, termios.TIOCSCTTY, 0)

            def expect(needle, offset=0, deadline=None):
                deadline = deadline or time.monotonic() + 15
                while needle.encode() not in raw[offset:]:
                    if time.monotonic() >= deadline:
                        raise TimeoutError(f'waiting for {needle!r}; tail={bytes(raw[-1500:])!r}')
                    if select.select([master], [], [], .05)[0]:
                        data = os.read(master, 65536)
                        if not data:
                            raise RuntimeError('PTY EOF')
                        raw.extend(data)
                        screen.feed(data)

            try:
                child = subprocess.Popen([str(Path(args.binary).resolve()), '--no-color', '--session', 'stress100'],
                                         env=env, stdin=slave, stdout=slave, stderr=slave, preexec_fn=session)
                print(f'Owned PID: {child.pid}', flush=True)
                expect('\x1b[?2004h')
                expect('❯')
                for turn in range(1, args.turns + 1):
                    start = time.monotonic()
                    offset = len(raw)
                    os.write(master, f'stress turn {turn}\r'.encode())
                    try:
                        expect(f'TURN_{turn:03d}_OK', offset, start + 15)
                        after = offset + raw[offset:].find(f'TURN_{turn:03d}_OK'.encode())
                        expect('\x1b[?2004h', after, start + 15)
                        expect('❯', after, start + 15)
                        if turn % 10 == 0:
                            assert (workspace / f'proof-{turn}.txt').read_text() == f'TURN_{turn:03d}_OK\n'
                            assert stages[turn] == 3, stages
                    except Exception as exc:
                        raise RuntimeError(f'turn {turn}: {exc}') from exc
                    latencies.append((time.monotonic() - start) * 1000)
                    completed = turn
                    if turn in {1, 25, 50, 75, 100, args.turns}:
                        status = Path(f'/proc/{child.pid}/status').read_text()
                        rss[turn] = int(re.search(r'^VmRSS:\s+(\d+)', status, re.M).group(1))
                    if turn % 25 == 0:
                        command, response = ('/status', 'Auth:')
                        offset = len(raw)
                        os.write(master, (command + '\r').encode())
                        expect(response, offset)
                        expect('\x1b[?2004h', offset + raw[offset:].find(response.encode()))
                        expect('❯', offset)
                offset = len(raw)
                os.write(master, b'/quit\r')
                expect('Goodbye.', offset)
                code = child.wait(timeout=5)
                restored = termios.tcgetattr(slave) == original
                records = [json.loads(line) for line in (state / 'sessions/stress100.jsonl').read_text().splitlines()]
                expected = []
                for turn in range(1, args.turns + 1):
                    expected.append(('User', f'stress turn {turn}'))
                    if turn % 10 == 0:
                        expected.extend([('Assistant', None), ('Tool', None)] * 2)
                    expected.append(('Assistant', f'TURN_{turn:03d}_OK'))
                assert len(records) == len(expected), (len(records), len(expected))
                for record, (role, content) in zip(records, expected):
                    assert record['role'] == role, record
                    text = ''
                    for part in record['parts']:
                        # std.Json derives externally tagged variants; tuple
                        # fields use numeric keys, while Tool has named fields.
                        assert len(part) == 1, part
                        if 'Text' in part:
                            value = part['Text']['0']
                        else:
                            assert 'Tool' in part, part
                            value = part['Tool']['output']
                        assert isinstance(value, str), part
                        if text and value:
                            text += '\n'
                        text += value
                    if content is not None:
                        assert text == content, record
                integrity = True
                print(f'JSONL records: {len(records)} / {len(expected)}; exact ordering and unique final markers: PASS')
            except Exception as exc:
                errors.append(str(exc))
            finally:
                if child is not None:
                    stop(child)
                os.close(master)
                os.close(slave)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    print('Metric | Result')
    print(f'Completed turns | {completed}/{args.turns}')
    if latencies:
        ordered = sorted(latencies)
        print(f'Latency ms min / median / p95 / max | {min(latencies):.3f} / {statistics.median(latencies):.3f} / {ordered[math.ceil(.95 * len(ordered))-1]:.3f} / {max(latencies):.3f}')
    for turn, value in rss.items():
        print(f'RSS turn {turn} | {value} kB; delta {value - rss[1]:+d} kB')
    print(f'No alternate screen | {not screen.saw_alt_screen}')
    print(f'Terminal restored | {restored}')
    print(f'Exit code | {code}')
    print(f'JSONL integrity | {integrity}')
    errors.extend(handler_errors)
    if completed != args.turns or screen.saw_alt_screen or not restored or code != 0 or not integrity:
        errors.append('one or more reliability checks failed')
    for error in errors:
        print('FAIL:', error)
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
