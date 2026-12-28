---
name: "supabase"
description: "Manage Supabase Postgres databases, auth, storage, and Edge Functions via Supabase MCP"
---
# Supabase MCP

Use the `supabase` MCP server tools (`mcp__supabase__*`) for Postgres databases, auth, storage, and Edge Functions.

## Authentication (OAuth)

This plugin connects to Supabase's hosted HTTP MCP endpoint (`https://mcp.supabase.com/mcp`) via OAuth — no API key required.

- From the CLI: `bloodbot mcp login supabase`
- From the TUI: run `/mcp` and complete OAuth sign-in for `supabase`

## Common Workflows

1. **Inspect project context**: list projects, branches, tables, and extensions before modifying database state.
2. **Database & migrations**: run read-only SQL to inspect schemas/RLS policies, and apply migrations carefully with clear names.
3. **Edge Functions & logs**: inspect Edge Function deployments, service logs, and database advisors for errors or security gaps.
4. **Auth & Storage checks**: review auth settings, storage buckets, and access policies when debugging client requests.

## Safety

- Confirm with the user before dropping tables, disabling Row Level Security (RLS), deleting storage objects, or deploying breaking Edge Function changes.
- Avoid exposing service-role keys, JWT secrets, or user PII in responses or logs.
