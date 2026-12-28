---
name: "sonarqube"
description: "Inspect SonarQube Cloud code quality, security hotspots, and test coverage via SonarQube MCP"
---
# SonarQube Cloud MCP

Use the `sonarqube` MCP server tools (`mcp__sonarqube__*`) to review code quality issues, quality gates, security hotspots, and test coverage in SonarQube Cloud.

## Authentication (OAuth)

This plugin uses SonarQube Cloud's hosted HTTP MCP endpoint (`https://api.sonarcloud.io/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login sonarqube`
- From the TUI: run `/mcp` and complete OAuth sign-in for `sonarqube`

## Common Workflows

1. **Quality Gates**: check project or pull request quality gate status and identify failing conditions (coverage, duplication, new issues).
2. **Issue Triage**: list bugs, code smells, and vulnerabilities by severity, rule, or file path.
3. **Security Hotspots**: inspect flagged hotspots with surrounding code context to determine whether they are safe or need remediation.
4. **Coverage & Debt**: identify untested files or modules contributing to high technical debt before refactoring.

## Safety

- Confirm with the user before changing issue/hotspot statuses, waiving quality gates, or modifying project settings.
- Never paste secrets or credentials discovered during review into external comments.
