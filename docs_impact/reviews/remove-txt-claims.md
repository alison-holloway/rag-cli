# Docs impact review: remove-txt-claims

Generated: 2026-12-10 · Compared with: main

> **How to approve:** for each proposal, change `Decision: pending` to
> `Decision: approved` or `Decision: rejected` (edit a draft in its
> Proposed text block), then run `docs-impact-apply` on this branch, or
> `docs-impact-apply <this file>` for a review downloaded from a PR check.
> Only approved proposals are applied, on a new branch from `main`.

## Product files changed

- `backend/api/models.py`
- `backend/api/routes.py`
- `src/cli.py`
- `src/exceptions.py`

## Summary

User-visible changes (PR #20):
- Plain text (.txt) is no longer listed as supported. The supported formats are now PDF (.pdf), Markdown (.md, .markdown) and HTML (.html, .htm). This applies to `rag-cli add` help, the /api/upload docs and the UnsupportedDocumentError suggestion (src/cli.py, backend/api/routes.py, src/exceptions.py).
- `rag-cli add <file>` with an unsupported single file now exits straight away with "Unsupported file type: <ext> (<name>)" and lists the supported formats (src/cli.py).
- DocumentInfo.file_type description changed to "pdf, markdown, html". This only shows in Swagger, and no managed doc mentions it.

Proposed updates:
1. USER_GUIDE "CLI Interface > Loading Documents": drop .txt, add .markdown, mention the new early error (high).
2. USER_GUIDE "Web UI Interface > Uploading Documents": drop plain text from the supported types (high).
3. README "Commands > `rag-cli add`": drop .txt, add .markdown, mention the early error (high).
4. desktop/README "Usage > Uploading Documents": drop .txt from the formats (high).
5. desktop/README "Features": drop "plain text" from Document Support (high).
6. frontend/README "Configuration > Tauri Configuration" and 7. README "macOS Desktop App > Key Features": the file associations list .txt, but tauri.conf.json only associates md, markdown and pdf. This was already wrong before this PR, but it is the same .txt claim (medium).

Considered, no change:
- README "Features", "Architecture > Components", "Web UI > Web UI Features" and "Web UI > Supported File Types" already list only PDF/Markdown/HTML.
- README line about chat export as a "Text file (.txt)" refers to exported chats, not ingestion.
- requirements*.txt mentions are unrelated.
- SECURITY.md has no format claims.

---

## Proposal 1: user-guide · CLI Interface > Loading Documents

- Doc: user-guide
- Section: CLI Interface > Loading Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: src/cli.py and src/exceptions.py drop .txt from the supported formats, add .markdown, and make `rag-cli add` refuse an unsupported single file up front with an "Unsupported file type" error.

### Current text

~~~~markdown
### Loading Documents

Add documents to your knowledge base with the `add` command:

```bash
# Add a single file
rag-cli add document.pdf

# Add all documents in a folder
rag-cli add ./my_documents/

# Add documents recursively (including subfolders)
rag-cli add ./documents/ -r

# Force re-index a document that's already added
rag-cli add document.pdf -f
```

**Supported file types:**
- PDF files (`.pdf`)
- Markdown files (`.md`)
- HTML files (`.html`, `.htm`)
- Plain text files (`.txt`)
~~~~

### Proposed text

~~~~markdown
### Loading Documents

Add documents to your knowledge base with the `add` command:

```bash
# Add a single file
rag-cli add document.pdf

# Add all documents in a folder
rag-cli add ./my_documents/

# Add documents recursively (including subfolders)
rag-cli add ./documents/ -r

# Force re-index a document that's already added
rag-cli add document.pdf -f
```

**Supported file types:**
- PDF files (`.pdf`)
- Markdown files (`.md`, `.markdown`)
- HTML files (`.html`, `.htm`)

If you add a single file of any other type, `rag-cli add` stops straight away with an error such as `Unsupported file type: .txt (notes.txt)` and lists the supported formats.
~~~~

---

## Proposal 2: user-guide · Web UI Interface > Uploading Documents

- Doc: user-guide
- Section: Web UI Interface > Uploading Documents
- File: docs/USER_GUIDE.md
- Decision: approved
- Confidence: high
- Reason: backend/api/routes.py now documents /api/upload as accepting only PDF, Markdown (.md, .markdown) and HTML (.html, .htm); plain text (.txt) is not supported.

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

**Supported file types:** PDF (.pdf), Markdown (.md, .markdown), and HTML (.html, .htm)
~~~~

---

## Proposal 3: readme · Commands > `rag-cli add`

- Doc: readme
- Section: Commands > `rag-cli add`
- File: README.md
- Decision: approved
- Confidence: high
- Reason: src/cli.py changes the `add` help to PDF/Markdown (.md, .markdown)/HTML, drops .txt, and exits early with an "Unsupported file type" error for a single unsupported file.

### Current text

~~~~markdown
### `rag-cli add`

Add documents to the knowledge base.

```bash
# Add a single file
rag-cli add document.pdf

# Add all files in a directory
rag-cli add ./documents/

# Add recursively (include subdirectories)
rag-cli add ./documents/ -r

# Force re-indexing of already indexed files
rag-cli add document.pdf -f

# With verbose output (shows chunking and embedding details)
rag-cli -v add document.pdf
```

**Options:**
- `-r, --recursive`: Recursively process directories
- `-f, --force`: Re-index documents even if already indexed

**Supported formats:**
- PDF (.pdf)
- Markdown (.md)
- HTML (.html, .htm)
- Plain text (.txt)
~~~~

### Proposed text

~~~~markdown
### `rag-cli add`

Add documents to the knowledge base.

```bash
# Add a single file
rag-cli add document.pdf

# Add all files in a directory
rag-cli add ./documents/

# Add recursively (include subdirectories)
rag-cli add ./documents/ -r

# Force re-indexing of already indexed files
rag-cli add document.pdf -f

# With verbose output (shows chunking and embedding details)
rag-cli -v add document.pdf
```

**Options:**
- `-r, --recursive`: Recursively process directories
- `-f, --force`: Re-index documents even if already indexed

**Supported formats:**
- PDF (.pdf)
- Markdown (.md, .markdown)
- HTML (.html, .htm)

Passing a single file of any other type exits with `Unsupported file type: <ext> (<filename>)` and lists the supported formats, before anything is loaded.
~~~~

---

## Proposal 4: desktop-readme · Usage > Uploading Documents

- Doc: desktop-readme
- Section: Usage > Uploading Documents
- File: desktop/README.md
- Decision: approved
- Confidence: high
- Reason: backend/api/routes.py (used by the desktop app's upload) now lists only PDF, Markdown (.md, .markdown) and HTML (.html, .htm); .txt is not supported.

### Current text

~~~~markdown
### Uploading Documents

1. Click "Upload Documents" in the sidebar
2. Drag and drop files or click to select
3. Supported formats: `.pdf`, `.md`, `.txt`, `.html`
~~~~

### Proposed text

~~~~markdown
### Uploading Documents

1. Click "Upload Documents" in the sidebar
2. Drag and drop files or click to select
3. Supported formats: `.pdf`, `.md`, `.markdown`, `.html`, `.htm`
~~~~

---

## Proposal 5: desktop-readme · Features

- Doc: desktop-readme
- Section: Features
- File: desktop/README.md
- Decision: approved
- Confidence: high
- Reason: backend/api/routes.py and src/exceptions.py remove plain text (.txt) from the supported document formats.

### Current text

~~~~markdown
## Features

- **Local Processing**: All documents are processed locally - no data leaves your computer
- **Native macOS Integration**: Full menu bar, keyboard shortcuts, and system notifications
- **Document Support**: PDF, Markdown, HTML, and plain text files
- **Dark Mode**: Automatic theme switching with manual toggle option
- **Powered by Ollama**: Uses local LLM for AI-powered document querying
~~~~

### Proposed text

~~~~markdown
## Features

- **Local Processing**: All documents are processed locally - no data leaves your computer
- **Native macOS Integration**: Full menu bar, keyboard shortcuts, and system notifications
- **Document Support**: PDF, Markdown, and HTML files
- **Dark Mode**: Automatic theme switching with manual toggle option
- **Powered by Ollama**: Uses local LLM for AI-powered document querying
~~~~

---

## Proposal 6: frontend-readme · Configuration > Tauri Configuration

- Doc: frontend-readme
- Section: Configuration > Tauri Configuration
- File: frontend/README.md
- Decision: approved
- Confidence: medium
- Reason: This PR (src/cli.py, backend/api/routes.py) stops claiming .txt support, and frontend/src-tauri/tauri.conf.json associates only md, markdown and pdf, so the .txt association listed here is wrong (pre-existing inaccuracy, not changed by this PR's code).

### Current text

~~~~markdown
### Tauri Configuration

The `src-tauri/tauri.conf.json` configures:
- App metadata (name, version, identifier)
- Window settings (size, resizable, title bar)
- File associations (.txt, .md, .pdf)
- Security permissions
~~~~

### Proposed text

~~~~markdown
### Tauri Configuration

The `src-tauri/tauri.conf.json` configures:
- App metadata (name, version, identifier)
- Window settings (size, resizable, title bar)
- File associations (.md, .markdown, .pdf)
- Security permissions
~~~~

---

## Proposal 7: readme · macOS Desktop App > Key Features

- Doc: readme
- Section: macOS Desktop App > Key Features
- File: README.md
- Decision: approved
- Confidence: medium
- Reason: This PR (src/cli.py, backend/api/routes.py) stops claiming .txt support, and frontend/src-tauri/tauri.conf.json associates only md, markdown and pdf, so the .txt file association is wrong (pre-existing inaccuracy, not changed by this PR's code).

### Current text

~~~~markdown
### Key Features

- **Native macOS Integration**: Full menu bar, system notifications, and dock integration
- **Keyboard Shortcuts**: Cmd+N (new chat), Cmd+K (focus search), Cmd+Shift+D (dark mode)
- **File Associations**: Double-click .txt, .md, or .pdf files to open with RAG Assistant
- **Lightweight**: 5.4MB app bundle, 2.9MB DMG installer
- **Offline-First**: All processing happens locally on your machine
~~~~

### Proposed text

~~~~markdown
### Key Features

- **Native macOS Integration**: Full menu bar, system notifications, and dock integration
- **Keyboard Shortcuts**: Cmd+N (new chat), Cmd+K (focus search), Cmd+Shift+D (dark mode)
- **File Associations**: Double-click .md, .markdown, or .pdf files to open with RAG Assistant
- **Lightweight**: 5.4MB app bundle, 2.9MB DMG installer
- **Offline-First**: All processing happens locally on your machine
~~~~
