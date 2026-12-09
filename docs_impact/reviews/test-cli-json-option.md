# Docs impact review: test-cli-json-option

Generated: 2026-12-09 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected`, then run
> `python -m docs_impact.workflow.apply_updates <this file>`.
> Only approved proposals are applied, on a new branch.

## Product files changed

- `src/cli.py`

## Summary

**User-visible change:** `rag-cli query` has a new `--json` flag (src/cli.py) that prints the question, answer and sources as a JSON object, with sources omitted when `--no-sources` is also given. The status lines and spinner are hidden in JSON mode; that's part of the same feature.

**Proposed (1):**
- user-guide · CLI Interface > Querying Documents — add a `--json` example and one sentence on the output fields. This section gives an example for every `query` option. Confidence: high.

**Considered, not changed:**
- user-guide · Quick Reference Card > CLI Commands — lists commands, not their options; still accurate.
- user-guide · Examples > CLI Example: Complete Workflow — a walkthrough, not an option reference; still accurate.
- security · Safe Testing with API Keys > Local Development — uses `rag-cli query` only to test an API key; unaffected.

No SECURITY.md updates needed.

---

## Proposal 1: user-guide · CLI Interface > Querying Documents

- Doc: user-guide
- Section: CLI Interface > Querying Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: src/cli.py adds a --json flag to `rag-cli query` that prints the question, answer and sources as JSON; this section gives an example for every query option, so the new one is missing.

### Current text

~~~~markdown
### Querying Documents

Ask questions about your documents:

```bash
# Basic query
rag-cli query "What is machine learning?"

# Get more context (retrieve 10 chunks instead of 5)
rag-cli query "Explain the installation process" --top-k 10

# Use Claude instead of Ollama (requires API key)
rag-cli query "Summarize the main points" --llm claude

# Hide source documents (shown by default)
rag-cli query "How do I configure the settings?" --no-sources

# Adjust response creativity (0.0 = focused, 1.0 = creative)
rag-cli query "What are the benefits?" --temperature 0.2
```
~~~~

### Proposed text

~~~~markdown
### Querying Documents

Ask questions about your documents:

```bash
# Basic query
rag-cli query "What is machine learning?"

# Get more context (retrieve 10 chunks instead of 5)
rag-cli query "Explain the installation process" --top-k 10

# Use Claude instead of Ollama (requires API key)
rag-cli query "Summarize the main points" --llm claude

# Hide source documents (shown by default)
rag-cli query "How do I configure the settings?" --no-sources

# Adjust response creativity (0.0 = focused, 1.0 = creative)
rag-cli query "What are the benefits?" --temperature 0.2

# Print the answer and sources as JSON (useful in scripts)
rag-cli query "What is machine learning?" --json
```
~~~~
