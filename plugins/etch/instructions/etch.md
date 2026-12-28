Etch is this project's persistent memory, shared between agents (`~/.etch/etch.db`).

- Search memory with `etch_search` before debugging, changing architecture, or making a choice that may have prior context.
- Save unasked any settled decision (`decision`), user preference (`preference`), or non-obvious fix (`fix`) using `etch_save`. The `title` should state the current value clearly; put the reason in `body`.
- Use `replaces` with the outdated memory's `id` when a decision or preference changes so history stays intact.
- Use `etch_context` with no `id` to view the newest memories, or with an `id` to read the full memory and its history.
- Do not save what code or git already shows, one-off requests, guesses, or secrets.
