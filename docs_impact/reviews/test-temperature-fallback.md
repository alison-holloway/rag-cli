# Docs impact review: test-temperature-fallback

Generated: 2026-12-09 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch.
> Only approved proposals are applied, on a new branch.

## Product files changed

- `frontend/src/components/ChatInterface.jsx`

## Summary

No documentation updates needed: the docs already describe the new behaviour.

User-visible change: frontend/src/components/ChatInterface.jsx changes the Web UI's fallback temperature (SETTINGS_DEFAULTS.temperature) from 0.7 to 0.3. The Web UI now uses 0.3 when it has neither saved settings nor a value from the backend, which matches the backend default (LLM_TEMPERATURE=0.3).

Sections checked and left unchanged:
- user-guide "Web UI Interface > Configuration Panel": already says "Default: 0.3 (set by `LLM_TEMPERATURE` in your `.env` file)".
- readme "Web UI > Settings Panel": already says "default: 0.3, set by `LLM_TEMPERATURE` in `.env`".
- readme "Configuration > Environment Variables" and the GET /api/config example: already show 0.3.
- readme "Example: Query the Knowledge Base": its `"temperature": 0.7` sits in the "Query with custom settings (override defaults)" example. It's a deliberate override, not a default, so it's still correct.
- user-guide "CLI Interface > Configuration Options": the `llm.temperature` default is already `0.3`.

A grep for "0.7", "0.3" and "temperature" across all review/check docs (USER_GUIDE.md, SECURITY.md, README.md, frontend/README.md, desktop/README.md) turned up no other passing mentions of the old default.
