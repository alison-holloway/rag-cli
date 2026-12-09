# Docs impact review: demo-docs-impact-action

Generated: 2026-12-09 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch.
> Only approved proposals are applied, on a new branch.

## Product files changed

- `frontend/src/components/SettingsPanel.jsx`

## Summary

User-visible change: frontend/src/components/SettingsPanel.jsx renames the web UI settings label "LLM Provider" to "AI Provider". No behaviour, options or defaults changed.

Proposed updates (high confidence, label rename only):
- docs/USER_GUIDE.md, "Web UI Interface > Configuration Panel": the "**LLM Provider:**" heading becomes "**AI Provider:**".
- README.md, "Web UI > Settings Panel": the "**LLM Provider:**" heading becomes "**AI Provider:**".

Considered but not changed:
- README.md CLI Reference (`-l, --llm`: "LLM provider"), the query examples ("Use a different LLM provider") and the `stats` output ("LLM provider ollama"): these describe the CLI, which this PR doesn't change.
- README.md "Configuration > Environment Variables" (`DEFAULT_LLM_PROVIDER`) and USER_GUIDE "CLI Interface > Configuration Options" (`llm.default_provider`, which already says "AI provider"): setting names are unchanged.
- frontend/README.md, desktop/README.md and docs/SECURITY.md: they don't mention the label.

---

## Proposal 1: user-guide · Web UI Interface > Configuration Panel

- Doc: user-guide
- Section: Web UI Interface > Configuration Panel
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: frontend/src/components/SettingsPanel.jsx renames the settings label "LLM Provider" to "AI Provider", so the guide should use the label users now see.

### Current text

~~~~markdown
### Configuration Panel

Click the **Settings** button in the header to adjust query parameters:

[Screenshot: Settings panel]

**LLM Provider:**
- **Ollama** (default) - Free, runs locally on your computer
- **Claude** - Requires an Anthropic API key (set `ANTHROPIC_API_KEY` in `.env` file; get a key from https://console.anthropic.com)

**Context Chunks (top_k):**
- Slider from 1 to 20
- Higher values = more context for answers, but slower
- Default: 5 (set by `TOP_K_RESULTS` in your `.env` file)

**Temperature:**
- Slider from 0.0 to 1.0
- Lower = more focused, factual answers
- Higher = more creative, varied answers
- Default: 0.3 (set by `LLM_TEMPERATURE` in your `.env` file)

Settings persist across page refreshes and app restarts, and are shown as badges below the sliders.
~~~~

### Proposed text

~~~~markdown
### Configuration Panel

Click the **Settings** button in the header to adjust query parameters:

[Screenshot: Settings panel]

**AI Provider:**
- **Ollama** (default) - Free, runs locally on your computer
- **Claude** - Requires an Anthropic API key (set `ANTHROPIC_API_KEY` in `.env` file; get a key from https://console.anthropic.com)

**Context Chunks (top_k):**
- Slider from 1 to 20
- Higher values = more context for answers, but slower
- Default: 5 (set by `TOP_K_RESULTS` in your `.env` file)

**Temperature:**
- Slider from 0.0 to 1.0
- Lower = more focused, factual answers
- Higher = more creative, varied answers
- Default: 0.3 (set by `LLM_TEMPERATURE` in your `.env` file)

Settings persist across page refreshes and app restarts, and are shown as badges below the sliders.
~~~~

---

## Proposal 2: readme · Web UI > Settings Panel

- Doc: readme
- Section: Web UI > Settings Panel
- File: README.md
- Decision: approved
- Confidence: high
- Reason: frontend/src/components/SettingsPanel.jsx renames the settings label "LLM Provider" to "AI Provider", so the README's Settings Panel description should match the UI.

### Current text

~~~~markdown
### Settings Panel

Click the **Settings** button in the header to configure query parameters:

**LLM Provider:**
- **Ollama** (default) - Free, runs locally on your machine
- **Claude** - Requires `ANTHROPIC_API_KEY` environment variable

**Context Chunks (top_k):**
- Controls how many document chunks are retrieved for context
- Range: 1-20 (default: 5)
- Higher values provide more context but may slow responses

**Temperature:**
- Controls response creativity/randomness
- Range: 0.0-1.0 (default: 0.3, set by `LLM_TEMPERATURE` in `.env`)
- Lower = more focused and deterministic
- Higher = more creative and varied

Settings are displayed as badges in the panel footer and persist across page refreshes.
~~~~

### Proposed text

~~~~markdown
### Settings Panel

Click the **Settings** button in the header to configure query parameters:

**AI Provider:**
- **Ollama** (default) - Free, runs locally on your machine
- **Claude** - Requires `ANTHROPIC_API_KEY` environment variable

**Context Chunks (top_k):**
- Controls how many document chunks are retrieved for context
- Range: 1-20 (default: 5)
- Higher values provide more context but may slow responses

**Temperature:**
- Controls response creativity/randomness
- Range: 0.0-1.0 (default: 0.3, set by `LLM_TEMPERATURE` in `.env`)
- Lower = more focused and deterministic
- Higher = more creative and varied

Settings are displayed as badges in the panel footer and persist across page refreshes.
~~~~
