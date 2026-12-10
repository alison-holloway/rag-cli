# Docs impact review: web-ui-screenshots

Generated: 2026-12-10 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch, or
> `docs-impact-apply <this file>` for a review downloaded from a PR check.
> Only approved proposals are applied, on a new branch from `main`.

## Product files changed

- `docs/images/web-main-chat.png`
- `docs/images/web-uploading.png`
- `docs/images/web-upload-success.png`
- `docs/images/web-document-list.png`
- `docs/images/web-settings.png`
- `docs/images/web-asking.png`
- `docs/images/web-response-with-sources.png`
- `tools/take_screenshots.py`

## Summary

Started by hand, not from a product change: this run adds the Web UI screenshots taken by the new tools/take_screenshots.py. Six proposals replace the user guide's seven "[Screenshot: ...]" placeholders with the images in docs/images/, each with descriptive alt text. No other wording is changed.

Not changed here, but found while taking the screenshots (the guide doesn't match the Web UI): at desktop width the Documents panel is always open, so there is no sidebar toggle or "hamburger menu" to click (it only appears in narrow windows); the upload area accepts PDF, Markdown and HTML, but the guide also lists plain text (.txt); sources open from a "1 source" (or "N sources") link, not a "Show Sources" button; and the Settings panel closes with its × button or the Settings button. These need separate proposals.

---

## Proposal 1: user-guide · Web UI Interface > Starting the Web UI

- Doc: user-guide
- Section: Web UI Interface > Starting the Web UI
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: Replaces the "[Screenshot: Main chat interface]" placeholder with docs/images/web-main-chat.png, made by tools/take_screenshots.py. No other text changes.

### Current text

~~~~markdown
### Starting the Web UI

1. **Make sure Ollama is running:**
   ```bash
   ollama serve
   ```

2. **Start the web application:**
   ```bash
   ./start-web.sh
   ```

3. **Open your browser** to: http://localhost:5173

[Screenshot: Main chat interface]
~~~~

### Proposed text

~~~~markdown
### Starting the Web UI

1. **Make sure Ollama is running:**
   ```bash
   ollama serve
   ```

2. **Start the web application:**
   ```bash
   ./start-web.sh
   ```

3. **Open your browser** to: http://localhost:5173

![The Web UI when it first opens: an empty chat area with suggested questions, and the Documents panel on the right](images/web-main-chat.png)
~~~~

---

## Proposal 2: user-guide · Web UI Interface > Uploading Documents

- Doc: user-guide
- Section: Web UI Interface > Uploading Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: Replaces the "[Screenshot: Uploading a document]" placeholder with docs/images/web-uploading.png, made by tools/take_screenshots.py. No other text changes.

### Current text

~~~~markdown
### Uploading Documents

1. Click on the **sidebar toggle** (hamburger menu) to open the sidebar
2. Find the **Upload Documents** section
3. Either:
   - **Drag and drop** files onto the upload area, or
   - **Click** the upload area to browse for files
4. Wait for the upload progress to complete
5. You'll see a success notification when done

[Screenshot: Uploading a document]

**Supported file types:** PDF, Markdown (.md), HTML, and plain text (.txt)
~~~~

### Proposed text

~~~~markdown
### Uploading Documents

1. Click on the **sidebar toggle** (hamburger menu) to open the sidebar
2. Find the **Upload Documents** section
3. Either:
   - **Drag and drop** files onto the upload area, or
   - **Click** the upload area to browse for files
4. Wait for the upload progress to complete
5. You'll see a success notification when done

![A document uploading: the upload area in the Documents panel shows "Uploading machine_learning.md..."](images/web-uploading.png)

**Supported file types:** PDF, Markdown (.md), HTML, and plain text (.txt)
~~~~

---

## Proposal 3: user-guide · Web UI Interface > Configuration Panel

- Doc: user-guide
- Section: Web UI Interface > Configuration Panel
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: Replaces the "[Screenshot: Settings panel]" placeholder with docs/images/web-settings.png, made by tools/take_screenshots.py. No other text changes.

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

![The Query Settings panel: LLM Provider (Ollama or Claude), the Context Chunks and Temperature sliders, and the current settings shown as badges](images/web-settings.png)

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

---

## Proposal 4: user-guide · Web UI Interface > Asking Questions

- Doc: user-guide
- Section: Web UI Interface > Asking Questions
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: Replaces the "[Screenshot: Asking a question]" placeholder with docs/images/web-asking.png, made by tools/take_screenshots.py. No other text changes.

### Current text

~~~~markdown
### Asking Questions

1. Type your question in the **chat input** at the bottom
2. Press **Enter** or click the **Send** button
3. Wait for the "Thinking..." indicator
4. Read the response, which appears in the chat area

[Screenshot: Asking a question]

**Tips:**
- Be specific in your questions for better answers
- Click **Show Sources** on any response to see which documents were used
- Use the **Copy** button to copy responses to your clipboard
~~~~

### Proposed text

~~~~markdown
### Asking Questions

1. Type your question in the **chat input** at the bottom
2. Press **Enter** or click the **Send** button
3. Wait for the "Thinking..." indicator
4. Read the response, which appears in the chat area

![A question sent in the chat, with the "Thinking..." indicator shown while the answer is prepared](images/web-asking.png)

**Tips:**
- Be specific in your questions for better answers
- Click **Show Sources** on any response to see which documents were used
- Use the **Copy** button to copy responses to your clipboard
~~~~

---

## Proposal 5: user-guide · Web UI Interface > Managing Documents

- Doc: user-guide
- Section: Web UI Interface > Managing Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: Replaces the "[Screenshot: Document list in sidebar]" placeholder with docs/images/web-document-list.png, made by tools/take_screenshots.py. No other text changes.

### Current text

~~~~markdown
### Managing Documents

In the sidebar, you can:

1. **View all documents** - See a list of indexed documents with chunk counts
2. **Delete a document** - Click the trash icon next to any document
3. **See total count** - The badge shows how many documents are indexed

[Screenshot: Document list in sidebar]
~~~~

### Proposed text

~~~~markdown
### Managing Documents

In the sidebar, you can:

1. **View all documents** - See a list of indexed documents with chunk counts
2. **Delete a document** - Click the trash icon next to any document
3. **See total count** - The badge shows how many documents are indexed

![The Documents panel listing three indexed documents, each with its chunk count and a trash icon](images/web-document-list.png)
~~~~

---

## Proposal 6: user-guide · Examples > Web UI Example: Step-by-Step Workflow

- Doc: user-guide
- Section: Examples > Web UI Example: Step-by-Step Workflow
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: Replaces the "[Screenshot: Document upload success]" and "[Screenshot: Chat response with sources]" placeholders with docs/images/web-upload-success.png and web-response-with-sources.png, made by tools/take_screenshots.py. No other text changes.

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

   ![A successful upload: a notification and the upload area both confirm machine_learning.md was indexed, and it appears under Indexed Documents](images/web-upload-success.png)

4. **Adjust settings (optional):**
   - Click the Settings gear icon
   - Increase "Context Chunks" to 10 for more thorough answers
   - Click outside the panel to close

5. **Ask your first question:**
   - Type: "What are the main topics covered in these documents?"
   - Press Enter
   - Read the AI-generated response

   ![An answer in the chat, with its source document opened below it, showing machine_learning.md and a 69% match](images/web-response-with-sources.png)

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
