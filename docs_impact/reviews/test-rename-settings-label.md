# Docs impact review: test-rename-settings-label

Generated: 2026-12-09 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch.
> Only approved proposals are applied, on a new branch.

## Product files changed

- `frontend/src/components/SettingsPanel.jsx`

## Summary

User-visible change: in the web UI Settings panel, the top_k slider label changed from "Context Chunks" to "Passages to Retrieve" (frontend/src/components/SettingsPanel.jsx). Range, default and behaviour are unchanged.

Proposed updates (user-guide):
- Web UI Interface > Configuration Panel: the setting heading "Context Chunks (top_k)" becomes "Passages to Retrieve (top_k)".
- Examples > Web UI Example: Step-by-Step Workflow: step 4 now tells users to increase "Passages to Retrieve" rather than "Context Chunks".

Considered and left alone:
- CLI Interface > Configuration Options and CLI Interface > Querying Documents: these describe the CLI's retrieval.top_k and --top-k, which this change does not touch.
- Web UI Interface > Managing Documents: its "chunk counts" refers to the document list, not the slider.
- The slider's help text in the UI still says "Number of document chunks to retrieve", so the guide's use of "chunks" elsewhere is still accurate.
- docs/SECURITY.md: no mention of the setting.

---

## Proposal 1: user-guide · Web UI Interface > Configuration Panel

- Doc: user-guide
- Section: Web UI Interface > Configuration Panel
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: frontend/src/components/SettingsPanel.jsx renames the slider label from "Context Chunks" to "Passages to Retrieve".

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

**Passages to Retrieve (top_k):**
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

## Proposal 2: user-guide · Examples > Web UI Example: Step-by-Step Workflow

- Doc: user-guide
- Section: Examples > Web UI Example: Step-by-Step Workflow
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: frontend/src/components/SettingsPanel.jsx renames the "Context Chunks" slider to "Passages to Retrieve", so the walkthrough step names a label that no longer exists.

### Current text

~~~~markdown
### Web UI Example: Step-by-Step Workflow

1. **Start the application:**
   ```bash
   ./start-web.sh
   ```

2. **Open your browser** to http://localhost:5173

3. **Upload documents:**
   - Open the sidebar (click hamburger menu)
   - Drag your PDF or Markdown files to the upload area
   - Wait for confirmation

   [Screenshot: Document upload success]

4. **Adjust settings (optional):**
   - Click the Settings gear icon
   - Increase "Context Chunks" to 10 for more thorough answers
   - Click outside the panel to close

5. **Ask your first question:**
   - Type: "What are the main topics covered in these documents?"
   - Press Enter
   - Read the AI-generated response

   [Screenshot: Chat response with sources]

6. **Continue the conversation:**
   - Ask follow-up questions
   - Click "Show Sources" to verify information
   - Use the Copy button to save important answers

7. **When finished:**
   ```bash
   ./stop-web.sh
   ```

---
~~~~

### Proposed text

~~~~markdown
### Web UI Example: Step-by-Step Workflow

1. **Start the application:**
   ```bash
   ./start-web.sh
   ```

2. **Open your browser** to http://localhost:5173

3. **Upload documents:**
   - Open the sidebar (click hamburger menu)
   - Drag your PDF or Markdown files to the upload area
   - Wait for confirmation

   [Screenshot: Document upload success]

4. **Adjust settings (optional):**
   - Click the Settings gear icon
   - Increase "Passages to Retrieve" to 10 for more thorough answers
   - Click outside the panel to close

5. **Ask your first question:**
   - Type: "What are the main topics covered in these documents?"
   - Press Enter
   - Read the AI-generated response

   [Screenshot: Chat response with sources]

6. **Continue the conversation:**
   - Ask follow-up questions
   - Click "Show Sources" to verify information
   - Use the Copy button to save important answers

7. **When finished:**
   ```bash
   ./stop-web.sh
   ```

---
~~~~
