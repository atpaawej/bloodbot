---
name: "circleci"
description: "Inspect CircleCI pipelines, workflows, flaky tests, and build logs via CircleCI MCP"
---
# CircleCI MCP

Use the `circleci` MCP server tools (`mcp__circleci__*`) for pipelines, workflows, flaky tests, and build logs.

## Authentication (OAuth)

This plugin connects to CircleCI's hosted HTTP MCP endpoint (`https://mcp.circleci.com/v1/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login circleci`
- From the TUI: run `/mcp` and complete OAuth sign-in for `circleci`

## Common Workflows

1. **Pipeline & workflow lookup**: find recent pipelines by project slug, branch, or PR to isolate failing jobs.
2. **Failure triage**: fetch job step logs and test metadata to distinguish code regressions from infra flakes.
3. **Flaky test analysis**: identify flaky test suites and failure rates before proposing reruns or fixes.
4. **Config validation**: verify `.circleci/config.yml` changes against observed job failures and resource classes.

## Safety

- Confirm with the user before triggering production deploy pipelines, canceling active release workflows, or modifying contexts/secrets.
- Never print CircleCI tokens or secret environment variables in logs.
