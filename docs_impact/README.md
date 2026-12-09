# docs-impact: keeping the docs in step with the product

A small prototype that notices when a product change affects the help content,
says which sections are affected and why, and drafts the updates for a person to
approve. At its core is an **MCP server** that gives any AI agent controlled
access to the docs: it can read, search and propose, but never edit.

## The problem

Help content falls behind the product. A developer adds an option, changes a
default or renames a button, and the help article that mentions it is now wrong.
Nobody notices until a customer does. The hard part isn't writing the update;
it's *knowing which article to update* after every change, across hundreds of
articles.

This prototype automates the noticing and the first draft, and keeps a person in
charge of what actually changes.

## How it works

```mermaid
flowchart LR
    dev["Product change<br/>on a branch"] --> cmd["/docs-impact<br/>(Claude Code)"]
    cmd -- "MCP tool calls" --> server
    subgraph server["docs-impact MCP server"]
        direction TB
        read["Read<br/>list_sections · get_section · search_guide"]
        propose["Propose<br/>start_review · propose_update · finish_review"]
    end
    read -. reads .-> docs[("USER_GUIDE.md · SECURITY.md<br/>README files")]
    propose -- writes --> review["Review file<br/>docs_impact/reviews/"]
    review --> you{"You approve<br/>or reject"}
    you --> apply["apply_updates.py"]
    apply -- "new branch" --> docs
```

1. You make a product change on a branch and type `/docs-impact` in Claude Code.
2. Claude (the agent) gets the product diff, and uses the MCP server's tools to
   search the docs and read the sections that might be affected.
3. For each section that's now wrong, it calls `propose_update`, which writes a
   proposal (current text, proposed text, reason, confidence) to a **review
   file**. The docs themselves are not touched.
4. You read the review file and mark each proposal `approved` or `rejected`.
5. You run `apply_updates.py`, which applies only the approved proposals, on a
   new branch started from `main`, ready for a pull request.

### Three MCP words

- **Server**: a small program that offers a list of things an agent may do.
  Here, `mcp_server/server.py`.
- **Tools**: the things on that list: six named actions with typed inputs, such
  as `get_section(doc, section_id)`.
- **Client**: the AI app that starts the server, asks it which tools it has, and
  calls them. Here that's Claude Code, but it could be Claude Desktop or any other
  MCP-capable agent, with no change to the server.

## A tour of the folder

In the order I'd explain it:

| File | What it does |
|---|---|
| `managed_docs.toml` | **The switch.** Lists the managed docs and each one's mode: `review`, `check` or `direct` (see [the three modes](#the-three-modes)). |
| `managed_docs.py` | Reads that file. The server, the apply script and the guard hook all use it, so they always agree. |
| `mcp_server/server.py` | **The MCP server.** Creates the server and registers six tools. Read this file to see everything an agent is allowed to do, and notice that there's no "edit" tool. |
| `mcp_server/guide.py` | Splits a Markdown doc into sections (our "articles"). Each section's id is its heading path, such as `CLI Interface > Managing Documents`. It ignores `#` lines inside code blocks. |
| `mcp_server/search.py` | Semantic search over the sections. It reuses rag-cli's own chunker, embeddings and vector store, but keeps a separate index (`.index/`), so it never mixes with your rag-cli documents. The index rebuilds itself when a doc changes. |
| `mcp_server/proposals.py` | Writes proposals to the review file, and reads them back for the apply step. It writes only to `reviews/`. |
| `workflow/product_diff.py` | Prints what changed in the *product* on this branch compared with `main`: CLI, web UI components and API. Tests, build files, styling and docs are filtered out. |
| `workflow/instructions.md` | The agent's step-by-step instructions, in plain English. The slash command points here. |
| `workflow/apply_updates.py` | You run this, as `docs-impact-apply`. It's a plain script, deliberately *not* an MCP tool: if applying were a tool, any connected agent could call it. It applies approved proposals on a new branch started from `main` (so docs never stack on a product branch) and skips any proposal whose section has changed since it was written. |
| `workflow/guard_docs.py` | A Claude Code hook that blocks direct edits to a doc in `review` mode. |
| `reviews/` | One review file per branch: the evidence from each run. |
| `tests/` | Tests for the behaviour that matters (see below). |
| `requirements.txt` | The one new dependency: the MCP Python SDK (`mcp` v2). |

