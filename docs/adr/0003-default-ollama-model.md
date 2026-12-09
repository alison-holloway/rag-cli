# ADR 0003: Default Ollama Model

**Date:** 2026-12-09

**Status:** Accepted

**Deciders:** Project maintainer

## Context

Since the project's initial release, the default Ollama model has been `llama3.1:8b`,
set in `src/config.py`, `src/cli.py` (the `rag-cli init` setup path), `.env.example`,
and throughout the documentation.

Two problems emerged:

1. **Download cost.** `llama3.1:8b` is roughly 4.7GB. `rag-cli init` pulls it
   automatically, so a first run costs a multi-gigabyte download before the user can
   ask a single question.
2. **Drift from actual use.** Development and validation on the maintainer's Linux
   host run against `llama3.2:latest` (~2.0GB), which was already present locally.
   The documented default was therefore a model that no one on the project was
   routinely exercising.

`llama3.2` is a newer generation than `llama3.1` and its 3B default is less than half
the download size, while remaining adequate for the RAG grounding task — the retrieved
context does the heavy lifting, and the model's job is extraction and summarisation
over that context rather than recall from its own weights.

## Decision

**Make `llama3.2:latest` the default Ollama model** across code, configuration
template, and documentation.

Changed in:

| File | Change |
|------|--------|
| `src/config.py` | `ollama_model` field default |
| `src/cli.py` | `_setup_ollama()` default arg, download size hint, two remediation hints |
| `src/llm_client.py` | docstring/comment examples |
| `.env.example` | `OLLAMA_MODEL` |
| `README.md`, `docs/USER_GUIDE.md`, `CLAUDE.md` | all references and size figures |

`llama3.1:8b` remains fully supported — it is a one-line `.env` override
(`OLLAMA_MODEL=llama3.1:8b`) and is now cited in the documentation as the
larger-model option.

### Validation

Validated end to end on Linux x86_64 / Python 3.11.15 before adopting:

- `rag-cli init` — detects `llama3.2:latest` as already available (the tag-matching
  logic in `_setup_ollama()` compares on the base name, so both `llama3.2` and
  `llama3.2:latest` resolve correctly)
- `rag-cli add` — 3 documents, 14 chunks indexed
- `rag-cli query` — grounded answer with correct source attribution
- `rag-cli list` / `stats` / `config list`
- FastAPI backend — `/api/health`, `/api/documents`, `/api/query`
- 288/288 tests passing

## Consequences

### Positive

- First-run download drops from ~4.7GB to ~2.0GB
- The documented default is the configuration actually being exercised in development
- Lower memory pressure, which matters for the "slow responses" troubleshooting path
  in the user guide

### Negative

- Existing users who never pinned `OLLAMA_MODEL` in `.env` will silently switch models
  on upgrade, and may see different answer phrasing or quality. Answer quality has not
  been benchmarked head-to-head between the two models for this workload.
- `llama3.2:latest` is a floating tag, so the effective model can change when the user
  pulls a newer revision. A pinned tag would be more reproducible.
- `tests/test_llm_client.py` still uses `llama3.1:8b` as fixture strings. These are
  explicit constructor arguments rather than assertions about the default, so they
  remain valid and were intentionally left unchanged.

## Future Considerations

- Benchmark answer quality between `llama3.2:latest` and `llama3.1:8b` on the sample
  corpus, in the style of ADR 0002's embedding comparison, and record the result here.
- Consider pinning an explicit tag (e.g. `llama3.2:3b`) instead of `:latest` for
  reproducibility.
- Consider surfacing a warning on `rag-cli init` when the vector store was built while
  a different LLM was configured, mirroring the embedding-model re-index warning.

## References

- [ADR 0002: Embedding Model Upgrade](0002-embedding-model-upgrade.md) - precedent for model-change validation
- [Ollama llama3.2 library entry](https://ollama.com/library/llama3.2)
