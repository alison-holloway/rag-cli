# Docs impact review: test-top-k-default

Generated: 2026-12-09 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch.
> Only approved proposals are applied, on a new branch.

## Product files changed

- `frontend/src/components/ChatInterface.jsx`
- `src/cli.py`
- `src/config.py`

## Summary

**User-visible change:** the default number of chunks retrieved per query rises from 5 to 8 everywhere it is used: the CLI `query --top-k` option (src/cli.py), the `TOP_K_RESULTS` / `retrieval.top_k` setting (src/config.py), and the fallback default for the Web UI's Context Chunks slider (frontend/src/components/ChatInterface.jsx).

**Proposed updates (user guide):**
1. CLI Interface > Configuration Options: the `retrieval.top_k` default in the settings table changes from `5` to `8`.
2. CLI Interface > Querying Documents: the comment "retrieve 10 chunks instead of 5" becomes "instead of 8".
3. Web UI Interface > Configuration Panel: the Context Chunks "Default: 5" becomes "Default: 8". Semantic search missed this section; only grep found it.

**Considered, left unchanged:**
- Examples > CLI Example: Complete Workflow and Examples > Web UI Example: both suggest 10 chunks for more context, which is still more than the new default of 8.
- Troubleshooting > Slow responses: "Use `--top-k 3`" is still valid advice.
- Configuration Options `.env` example (`TOP_K_RESULTS=10`): still a valid override.
- SECURITY.md: no mentions of top-k.

---

## Proposal 1: user-guide · CLI Interface > Configuration Options

- Doc: user-guide
- Section: CLI Interface > Configuration Options
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: src/config.py changes the default of top_k_results (TOP_K_RESULTS / retrieval.top_k) from 5 to 8.

### Current text

~~~~markdown
### Configuration Options

View and manage settings with the `config` command:

```bash
# See all current settings
rag-cli config list

# Get a specific setting
rag-cli config get llm.ollama_model
```

**Available Settings:**

| Setting | Description | Default |
|---------|-------------|---------|
| `llm.default_provider` | AI provider (ollama or claude) | `ollama` |
| `llm.ollama_url` | Ollama server address | `http://localhost:11434` |
| `llm.ollama_model` | Which Ollama model to use | `llama3.2:latest` |
| `llm.temperature` | Creativity level (0.0-2.0) | `0.3` |
| `llm.max_tokens` | Maximum response length | `2000` |
| `embedding.model` | Model for document search | `BAAI/bge-small-en-v1.5` |
| `chunking.chunk_size` | Document chunk size | `1200` |
| `chunking.chunk_overlap` | Overlap between chunks | `200` |
| `retrieval.top_k` | Number of chunks to retrieve | `5` |
| `vector_store.path` | Database storage location | `./data/vector_db` |
| `logging.level` | Log verbosity | `INFO` |

To change settings, create a `.env` file in the project folder:

```bash
# Example .env file
OLLAMA_MODEL=llama3.1:8b
LLM_TEMPERATURE=0.5
TOP_K_RESULTS=10
```
~~~~

### Proposed text

~~~~markdown
### Configuration Options

View and manage settings with the `config` command:

```bash
# See all current settings
rag-cli config list

# Get a specific setting
rag-cli config get llm.ollama_model
```

**Available Settings:**

| Setting | Description | Default |
|---------|-------------|---------|
| `llm.default_provider` | AI provider (ollama or claude) | `ollama` |
| `llm.ollama_url` | Ollama server address | `http://localhost:11434` |
| `llm.ollama_model` | Which Ollama model to use | `llama3.2:latest` |
| `llm.temperature` | Creativity level (0.0-2.0) | `0.3` |
| `llm.max_tokens` | Maximum response length | `2000` |
| `embedding.model` | Model for document search | `BAAI/bge-small-en-v1.5` |
| `chunking.chunk_size` | Document chunk size | `1200` |
| `chunking.chunk_overlap` | Overlap between chunks | `200` |
| `retrieval.top_k` | Number of chunks to retrieve | `8` |
| `vector_store.path` | Database storage location | `./data/vector_db` |
| `logging.level` | Log verbosity | `INFO` |

To change settings, create a `.env` file in the project folder:

```bash
# Example .env file
OLLAMA_MODEL=llama3.1:8b
LLM_TEMPERATURE=0.5
TOP_K_RESULTS=10
```
~~~~

---

## Proposal 2: user-guide · CLI Interface > Querying Documents

- Doc: user-guide
- Section: CLI Interface > Querying Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: src/cli.py changes the default of `query --top-k` from 5 to 8, so "10 chunks instead of 5" is now wrong.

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

# Get more context (retrieve 10 chunks instead of 8)
rag-cli query "Explain the installation process" --top-k 10

# Use Claude instead of Ollama (requires API key)
rag-cli query "Summarize the main points" --llm claude

# Hide source documents (shown by default)
rag-cli query "How do I configure the settings?" --no-sources

# Adjust response creativity (0.0 = focused, 1.0 = creative)
rag-cli query "What are the benefits?" --temperature 0.2
```
~~~~

---

## Proposal 3: user-guide · Web UI Interface > Configuration Panel

- Doc: user-guide
- Section: Web UI Interface > Configuration Panel
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: frontend/src/components/ChatInterface.jsx changes the Context Chunks fallback default from 5 to 8, matching the new TOP_K_RESULTS default in src/config.py.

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

**LLM Provider:**
- **Ollama** (default) - Free, runs locally on your computer
- **Claude** - Requires an Anthropic API key (set `ANTHROPIC_API_KEY` in `.env` file; get a key from https://console.anthropic.com)

**Context Chunks (top_k):**
- Slider from 1 to 20
- Higher values = more context for answers, but slower
- Default: 8 (set by `TOP_K_RESULTS` in your `.env` file)

**Temperature:**
- Slider from 0.0 to 1.0
- Lower = more focused, factual answers
- Higher = more creative, varied answers
- Default: 0.3 (set by `LLM_TEMPERATURE` in your `.env` file)

Settings persist across page refreshes and app restarts, and are shown as badges below the sliders.
~~~~