### Files outside this folder, and why

| File | Why it has to live there |
|---|---|
| `.mcp.json` (repo root) | Claude Code looks here for a project's MCP servers. It says: start `python -m docs_impact.mcp_server.server`. |
| `.claude/commands/docs-impact.md` | Claude Code looks here for project slash commands. One line, pointing at `workflow/instructions.md`, plus the list of tools the command may use without asking. |
| `.claude/settings.json` | Claude Code looks here for project hooks. It runs `guard_docs.py` before every file edit. |
| `CLAUDE.md` | A short paragraph telling Claude about the three modes, added to the existing Documentation Update Checklist. |
| `README.md` (main) | A link to this walkthrough. |
| `pyproject.toml` | Registers the short `docs-impact-apply` command, the same way rag-cli registers `rag-cli`. |

No existing rag-cli code was changed.

## Why expose the docs through MCP?

- **Any agent can use the same tools.** Claude Code, Claude Desktop, a CI bot or
  a support agent can all connect to the same server. The docs logic is written
  once.
- **The server decides what an agent may do.** An agent connected to this server
  can read, search and propose, but there is no tool to edit a doc, so it can't,
  however it's prompted. That's a stronger guarantee than "please don't edit the
  docs" in a prompt. Read-only tools are also marked as read-only, so clients can
  show that.
- **The server copies the "current text" itself.** When an agent proposes an
  update, it gives only the new text. The server records what's there now, so a
  proposal can't misquote the doc.

## Why a human approves every change

An agent can be confidently wrong: it can misread a diff, or "improve" wording
nobody asked it to touch. Help content is customer-facing. So the agent drafts,
and a person decides. The review file shows each proposal's reason and
confidence, so reviewing is quick, and `apply_updates.py` applies nothing that
isn't marked `approved`. It also refuses to overwrite a section that has changed
since the proposal was written.

### The three modes

Before this prototype, Claude updated the docs while coding, because
CLAUDE.md's checklist told it to. Now each managed doc has a mode in
`managed_docs.toml`:

| Mode | `/docs-impact` checks it | Claude may edit it directly | Used for |
|---|---|---|---|
| `review` | Yes | No: the hook blocks it | `docs/USER_GUIDE.md`, `docs/SECURITY.md` |
| `check` | Yes | Yes, when you ask | `README.md`, `frontend/README.md`, `desktop/README.md` |
| `direct` | No | Yes | (none at the moment) |

- **`review`**: customer-facing help. Changes come only through `/docs-impact`
  proposals that you approve. If Claude tries to edit the file directly, the
  guard hook (`guard_docs.py`) blocks it.
- **`check`**: developer-facing READMEs. `/docs-impact` still checks them and
  proposes updates, but you can also ask Claude to update them directly as you
  build a feature, as before. Test 3 showed why this mode exists: the main
  README described the renamed setting too, but wasn't checked.
- **`direct`**: the old behaviour. Claude updates the doc as it codes, and
  `/docs-impact` leaves it alone.

**Limitation:** the hook guards Claude Code's file-editing tools, not every
possible shell command. It's a guard rail for an assistant, not a security
boundary.

## How to run it

**One-time setup**

```bash
source venv/bin/activate
pip install -r docs_impact/requirements.txt   # the MCP SDK (needs Python 3.11+)
pip install -e .                              # adds the docs-impact-apply command
```

