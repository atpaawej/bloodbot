---
name: "sanity"
description: "Query and manage Sanity content schemas, GROQ queries, and documents via Sanity MCP"
---
# Sanity MCP

Use the `sanity` MCP server tools (`mcp__sanity__*`) to inspect Sanity datasets, schemas, run GROQ queries, and manage documents.

## Authentication (OAuth)

This plugin uses Sanity's hosted HTTP MCP endpoint (`https://mcp.sanity.io`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login sanity`
- From the TUI: run `/mcp` and complete OAuth sign-in for `sanity`

## Common Workflows

1. **Schema Inspection**: review document types, fields, references, and validation rules before drafting queries or mutations.
2. **GROQ Queries**: run targeted read-only GROQ queries with projections and limits to avoid pulling oversized payloads.
3. **Document Editing**: create or update draft documents (`drafts.*`) and validate reference integrity before publishing.
4. **Release & Publishing**: summarize changed fields and affected documents before moving drafts to published.

## Safety

- Confirm with the user before publishing drafts to a production dataset, deleting documents, or modifying dataset schemas.
- Always verify the target project ID and dataset name before running mutations.
