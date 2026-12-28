---
name: "semgrep"
description: "Run Semgrep static analysis, inspect security findings, and explore rules via Semgrep MCP"
---
# Semgrep MCP

Use the `semgrep` MCP server tools (`mcp__semgrep__*`) to run static analysis, triage security findings, and inspect Semgrep rules.

## Authentication (OAuth)

This plugin uses Semgrep's hosted HTTP MCP endpoint (`https://mcp.semgrep.ai/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login semgrep`
- From the TUI: run `/mcp` and complete OAuth sign-in for `semgrep`

## Common Workflows

1. **Security Scans**: scan modified files or code snippets against relevant language/framework security rules before opening a PR.
2. **Finding Triage**: inspect rule ID, severity, dataflow/taint trace, and exact file/line references to distinguish true positives from false positives.
3. **Rule Lookup**: search for existing Semgrep rules covering a vulnerability class (e.g. SQLi, XSS, SSRF, command injection) or write custom patterns.
4. **Remediation**: propose minimal, idiomatic fixes and re-run the scan to confirm the finding is cleared.

## Safety

- Confirm with the user before marking findings as ignored/false-positive or modifying org-level rule policies.
- Never paste credentials or sensitive source code into external notes when documenting findings.
