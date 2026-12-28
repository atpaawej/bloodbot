---
name: "huggingface"
description: "Search Hugging Face Hub models, datasets, papers, and Spaces via Hugging Face MCP"
---
# Hugging Face MCP

Use the `huggingface` MCP server tools (`mcp__huggingface__*`) to search and inspect Hugging Face Hub models, datasets, research papers, and Spaces.

## Authentication (OAuth)

This plugin uses Hugging Face's hosted HTTP MCP endpoint (`https://huggingface.co/mcp`) with OAuth.

- From the CLI: `bloodbot mcp login huggingface`
- From the TUI: run `/mcp` and complete OAuth sign-in for `huggingface`

## Common Workflows

1. **Model Discovery**: search models by task, architecture, license, or download count, and read model cards before recommending or downloading weights.
2. **Datasets**: inspect dataset schemas, splits, licenses, and sample rows to confirm suitability for evaluation or fine-tuning.
3. **Papers & Docs**: search recent ML papers and Hub documentation for implementation details and benchmarks.
4. **Spaces**: locate demo Spaces and check their runtime requirements before calling or referencing them.

## Safety

- Verify model/dataset licenses and security notices (e.g. safetensors vs pickle weights) before recommending local execution.
- Confirm with the user before creating, updating, or deleting Hub repositories or running paid compute jobs.
