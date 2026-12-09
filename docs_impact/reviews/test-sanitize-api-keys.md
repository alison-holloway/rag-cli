# Docs impact review: test-sanitize-api-keys

Generated: 2026-12-09 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch.
> Only approved proposals are applied, on a new branch.

## Product files changed

- `backend/api/routes.py`

## Summary

User-visible change: backend/api/routes.py extends `sanitize_error` so REST API error responses now replace Anthropic API keys (`sk-ant-...`) with `[REDACTED API KEY]`, in addition to stripping absolute file paths. API clients will see the redaction marker if an upstream error echoes a key.

Proposed updates (all in docs/SECURITY.md):
1. Error Message Security (high): it only described path removal. The proposal adds key redaction with a before/after example and a bullet under "This prevents".
2. Security Audit Summary > Verified Safe (medium): adds a row "API key in error messages" alongside the other API key protections.
3. Changelog (low): adds a 2026-12-09 entry for the change. This is optional, since the existing entries record the audit and not every change.

Considered but not changed:
- Security Audit Summary > Fixed Issues: it records issues the audit found, and this change wasn't one of them.
- API Key Handling > Never Do This, and the Safe Testing / Setting Up Your API Key sections: they only mention `sk-ant-` as placeholder values and are still accurate.
- docs/USER_GUIDE.md, README.md, frontend/README.md, desktop/README.md: grep found no mention of error sanitization. The README's REST API section lists endpoints and their behaviour, not error formatting, so developers see no change in commands, endpoints or configuration.

---

## Proposal 1: security · Error Message Security

- Doc: security
- Section: Error Message Security
- File: docs/SECURITY.md
- Decision: approved
- Confidence: high
- Reason: backend/api/routes.py now makes sanitize_error replace Anthropic API keys (sk-ant-...) with "[REDACTED API KEY]" in API error messages, but this section only describes path removal.

### Current text

~~~~markdown
## Error Message Security

API error responses are sanitized to remove sensitive paths:

```python
# Before: "File not found: /Users/alison/project/data/secret.pdf"
# After:  "File not found: secret.pdf"
```

This prevents:
- Exposure of filesystem structure
- Leaking of usernames from paths
- Revealing internal project organization

---
~~~~

### Proposed text

~~~~markdown
## Error Message Security

API error responses are sanitized to remove sensitive paths and redact API keys:

```python
# Before: "File not found: /Users/alison/project/data/secret.pdf"
# After:  "File not found: secret.pdf"

# Before: "Authentication failed for key sk-ant-abc123..."
# After:  "Authentication failed for key [REDACTED API KEY]"
```

This prevents:
- Exposure of filesystem structure
- Leaking of usernames from paths
- Revealing internal project organization
- Leaking an Anthropic API key if an upstream error echoes it back

---
~~~~

---

## Proposal 2: security · Security Audit Summary > Verified Safe

- Doc: security
- Section: Security Audit Summary > Verified Safe
- File: docs/SECURITY.md
- Decision: approved
- Confidence: medium
- Reason: backend/api/routes.py adds API key redaction to error sanitization, a new safeguard the audit's list of API key protections doesn't mention.

### Current text

~~~~markdown
### Verified Safe

| Area | Status | Notes |
|------|--------|-------|
| API key storage | SAFE | Only read from environment variables via Pydantic |
| API key logging | SAFE | Never logged or printed |
| API key serialization | SAFE | Not included in `/api/config` response |
| Anthropic SDK usage | SAFE | Key passed directly to `anthropic.Anthropic()` |
| .gitignore coverage | SAFE | Covers `.env`, `.env.*`, credentials |
| .env.example | SAFE | Only placeholders, no real keys |
| Git history | SAFE | No credential files ever committed |
| Frontend | SAFE | No API keys handled client-side |
~~~~

### Proposed text

~~~~markdown
### Verified Safe

| Area | Status | Notes |
|------|--------|-------|
| API key storage | SAFE | Only read from environment variables via Pydantic |
| API key logging | SAFE | Never logged or printed |
| API key serialization | SAFE | Not included in `/api/config` response |
| API key in error messages | SAFE | Redacted from API error responses as `[REDACTED API KEY]` |
| Anthropic SDK usage | SAFE | Key passed directly to `anthropic.Anthropic()` |
| .gitignore coverage | SAFE | Covers `.env`, `.env.*`, credentials |
| .env.example | SAFE | Only placeholders, no real keys |
| Git history | SAFE | No credential files ever committed |
| Frontend | SAFE | No API keys handled client-side |
~~~~

---

## Proposal 3: security · Changelog

- Doc: security
- Section: Changelog
- File: docs/SECURITY.md
- Decision: rejected
- Confidence: low
- Reason: backend/api/routes.py extends sanitize_error to redact Anthropic API keys (commit 71aac8b, 2026-12-09), a security change the changelog would normally record.

### Current text

~~~~markdown
## Changelog

| Date | Change |
|------|--------|
| 2026-02-07 | Initial security audit completed |
| 2026-02-07 | Added error sanitization for API responses |
~~~~

### Proposed text

~~~~markdown
## Changelog

| Date | Change |
|------|--------|
| 2026-02-07 | Initial security audit completed |
| 2026-02-07 | Added error sanitization for API responses |
| 2026-12-09 | Error sanitization now redacts Anthropic API keys |
~~~~
