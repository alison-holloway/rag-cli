# Docs impact review: docs-ui-mismatches

Generated: 2026-12-10 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch, or
> `docs-impact-apply <this file>` for a review downloaded from a PR check.
> Only approved proposals are applied, on a new branch from `main`.

## Product files changed

- _(none)_

## Summary

Started by hand, not from a product change: fixes four places where the Web UI instructions don't match the Web UI. They were found while taking the screenshots and checked against the frontend code.

1. Sidebar: at normal window widths (1024px and wider) the Documents panel is always open, so there is no "hamburger menu" to click; the button only appears in narrow windows. There is also no "Upload Documents" section, and the upload area takes one file at a time.
2. Sources: they open from a "1 source" / "N sources" link, not a "Show Sources" button.
3. Settings panel: it closes with its × button or the Settings button, not by clicking outside it.
4. Document count: at normal widths it is in the "Indexed Documents (N)" heading, not a badge.

Five proposals: four in the user guide (Uploading Documents, Asking Questions, Managing Documents, and the Web UI Example) and one in desktop/README.md, whose app uses the same screens. Confidence is medium on Managing Documents and on the desktop README, which was checked against the shared frontend code, not the running macOS app. The supported file types (fixed in #21) are unchanged.

---

## Proposal 1: user-guide · Web UI Interface > Uploading Documents

- Doc: user-guide
- Section: Web UI Interface > Uploading Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: The steps don't match the Web UI (frontend/src/components/Sidebar.css, Sidebar.jsx, DocumentUpload.jsx): at 1024px and wider the Documents panel is always open and its toggle is hidden, so there is no "hamburger menu" to click; the panel is headed "Documents", with no "Upload Documents" section; and the upload area takes one file at a time. The supported file types line is unchanged.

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

![A document uploading: the upload area in the Documents panel shows "Uploading machine_learning.md..."](images/web-uploading.png)

**Supported file types:** PDF (.pdf), Markdown (.md, .markdown), and HTML (.html, .htm)
~~~~

### Proposed text

~~~~markdown
### Uploading Documents

1. Find the upload area at the top of the **Documents** panel, on the right of the window. In a narrow window the panel is hidden: click the documents button in the top-right corner to open it.
2. Either:
   - **Drag and drop** a file onto the upload area, or
   - **Click** the upload area to browse for a file
3. Wait while the upload area shows "Uploading..."
4. You'll see a success notification when done, and the document appears under **Indexed Documents**

![A document uploading: the upload area in the Documents panel shows "Uploading machine_learning.md..."](images/web-uploading.png)

**Supported file types:** PDF (.pdf), Markdown (.md, .markdown), and HTML (.html, .htm)
~~~~

---

## Proposal 2: user-guide · Web UI Interface > Asking Questions

- Doc: user-guide
- Section: Web UI Interface > Asking Questions
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: There is no "Show Sources" button: frontend/src/components/MessageList.jsx shows sources in an expandable link labelled with the count ("1 source", "N sources"), and each source shows a match percentage.

### Current text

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
- Click the **sources** link under a response (for example, "1 source" or "3 sources") to see which documents were used and how closely each one matched
- Use the **Copy** button to copy responses to your clipboard
~~~~

---

## Proposal 3: user-guide · Web UI Interface > Managing Documents

- Doc: user-guide
- Section: Web UI Interface > Managing Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: medium
- Reason: At normal window widths the count is in the "Indexed Documents (N)" heading with "N chunks total" beside it (frontend/src/components/DocumentList.jsx). The count badge the guide describes is on the documents button, which only shows in narrow windows.

### Current text

~~~~markdown
### Managing Documents

In the sidebar, you can:

1. **View all documents** - See a list of indexed documents with chunk counts
2. **Delete a document** - Click the trash icon next to any document
3. **See total count** - The badge shows how many documents are indexed

![The Documents panel listing three indexed documents, each with its chunk count and a trash icon](images/web-document-list.png)
~~~~

### Proposed text

~~~~markdown
### Managing Documents

In the **Documents** panel, you can:

1. **View all documents** - See a list of indexed documents with chunk counts
2. **Delete a document** - Click the trash icon next to any document
3. **See total count** - The **Indexed Documents** heading shows how many documents are indexed, with the total number of chunks beside it

![The Documents panel listing three indexed documents, each with its chunk count and a trash icon](images/web-document-list.png)
~~~~

---

## Proposal 4: user-guide · Examples > Web UI Example: Step-by-Step Workflow

- Doc: user-guide
- Section: Examples > Web UI Example: Step-by-Step Workflow
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: Same mismatches as in the Web UI Interface sections: no hamburger menu at normal widths (the Documents panel is always open); the upload area takes one file at a time; the Settings panel has no click-outside-to-close (frontend/src/components/SettingsPanel.jsx closes with its × button, and the header's Settings button toggles it); and sources open from a "1 source" / "N sources" link, not "Show Sources".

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

### Proposed text

~~~~markdown
### Web UI Example: Step-by-Step Workflow

1. **Start the application:**
   ```bash
   ./start-web.sh
   ```

2. **Open your browser** to http://localhost:5173

3. **Upload documents:**
   - Find the upload area in the **Documents** panel on the right
   - Drag a PDF or Markdown file onto the upload area
   - Wait for confirmation, then repeat for each file

   ![A successful upload: a notification and the upload area both confirm machine_learning.md was indexed, and it appears under Indexed Documents](images/web-upload-success.png)

4. **Adjust settings (optional):**
   - Click the **Settings** button in the header
   - Increase "Context Chunks" to 10 for more thorough answers
   - Close the panel with its **×** button, or click **Settings** again

5. **Ask your first question:**
   - Type: "What are the main topics covered in these documents?"
   - Press Enter
   - Read the AI-generated response

   ![An answer in the chat, with its source document opened below it, showing machine_learning.md and a 69% match](images/web-response-with-sources.png)

6. **Continue the conversation:**
   - Ask follow-up questions
   - Click the sources link under an answer (for example, "1 source") to verify information
   - Use the Copy button to save important answers

7. **When finished:**
   ```bash
   ./stop-web.sh
   ```

---
~~~~

---

## Proposal 5: desktop-readme · Usage > Uploading Documents

- Doc: desktop-readme
- Section: Usage > Uploading Documents
- File: desktop/README.md
- Decision: approved
- Confidence: medium
- Reason: The desktop app uses the same frontend as the Web UI: the panel is headed "Documents" with no "Upload Documents" item, and the upload area takes one file at a time. The formats line is unchanged.

### Current text

~~~~markdown
### Uploading Documents

1. Click "Upload Documents" in the sidebar
2. Drag and drop files or click to select
3. Supported formats: `.pdf`, `.md`, `.markdown`, `.html`, `.htm`
~~~~

### Proposed text

~~~~markdown
### Uploading Documents

1. Find the upload area at the top of the **Documents** panel, on the right of the window
2. Drag and drop a file onto it, or click it to select a file
3. Supported formats: `.pdf`, `.md`, `.markdown`, `.html`, `.htm`
~~~~
