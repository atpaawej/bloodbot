---
name: "snyk"
description: "Scan dependencies, code, and containers for vulnerabilities via Snyk MCP"
---
# Snyk MCP

Use the `snyk` MCP server tools (`mcp__snyk__*`) to scan project dependencies, source code (SAST), IaC, and container images for security vulnerabilities.

## Setup & Authentication (env / CLI)

This plugin runs Snyk locally over stdio via `npx -y snyk@latest mcp -t stdio`.

- Install Node.js (`npx`) on your `PATH`.
- Authenticate with Snyk by setting `SNYK_TOKEN` in your environment (or running `snyk auth` beforehand).
- Verify the server in the TUI with `/mcp`.

## Common Workflows

1. **Dependency Scanning (SCA)**: scan manifests and lockfiles to list CVEs, severity, exploitability, and fixed package versions.
2. **Code Scanning (SAST)**: run static security analysis on local source directories and review dataflow paths and line references.
3. **IaC & Container Checks**: inspect Terraform, Kubernetes, or Dockerfile configurations for misconfigurations and base-image CVEs.
4. **Remediation**: upgrade vulnerable dependencies to the minimum patched version and re-scan to confirm resolution.

## Safety

- Confirm with the user before upgrading major dependency versions, modifying lockfiles, or ignoring vulnerabilities.
- Never commit or log `SNYK_TOKEN` or other credentials.
