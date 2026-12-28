# Track A Benchmark: bloodbot vs Hermes Agent

- **Date:** 2026-12-28
- **Method:** Deterministic local OpenAI-compatible HTTP stand-in (zero API cost).
- **Script:** [track_a_vs_hermes.py](track_a_vs_hermes.py)
- **bloodbot:** `build/bloodbot` (2.3 MB native binary)
- **hermes:** `/home/aawej/.local/bin/hermes` (`v0.23.6`, Python 3.14.9, run with `--safe-mode --provider custom --base-url ... --api-key ... -Q -q`)

## Results

| Metric | bloodbot (clean `HOME`) | bloodbot (default `HOME`) | hermes (`--safe-mode`) |
| --- | ---: | ---: | ---: |
| **Disk footprint** | **2.3 MB** | 2.3 MB | 2.3 GB (~1,000× larger) |
| **1-turn plain wall-clock** (median / p95) | **24.4 / 28.0 ms** (n=10) | 30.6 / 52.2 ms (n=10) | 11,919.2 / 12,241.1 ms (n=5) |
| **Cold start → 1st chat POST** (median) | **22.5 ms** | 27.8 ms | 10,289.4 ms (~457× slower) |
| **5-step tool loop wall-clock** (median / p95) | **63.5 / 324.8 ms** (n=10) | — | 13,768.5 / 14,562.4 ms (n=3) |
| **5-step post-cold-start loop time** (`wall − cold`) | **~41.0 ms** | — | ~4,700.7 ms (~115× slower) |
| **40 KB shell output wall-clock** (median / p95) | **51.2 / 55.2 ms** (n=10) | — | 11,489.2 / 11,615.0 ms (n=3) |
| **Peak RSS** (`wait4` `ru_maxrss`, median) | **22.6 MB** | 22.6 MB | 70.2 MB (~3.1× higher) |
| **Pre-flight HTTP calls before turn 1** | **0 GET, 0 probe POST** | 0 GET, 0 probe POST | 5–6 GET, 1 probe POST |
| **Turn-1 request JSON size** | **8,288 B** | **95,412 B** | 13,441 B |
| **System prompt bytes** | 4,044 B | **91,558 B** | 3,861 B |
| **Tool schema bytes (tool count)** | **4,466 B** (14 tools) | 4,466 B (14 tools) | 9,771 B (8 tools) |
| **40 KB stdout sent back on turn 2** | 32,838 B (truncated at 32 KB limit) | — | 368 B (content not inspected) |

All runs exited `0` (`10/10` per bloodbot suite, `5/5` / `3/3` / `3/3` for Hermes).

## Key Takeaways

1. **Runtime speed:** `bloodbot` is **~450× faster** on cold start (`22.5 ms` vs `10.3 s`) and **~115× faster** during the tool loop after startup (`~41 ms` vs `~4.7 s`). Zero pre-flight `/models` or probe requests.
2. **Footprint:** **1,000× smaller** on disk (`2.3 MB` vs `2.3 GB`) and **~3.1× lower** peak RSS (`22.6 MB` vs `70.2 MB`).
3. **Tool schemas:** `bloodbot`'s 14 tool schemas take **4,466 B** vs **9,771 B** for Hermes's 8 tools (~2.2× tighter).
4. **Actionable finding in `bloodbot`:** With default `HOME`, turn-1 payload balloons from **8.3 KB → 95.4 KB** (`91.6 KB` system prompt) due to injecting the entire `~/.agents/skills/` index on every run.
5. **Caveat on Hermes `368 B`:** The raw tool-output JSON body from Hermes on the 40 KB shell test was not inspected, so whether it spilled to a file or wrapped/truncated differently is unconfirmed.

## Reproduce

```sh
python3 tools/bench/track_a_vs_hermes.py
```

## Raw JSON Output

