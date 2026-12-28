---
name: "figma"
description: "Inspect Figma designs, frames, design tokens, and assets via Figma MCP"
---
# Figma MCP

Use the `figma` MCP server tools (`mcp__figma__*`) to inspect Figma files, frames, components, design tokens, and exportable assets.

## Authentication (OAuth)

This plugin uses Figma's hosted HTTP MCP endpoint (`https://mcp.figma.com/mcp`) with OAuth — no API key required.

- From the CLI: `bloodbot mcp login figma`
- From the TUI: run `/mcp` and complete OAuth sign-in for `figma`

## Common Workflows

1. **Design Inspection**: fetch file/frame metadata and node hierarchies from a Figma URL or node ID before writing UI code.
2. **Tokens & Variables**: read color, typography, spacing, and radius tokens so implementations match the design system.
3. **Components & Variants**: inspect component properties, states, and auto-layout constraints to preserve responsive behavior.
4. **Assets**: retrieve icon/image references or exported assets for direct integration into the codebase.

## Safety

- Confirm the target Figma file, page, and node ID when referencing designs in multi-page files.
- Keep design-to-code changes scoped to the requested component or screen; do not overwrite existing project tokens without confirmation.
