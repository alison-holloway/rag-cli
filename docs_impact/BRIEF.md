# Prompt for Claude Code: docs-impact prototype with an MCP server in rag-cli

Paste everything below the line into Claude Code, started from the root of the rag-cli repository.

---

I want to build a small prototype in this repository: a workflow that notices when a product change affects the user documentation, tells me which sections are affected and why, and drafts the updates for me to approve. The core of it is an MCP server that exposes the user guide to any AI agent.

It's a portfolio piece for a job application for a role that owns a help centre and builds AI workflows (using MCPs and agents) to keep it current. It needs to work, but it also needs to be something I understand completely and can walk an interviewer through, file by file.

## About me and how I want to work

- I'm a senior technical writer, not a programmer. I'm very comfortable with Git, the command line, pull requests, Markdown and docs-as-code. I can read Python but don't write it fluently.
- Start in plan mode. Propose the design, the files you'll create, and the order of work before writing any code, and wait for my approval.
- Explain each step in plain English as you go: what a file does, why you chose an approach, and what the trade-offs were. Keep the explanations short. Explain what MCP is doing at each point (server, tools, client) because I need to be able to explain it myself.
- Work on a feature branch and open a pull request. Never merge anything without my explicit approval.
- Use the official MCP Python SDK. Check its current documentation for the right way to define a server and tools rather than relying on memory.
- Keep dependencies to a minimum and list any new ones explicitly.

## Code organisation: clean, tidy and easy to walk through

This matters as much as the functionality. I want to be able to open one folder in an interview and explain it from top to bottom.

- Put **all** the new code in one new top-level folder, `docs_impact/`. Don't use the existing `tools/` folder; it holds unrelated utilities.
- Inside it, keep the MCP server separate from the tools that use it. Suggested layout (adjust in your plan if you have a good reason, and tell me why):

  ```
  docs_impact/
    README.md            # the walkthrough and write-up (see below)
    mcp_server/          # the MCP server: what an agent is allowed to do
      server.py          # defines the server and registers the tools
      guide.py           # reads USER_GUIDE.md and splits it into sections
      search.py          # semantic search over sections, reusing rag-cli's retrieval
      proposals.py       # records proposed updates for review
    workflow/            # the tools that use the server
      apply_updates.py   # applies the updates I've approved
    reviews/             # proposal reports, one per test run
    tests/               # small tests for the server's behaviour
  ```

- One job per file, with a short comment at the top of each saying what it does and how it fits in. Clear names over clever ones. No file should be long enough that I lose my place walking through it.
- Don't change any existing rag-cli code. Import and reuse existing modules (for example the embeddings and vector search) rather than copying them.
- Claude Code needs two small files outside the folder: the project MCP configuration (for example `.mcp.json` at the repo root) and the slash command (in `.claude/commands/`). Keep both as short as possible, so they only point at the code in `docs_impact/`, and list them in the README so nothing is hidden.

## What to build

The product is this repository's CLI (`src/cli.py`), the web UI (`frontend/src/components/`) and the REST API (`backend/api/routes.py`). The help content is `docs/USER_GUIDE.md`. Treat each section of the user guide as one "article", the way a help centre would.

### Part 1: the docs MCP server (`docs_impact/mcp_server/`)

A small MCP server that gives an agent controlled access to the user guide. Suggested tools:

- `list_sections`: every section heading, with its level and position.
- `get_section`: the full text of one section.
- `search_guide`: find sections related to a question or a change. Reuse rag-cli's existing retrieval to index the user guide, so the search is semantic rather than keyword-only. Keep this index separate from any documents I've loaded into rag-cli for other purposes.
- `propose_update`: record a drafted change to a section (heading, current text, proposed text, reason, confidence) in a review file in `docs_impact/reviews/`. This tool must **never** edit `USER_GUIDE.md` directly.

Register the server for this project so Claude Code can use it, and show me how to check it's connected and how to call each tool myself.

### Part 2: the workflow (`docs_impact/workflow/` and the slash command)

A Claude Code slash command, for example `/docs-impact`, that I run on a feature branch. It should:

1. Get the diff between my branch and `main`, limited to product code (CLI, frontend components, API). Ignore tests, build files and docs.
2. Use the docs MCP tools to find the sections the change affects.
3. Call `propose_update` for each affected section, with the reason and a drafted replacement.
4. Finish with a short summary, and say clearly when a change needs no documentation updates.

Then `docs_impact/workflow/apply_updates.py`, which I run myself, applies the proposals I've approved to `USER_GUIDE.md` on a new branch. Make approving easy: for example, I mark each proposal as approved or rejected in the review file. Nothing changes the guide until I've done that.

### Part 3 (optional, only after Parts 1 and 2 work and I've approved them)

Run the same check automatically on pull requests that touch product code, and post the report as a pull request comment. Explain the options (for example the Claude Code GitHub Action) and the trade-offs before building anything. It should comment only, never commit. Any workflow file it needs goes where GitHub requires it, and is listed in the README.

## Tests

Add a few small tests in `docs_impact/tests/` that check the behaviour I'll talk about in an interview, for example:

- the guide splits into the right sections
- `propose_update` writes to the review file and never touches `USER_GUIDE.md`
- `apply_updates.py` applies only approved proposals

## Trying it on real changes

Help me make four small, real changes to the product, each on its own branch, so we can see how the workflow behaves:

1. Add a new CLI option. The relevant user guide section should be flagged.
2. Change a default value, such as the number of chunks retrieved. This is a subtle change that the guide mentions in passing.
3. Rename a label in the web UI settings panel.
4. Make a change that should **not** affect the user guide, such as an internal refactor or a log message. The workflow should report that nothing needs updating.

Keep the review file from each run in `docs_impact/reviews/` as evidence. For each test, record what the workflow flagged, whether it was right, anything it missed, and anything it flagged that didn't need changing.

## The walkthrough: `docs_impact/README.md`

This is the document I'll use to walk someone through the project. Write it in plain English for a reader who isn't a developer, covering:

- the problem it solves (help content falls behind product changes)
- how it works, with a simple diagram showing the agent, the MCP server and its tools, the user guide and the review step
- a tour of the folder: each file in the order I'd explain it, with one or two sentences on what it does
- the files outside the folder (MCP configuration, slash command, any workflow file) and why they have to live there
- why the docs are exposed through MCP: any MCP client (Claude Code, Claude Desktop, another agent) can use the same tools, and the server controls what an agent is allowed to do (it can propose changes but not make them)
- why there's a human approval step before anything changes
- how to run it, step by step
- the test results: what it caught, what it missed and what it flagged wrongly
- what I'd change to run it against a real help centre, such as pointing the same tools at Intercom articles and AI agent snippets instead of a Markdown file, or connecting existing MCP servers for GitHub and Linear to detect changes

Add a short link to it from the main rag-cli README.

## Definition of done

- All the new code is in `docs_impact/`, apart from the few configuration files listed in its README.
- The MCP server runs, Claude Code is connected to it, and I can call each tool myself.
- I can run the slash command on a branch, read the review file, approve changes, and see them applied on a separate branch.
- The tests pass, and all four real changes have been run with their results recorded in the README.
- I can walk through the folder file by file and explain what the MCP server, client and tools each do.
