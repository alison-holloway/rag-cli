# Docs impact review: security-ci-docs

Generated: 2026-12-09 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch, or
> `docs-impact-apply <this file>` for a review downloaded from a PR check.
> Only approved proposals are applied, on a new branch from `main`.

## Product files changed

- `.github/workflows/docs-impact.yml`

## Summary

**Change:** not a product code change. The new docs-impact GitHub Action (`.github/workflows/docs-impact.yml`, added in #12) is the repo's first CI job that uses an Anthropic API key, stored as the `ANTHROPIC_API_KEY` repository secret. This review was started by hand, using the same MCP tools, rather than from a product diff.

**Proposed (1):**
- security · Safe Testing with API Keys > CI/CD Environments (high): keeps the three existing bullets, and adds how this repo's CI key is stored, a dedicated key with a spending limit, how to replace it if it leaks (linking Immediate Steps), why fork PRs are skipped, and the job's limited permissions.

**Considered, not changed:**
- Security Audit Summary > Verified Safe: records what the original audit checked, so a CI row would read as if the audit had covered it.
- API Key Handling > Setting Up Your API Key and Never Do This: about local `.env` use and code practices, both still accurate.
- If You Accidentally Commit a Key: still accurate; the new text links to its Immediate Steps.
- Changelog: optional. Left out, consistent with the earlier review where a changelog entry was rejected.

---

## Proposal 1: security · Safe Testing with API Keys > CI/CD Environments

- Doc: security
- Section: Safe Testing with API Keys > CI/CD Environments
- File: docs/SECURITY.md
- Decision: approved
- Confidence: high
- Reason: .github/workflows/docs-impact.yml adds a CI job that uses the ANTHROPIC_API_KEY repository secret; this section gives only generic CI advice and doesn't describe how this repo's key is stored, scoped or revoked.

### Current text

~~~~markdown
### CI/CD Environments

- Use GitHub Secrets or equivalent
- Never echo or print secrets in logs
- Set `ANTHROPIC_API_KEY` as a secret environment variable
~~~~

### Proposed text

~~~~markdown
### CI/CD Environments

- Use GitHub Secrets or equivalent
- Never echo or print secrets in logs
- Set `ANTHROPIC_API_KEY` as a secret environment variable

**The docs-impact workflow** (`.github/workflows/docs-impact.yml`) is the one CI job that uses an Anthropic API key:

- The key is stored as the `ANTHROPIC_API_KEY` repository secret, never in the repo or in `.env`. Set it from your own terminal with `gh secret set ANTHROPIC_API_KEY` (the value isn't echoed); `gh secret list` shows only its name.
- Use a separate key just for this workflow (for example `rag-cli-docs-impact-ci`) with a spending limit, so it can be revoked on its own. If it leaks, follow [Immediate Steps](#immediate-steps), then set the new key with `gh secret set`.
- Pull requests from forks are skipped, because GitHub doesn't give them repository secrets.
- The job has the least access it needs: it can read the code and comment on the pull request (`contents: read`, `pull-requests: write`). Claude can't edit files, commit or push, and a separate script, not Claude, posts the comment.
~~~~
