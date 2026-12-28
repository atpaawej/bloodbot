---
name: "gitlab"
description: "Manage GitLab issues, merge requests, repositories, and pipelines via GitLab MCP"
---
# GitLab MCP

Use the `gitlab` MCP server tools (`mcp__gitlab__*`) for issues, merge requests, repositories, and CI pipelines.

## Setup & Environment Variables

This plugin runs `@modelcontextprotocol/server-gitlab` locally over stdio via `npx`. Configure credentials in your environment before connecting:

- `GITLAB_PERSONAL_ACCESS_TOKEN` — GitLab personal access token with the minimal scopes you need (e.g., `api` or `read_api`)
- `GITLAB_API_URL` — optional API base URL for self-managed instances (defaults to `https://gitlab.com/api/v4`)

## Common Workflows

1. **Issues & MRs**: search, read, and summarize issues, merge requests, discussions, and diffs by project path.
2. **Code & commits**: inspect repository files, branches, and commit history before drafting changes or reviews.
3. **Create & update**: include clear descriptions, labels, and links to related issues when opening or updating MRs.
4. **Pipeline context**: check CI pipeline statuses and link exact MR/issue references in summaries.

## Safety

- Confirm with the user before merging MRs, force-pushing/deleting branches, closing issues in bulk, or modifying protected settings.
- Never print `GITLAB_PERSONAL_ACCESS_TOKEN` or other secrets in responses or logs.
