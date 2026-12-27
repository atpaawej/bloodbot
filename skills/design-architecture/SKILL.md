---
name: "design-architecture"
description: "Design a clean system architecture by dispatching a read-only subagent to study proven production systems first, then propose a minimal design. Use when designing an architecture, requesting fresh/no-context subagent review, or comparing against production patterns."
---

# Design Architecture

Produce a grounded, minimal architecture by isolating design work inside a **fresh read-only subagent** that studies *proven* production systems before proposing a design for this codebase.

## Steps

1. **Frame the brief.**
   State the raw problem, hard constraints, and deliverables. Choose the context mode:
   - **Fresh (default when the user says no context or wants unbiased eyes):** pass only the problem statement, hard constraints, and repo path. Withhold prior chat proposals, opinions, and sketches.
   - **Contextual (when the user explicitly supplies context):** include only the facts, files, or constraints the user asked to pass.
   - *Done when:* every requirement and constraint is captured in a self-contained brief with zero unrequested bias.

2. **Dispatch one read-only subagent.**
   Send the brief with instructions to:
   - **Research proven systems first:** identify at least two production systems that solve this problem well and extract the concrete mechanisms, invariants, and failure modes they handle.
   - **Inspect only what the problem needs:** read relevant repository files when the problem targets a repo; leave every file untouched.
   - **Design the minimal solution:** propose exact file/module layout, public interfaces, data flow, upgrade/migration/failure behavior, and a short alternatives tradeoff table.
   - **End with ordered slices:** list the smallest independently verifiable steps to build it.
   - *Done when:* the subagent returns a design grounded in named production precedents with every constraint explicitly addressed and zero files modified.

3. **Present cleanly.**
   Verify the design answers every stated constraint and keeps the repo clean. Present the subagent's architecture verbatim in structure (tightening only formatting), flagging any open decision that requires the user's call.
   - *Done when:* the user has a complete, build-ready design and clear go/no-go decision points.
