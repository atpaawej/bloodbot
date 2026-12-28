---
name: etch-memory
description: Use Etch local persistent memory to search prior decisions, fixes, and preferences, save durable updates, and inspect history.
---

# Etch Memory

Etch stores project-scoped memories locally in `~/.etch/etch.db` with BM25 and local semantic search (meaning model at `~/.etch/model/meaning.bin`).

## Setup

Install the `etch` binary first (requires `etch` on `PATH`):

```sh
curl -fsSL https://raw.githubusercontent.com/francogalfre/etch/main/install.sh | sh
```

Then install this plugin in `bloodbot`:

```sh
bloodbot plugins install etch
```

## MCP Tools

- `etch_search(query, limit?)`: Search current memories by words and meaning. Call before debugging or choosing an approach.
- `etch_save(title, body?, kind?, replaces?, id?)`: Save a memory (`kind`: `"goal"`, `"fix"`, `"preference"`, or `"decision"`). State the current value in `title` and the reason in `body`. Pass `replaces: <id>` when updating a previous decision so the old entry stays in history.
- `etch_context(id?)`: Without `id`, lists the newest memories. With `id`, returns the full memory and its history.

## Guardrails

- Do not save secrets, tokens, passwords, guesses, one-off requests, or facts obvious from git/code.
- To check local health, run `etch doctor`.