Start `claude` in the repo. The first time, it asks you to approve the project's
`docs-impact` MCP server: say yes.

**Check the server is connected**

```bash
claude mcp list        # docs-impact: ... ✔ Connected
```

Or, inside Claude Code, type `/mcp` and select `docs-impact` to see its six tools.

**Call the tools yourself.** Ask Claude Code in plain words. Each request
becomes a tool call that you can see:

- "Use list_sections for the security doc"
- "Use get_section: doc user-guide, section CLI Interface > Querying Documents"
- "Use search_guide to find sections about the number of chunks retrieved"

**Run the workflow on a branch**

1. Commit a product change on a feature branch.
2. In Claude Code, type `/docs-impact`.
3. Open `docs_impact/reviews/<branch>.md`. For each proposal, change
   `Decision: pending` to `Decision: approved` or `Decision: rejected`. To
   adjust a draft, edit its **Proposed text** block (leave **Current text** and
   the `~~~~` fence lines alone).
4. Still on the same branch, apply the approved ones:
   ```bash
   docs-impact-apply
   ```
   With no file named, it uses the current branch's review file. This creates `docs-updates/<branch>` with one commit. Check it with
   `git diff main -- docs/`, then push and open a pull request.

**Run the tests**

```bash
pytest docs_impact/tests -v
```

## What the tests check

- `test_guide.py`: the docs split into the right sections, `#` comments in code
  blocks aren't mistaken for headings, and no text is lost (checked against the
  real docs too).
- `test_server_tools.py`: calls the tools through a real MCP client. It checks
  that the server offers exactly six tools, that `review` and `check` docs are exposed but `direct`-mode docs aren't
  exposed, and that `propose_update` writes the review file and **never** the
  doc.
- `test_apply_updates.py`: only approved proposals are applied, nothing changes
  until something is approved, and a stale proposal is skipped, not forced in.
- `test_product_diff.py`: tests, styling, build files and docs don't count as
  product changes.
- `test_guard_docs.py`: the hook blocks review-mode docs and allows check-mode docs and everything
  else, run the way Claude Code runs it.

## Results on real changes

_To be completed after the test runs: what each run caught, what it missed and
what it flagged wrongly. The review files are in [reviews/](reviews/)._

**Found while building:**
- **Semantic search misses passing mentions.** Searching "change the default
  number of chunks retrieved" finds the configuration table but not "Querying
  Documents", which says `--top-k 10 # instead of 5` in passing. That's why the
  instructions also tell the agent to search for the exact old strings.
- **The guide already had drift that a change-based check can't see.** The Web
  UI's "Configuration Panel" section said the temperature default was 0.7. In
  normal use, the UI loads 0.3 from the backend (`LLM_TEMPERATURE`); 0.7 is only
  a fallback in `ChatInterface.jsx` for when the backend can't be reached. This
  workflow only checks *changes*, so it could never have caught that, and a
  periodic full audit would be a separate job. I fixed it by hand before the test
  runs, so they start from accurate docs.

## Running it against a real help centre

The design carries over; mostly the edges change:

- **Content source.** Replace `guide.py` with a module that reads articles from
  the help centre's API: Intercom articles, plus the snippets the AI support agent
  answers from. The tools stay the same (`list_sections` becomes "list
  articles"), so the agent and instructions barely change.
- **Proposals.** Instead of a Markdown file, `propose_update` could create a
  draft revision in the help centre or a ticket, so reviewers approve in the tool
  they already use. The agent still can't publish.
- **Detecting changes.** Connect existing MCP servers for GitHub (pull requests
  and diffs) and Linear (what shipped, and why), so the agent sees the intent
  behind a change, not just the code.
- **Automation.** Run the same check on every pull request and post the report as
  a comment (a GitHub Action), so the docs impact is visible before the change
  merges.
- **Search.** A larger help centre would need a hosted index, plus exact-match
  search alongside semantic search, for the passing mentions noted above.
