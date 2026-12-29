# Providers, Auth, and Web Backends

## Built-In Providers (10)

The first listed model in each provider's curated catalog is its default model. Live models are fetched dynamically and cached in `~/.bloodbot/models-cache.json` for 1 hour (`3600000` ms).

| ID | Name | Base URL | Env Var | Wire Format | Auth Mode | Default Model |
|---|---|---|---|---|---|---|
| `openrouter` | OpenRouter | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | `OpenAiChat` | `ApiKey` | `openai/gpt-4o-mini` |
| `openai` | OpenAI | `https://api.openai.com/v1` | `OPENAI_API_KEY` | `OpenAiChat` | `ApiKey` | `gpt-4o-mini` |
| `openai-codex` | ChatGPT / Codex | `https://chatgpt.com/backend-api/codex` | `OPENAI_CODEX_TOKEN` | `OpenAiResponses` | `OAuth` | `gpt-5-codex` |
| `anthropic` | Anthropic | `https://api.anthropic.com/v1` | `ANTHROPIC_API_KEY` | `Anthropic` | `ApiKey` | `claude-sonnet-4-20250514` |
| `google` | Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | `GEMINI_API_KEY` | `OpenAiChat` | `ApiKey` | `gemini-2.5-flash` |
| `deepseek` | DeepSeek | `https://api.deepseek.com/v1` | `DEEPSEEK_API_KEY` | `OpenAiChat` | `ApiKey` | `deepseek-chat` |
| `groq` | Groq | `https://api.groq.com/openai/v1` | `GROQ_API_KEY` | `OpenAiChat` | `ApiKey` | `llama-3.3-70b-versatile` |
| `xai` | xAI | `https://api.x.ai/v1` | `XAI_API_KEY` | `OpenAiChat` | `ApiKey` | `grok-3` |
| `mistral` | Mistral | `https://api.mistral.ai/v1` | `MISTRAL_API_KEY` | `OpenAiChat` | `ApiKey` | `mistral-small-latest` |
| `ollama` | Ollama | `http://127.0.0.1:11434/v1` | *(none)* | `OpenAiChat` | `None` | `qwen3:8b` |

Notes:
- Provider IDs match case-insensitively; model IDs match case-sensitively.
- `BLOODBOT_API_KEY` overrides the active provider's key when set.
- Credentials are stored in `~/.bloodbot/auth.json` (mode `0600`). Do not put API keys or tokens in `settings.json`.

## ChatGPT / Codex OAuth 2.0 + PKCE Flow

Run `/login openai-codex` in the REPL to authenticate with ChatGPT / Codex:

1. Bloodbot generates a PKCE S256 verifier/challenge pair and random `state` via `python3`.
2. It opens the authorization URL (default `https://auth.openai.com/oauth/authorize`, client ID `app_EMoamEEZ73f0CkXaXp7hrann`, scopes `openid profile email offline_access`) unless `BLOODBOT_NO_BROWSER=1`.
3. A temporary localhost HTTP server waits up to 120 seconds for `/auth/callback` on port `1455` (configurable via `BLOODBOT_CODEX_PORT`).
4. Bloodbot exchanges the authorization code at `https://auth.openai.com/oauth/token` and stores the token entry (`provider_id: "openai-codex"`, `kind: "oauth"`) in `~/.bloodbot/auth.json` (mode `0600`).
5. Tokens refresh automatically when expired or within 5 minutes (`300000` ms) of expiry.

### OAuth Environment Overrides
- `BLOODBOT_CODEX_AUTH_URL` — Custom authorization URL.
- `BLOODBOT_CODEX_TOKEN_URL` — Custom token exchange/refresh URL.
- `BLOODBOT_CODEX_PORT` — Local callback listener port (default: `1455`).
- `BLOODBOT_NO_BROWSER=1` — Do not call `xdg-open`; print URL for manual copy/paste.

### MCP OAuth Flow
HTTP MCP servers with OAuth are authenticated via `bloodbot mcp login <name>` or `/mcp`. Bloodbot checks `/.well-known/oauth-protected-resource` and `/.well-known/oauth-authorization-server`, performs Dynamic Client Registration if `registration_endpoint` is present and `BLOODBOT_MCP_CLIENT_ID` is unset, and stores credentials under `provider_id: "mcp:<name>"` in `auth.json`. Override endpoints/port/client ID with `BLOODBOT_MCP_AUTH_URL`, `BLOODBOT_MCP_TOKEN_URL`, `BLOODBOT_MCP_PORT`, and `BLOODBOT_MCP_CLIENT_ID`.

## Custom Providers (`providers.json`)

Add OpenAI-compatible custom providers in `~/.bloodbot/providers.json` as an array of `CustomProviderSpec` objects:

```json
[
  {
    "id": "my-local",
    "name": "My Local Server",
    "base_url": "http://127.0.0.1:8080/v1",
    "default_model": "my-model"
  }
]
```

Fields:
- `id` — Slug identifier (auto-derived from hostname when slugified, e.g. `api.example.com` -> `example`, `localhost:8080` -> `custom-8080`).
- `name` — Display label.
- `base_url` — OpenAI-compatible endpoint base URL.
- `default_model` — Default model ID when switching to this provider.

## Web Backends (`web.json`)

`web_search` and `web_fetch` support 6 built-in backends. If `search_backend` is empty, Bloodbot auto-selects the first backend with a configured API key in `auth.json` (`provider_id: "web:<id>"`) or environment.

| ID | Name | Env Var | Supports `web_fetch` | Auth Header |
|---|---|---|---|---|
| `exa` | Exa | `EXA_API_KEY` | Yes | `x-api-key` |
| `tinyfish` | TinyFish | `TINYFISH_API_KEY` | Yes | `X-API-Key` |
| `tavily` | Tavily | `TAVILY_API_KEY` | Yes | `Authorization: Bearer` |
| `firecrawl` | Firecrawl | `FIRECRAWL_API_KEY` | Yes | `Authorization: Bearer` |
| `brave` | Brave Search | `BRAVE_API_KEY` | No | `X-Subscription-Token` |
| `searxng` | SearXNG | `SEARXNG_URL` | No | *(none)* |

Configure via `settings.json` (`web.search_backend`, `web.fetch_backend`, `web.searxng_url`) or the legacy `~/.bloodbot/web.json`:

```json
{
  "search_backend": "tavily",
  "fetch_backend": "tavily",
  "searxng_url": ""
}
```
