---
name: "buildkite"
description: "Inspect Buildkite builds, pipelines, jobs, and annotations via Buildkite MCP"
---
# Buildkite MCP

Use the `buildkite` MCP server tools (`mcp__buildkite__*`) for builds, pipelines, jobs, and build annotations.

## Authentication (OAuth)

This plugin connects to Buildkite's hosted HTTP MCP endpoint (`https://mcp.buildkite.com/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login buildkite`
- From the TUI: run `/mcp` and complete OAuth sign-in for `buildkite`

## Common Workflows

1. **Pipeline & build status**: list pipelines and recent builds by branch, commit, or state to locate failures quickly.
2. **Job log inspection**: read failing job logs and build annotations to pinpoint exact error output.
3. **Unblock & retry context**: check blocked steps and dependencies before recommending retries or manual unblocks.
4. **CI diagnostics**: summarize root causes with exact pipeline, build number, and job links.

## Safety

- Confirm with the user before triggering release builds, unblocking production deploy steps, or canceling active builds.
- Never echo secrets, agent tokens, or credentials appearing in build logs.