```json
{"label": "bloodbot (default HOME)", "agent": "bloodbot", "scenario": "plain", "passed": "10/10", "wall_ms": {"n": 10, "min": 29.3, "median": 30.6, "p95": 52.2, "max": 52.2}, "cold_ms": {"n": 10, "min": 26.7, "median": 27.8, "p95": 49.3, "max": 49.3}, "rss_mb": {"n": 10, "min": 21.6, "median": 22.6, "p95": 22.6, "max": 22.6}, "n_get": 0, "n_other_posts": 0, "n_chat_posts": 1, "turn1_bytes": 95412, "sys_bytes": 91558, "tools_bytes": 4466, "n_tools": 14, "tool_out_bytes_sent_back": null}
{"label": "bloodbot (clean HOME)", "agent": "bloodbot", "scenario": "plain", "passed": "10/10", "wall_ms": {"n": 10, "min": 23.9, "median": 24.4, "p95": 28.0, "max": 28.0}, "cold_ms": {"n": 10, "min": 22.0, "median": 22.5, "p95": 25.8, "max": 25.8}, "rss_mb": {"n": 10, "min": 22.6, "median": 22.6, "p95": 22.6, "max": 22.6}, "n_get": 0, "n_other_posts": 0, "n_chat_posts": 1, "turn1_bytes": 8288, "sys_bytes": 4044, "tools_bytes": 4466, "n_tools": 14, "tool_out_bytes_sent_back": null}
{"label": "hermes (--safe-mode)", "agent": "hermes", "scenario": "plain", "passed": "5/5", "wall_ms": {"n": 5, "min": 10288.5, "median": 11919.2, "p95": 12241.1, "max": 12241.1}, "cold_ms": {"n": 5, "min": 8774.1, "median": 10289.4, "p95": 10671.1, "max": 10671.1}, "rss_mb": {"n": 5, "min": 69.9, "median": 70.2, "p95": 70.4, "max": 70.4}, "n_get": 6, "n_other_posts": 1, "n_chat_posts": 1, "turn1_bytes": 13441, "sys_bytes": 3861, "tools_bytes": 9771, "n_tools": 8, "tool_out_bytes_sent_back": null}
{"label": "bloodbot (clean HOME)", "agent": "bloodbot", "scenario": "tool_loop", "passed": "10/10", "wall_ms": {"n": 10, "min": 60.9, "median": 63.5, "p95": 324.8, "max": 324.8}, "cold_ms": {"n": 10, "min": 21.7, "median": 22.5, "p95": 24.3, "max": 24.3}, "rss_mb": {"n": 10, "min": 22.6, "median": 22.6, "p95": 22.6, "max": 22.6}, "n_get": 0, "n_other_posts": 0, "n_chat_posts": 5, "turn1_bytes": 8288, "sys_bytes": 4044, "tools_bytes": 4466, "n_tools": 14, "tool_out_bytes_sent_back": 37}
{"label": "hermes (--safe-mode)", "agent": "hermes", "scenario": "tool_loop", "passed": "3/3", "wall_ms": {"n": 3, "min": 13054.4, "median": 13768.5, "p95": 14562.4, "max": 14562.4}, "cold_ms": {"n": 3, "min": 8747.6, "median": 9067.8, "p95": 9800.6, "max": 9800.6}, "rss_mb": {"n": 3, "min": 70.0, "median": 70.1, "p95": 70.2, "max": 70.2}, "n_get": 5, "n_other_posts": 1, "n_chat_posts": 5, "turn1_bytes": 13441, "sys_bytes": 3861, "tools_bytes": 9771, "n_tools": 8, "tool_out_bytes_sent_back": 234}
{"label": "bloodbot (clean HOME)", "agent": "bloodbot", "scenario": "large_out", "passed": "10/10", "wall_ms": {"n": 10, "min": 50.0, "median": 51.2, "p95": 55.2, "max": 55.2}, "cold_ms": {"n": 10, "min": 21.7, "median": 22.9, "p95": 24.8, "max": 24.8}, "rss_mb": {"n": 10, "min": 22.6, "median": 22.6, "p95": 22.6, "max": 22.6}, "n_get": 0, "n_other_posts": 0, "n_chat_posts": 2, "turn1_bytes": 8288, "sys_bytes": 4044, "tools_bytes": 4466, "n_tools": 14, "tool_out_bytes_sent_back": 32838}
{"label": "hermes (--safe-mode)", "agent": "hermes", "scenario": "large_out", "passed": "3/3", "wall_ms": {"n": 3, "min": 11482.4, "median": 11489.2, "p95": 11615.0, "max": 11615.0}, "cold_ms": {"n": 3, "min": 8997.8, "median": 9206.2, "p95": 9236.2, "max": 9236.2}, "rss_mb": {"n": 3, "min": 70.0, "median": 70.2, "p95": 70.4, "max": 70.4}, "n_get": 5, "n_other_posts": 1, "n_chat_posts": 2, "turn1_bytes": 13441, "sys_bytes": 3861, "tools_bytes": 9771, "n_tools": 8, "tool_out_bytes_sent_back": 368}
```
