# docs-impact: keeping the docs in step with the product

A small prototype that notices when a product change affects the help content,
says which sections are affected and why, and drafts the updates for a person to
approve. At its core is an **MCP server** that gives any AI agent controlled
access to the docs: it can read, search and propose, but never edit.

It was built with Claude Code from a written brief, which is kept unchanged in
[BRIEF.md](BRIEF.md). The decisions and changes made along the way are recorded
in this README and in the pull requests.

**Contents:**
[The problem](#the-problem) ·
[How it works](#how-it-works) ·
[A tour of the folder](#a-tour-of-the-folder) ·
[Why MCP?](#why-expose-the-docs-through-mcp) ·
[Why human approval?](#why-a-human-approves-every-change) ·
[The three modes](#the-three-modes) ·
[How to run it](#how-to-run-it) ·
[Tests](#what-the-tests-check) ·
[Automatic checks on pull requests](#automatic-checks-on-pull-requests) ·
[Results on real changes](#results-on-real-changes) ·
[Running it against a real help centre](#running-it-against-a-real-help-centre)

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
    dev["Product change<br/>on a branch"] --> cmd["/docs-impact<br/>(Claude Code, local)"]
    pr["Pull request that<br/>changes product code"] --> action["GitHub Action<br/>(Claude Code on GitHub)"]
    cmd -- "MCP tool calls" --> server
    action -- "MCP tool calls" --> server
    subgraph server["docs-impact MCP server"]
        direction TB
        read["Read<br/>list_sections · get_section · search_guide"]
        propose["Propose<br/>start_review · propose_update · finish_review"]
    end
    read -. reads .-> docs[("USER_GUIDE.md · SECURITY.md<br/>README files")]
    propose -- writes --> review["Review file<br/>docs_impact/reviews/"]
    review -. "on GitHub: posted<br/>as a PR comment" .-> pr
    review --> you{"You approve<br/>or reject"}
    you --> apply["docs-impact-apply"]
    apply -- "new branch<br/>from main" --> docs
```

1. You make a product change on a branch and type `/docs-impact` in Claude Code.
   Or, on GitHub, opening a pull request that changes product code starts the
   same check automatically.
2. Claude (the agent) gets the product diff, and uses the MCP server's tools to
   search the docs and read the sections that might be affected.
3. For each section that's now wrong, it calls `propose_update`, which writes a
   proposal (current text, proposed text, reason, confidence) to a **review
   file**. The docs themselves are not touched.
4. You read the review file and mark each proposal `approved` or `rejected`.
   On GitHub, the review file is also posted as a comment on the pull request.
5. You run `docs-impact-apply`, which applies only the approved proposals, on a
   new branch started from `main`, ready for a pull request.

### Three MCP words

- **Server**: a small program that offers a list of things an agent may do.
  Here, `mcp_server/server.py`.
- **Tools**: the things on that list: six named actions with typed inputs, such
  as `get_section(doc, section_id)`.
- **Client**: the AI app that starts the server, asks it which tools it has, and
  calls them. Here there are two: Claude Code on your machine, and Claude Code in
  the GitHub Action. It could equally be Claude Desktop or any other MCP-capable
  agent, with no change to the server.

## A tour of the folder

In the order I'd explain it:

| File | What it does |
|---|---|
| `BRIEF.md` | The original brief the prototype was built from, unchanged. |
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
| `workflow/post_comment.py` | Used by the GitHub Action: posts the review file as one PR comment and updates it on later runs. A plain script, so the agent itself never needs permission to comment. |
| `reviews/` | One review file per branch: the evidence from each run. |
| `tests/` | Tests for the behaviour that matters (see below). |
| `requirements.txt` | The one new dependency: the MCP Python SDK (`mcp` v2). |

### Files outside this folder, and why

| File | Why it has to live there |
|---|---|
| `.mcp.json` (repo root) | Claude Code looks here for a project's MCP servers. It says: start `python -m docs_impact.mcp_server.server`. |
| `.claude/commands/docs-impact.md` | Claude Code looks here for project slash commands. One line, pointing at `workflow/instructions.md`, plus the list of tools the command may use without asking. |
| `.claude/settings.json` | Claude Code looks here for project hooks. It runs `guard_docs.py` before every file edit. |
| `CLAUDE.md` | A short paragraph telling Claude about the three modes, added to the existing Documentation Update Checklist, plus the docs-impact commands under Common Commands. |
| `README.md` (main) | A "Docs Impact Check" section for developers (modes, setup, how to run it, the automatic check and its API key), entries in Project Structure, and a link to this walkthrough. |
| `pyproject.toml` | Registers the short `docs-impact-apply` command, the same way rag-cli registers `rag-cli`. |
| `.github/workflows/docs-impact.yml` | GitHub only runs workflows from this folder. It runs the check automatically on pull requests (see [Automatic checks on pull requests](#automatic-checks-on-pull-requests)). |

No existing rag-cli code was changed: outside this folder there are only
configuration files and documentation.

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
confidence, so reviewing is quick, and `docs-impact-apply` applies nothing that
isn't marked `approved`. It also refuses to overwrite a section that has changed
since the proposal was written.

## The three modes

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
   With no file named, it uses the current branch's review file. It first
   brings your local `main` up to date with GitHub's (only ever fast-forwarding;
   it stops if your `main` has commits GitHub doesn't). Then it creates
   `docs-updates/<branch>` from that `main`, with one commit, and **switches you
   onto it**, so you're already on the docs branch when it finishes. Check it with
   `git diff main`, then push and open a pull request.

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
  It also checks that the docs branch starts from `main` (never stacked on the
  product branch), that the current branch's review file is used by default, and
  that an existing docs branch gives a clear message instead of a git error.
  Using real git repositories, it checks that an out-of-date local `main` is
  brought up to date first, and that a `main` with unpushed commits stops the run.
- `test_product_diff.py`: tests, styling, build files and docs don't count as
  product changes.
- `test_guard_docs.py`: the hook blocks review-mode docs and allows check-mode docs and everything
  else, run the way Claude Code runs it.
- `test_post_comment.py`: the PR comment carries a marker (so later runs update
  it rather than adding new ones), explains what happened if the check produced
  no review file, and stays under GitHub's size limit.

## Automatic checks on pull requests

The same check also runs by itself on GitHub, so nobody has to remember to type
`/docs-impact`. It's set up in `.github/workflows/docs-impact.yml`.

**When it runs:** when a pull request that changes product code (`src/`,
`backend/` or `frontend/src/`) is opened or gets new commits. PRs that only
change docs or tests don't trigger it. It isn't part of a build or deploy, and
it doesn't block merging. It's a check that comments.

**What happens:**

```
PR opened / updated
  → GitHub starts a fresh, temporary Linux machine and checks out the PR
  → installs rag-cli's dependencies and the MCP SDK
  → runs Claude Code (the Claude Code GitHub Action) with workflow/instructions.md
       Claude starts the same docs-impact MCP server (from .mcp.json) and does
       what /docs-impact does: diff → search → propose → summary
  → post_comment.py posts the review file as one PR comment (updated on each push)
  → the review file is attached to the run as "docs-impact-review"
  → the machine is deleted
```

**Why it's a good demonstration of MCP:** the GitHub Action is a *second
client* using the same server, with no change to the server. Locally the client
is Claude Code in your terminal; here it's Claude Code on a GitHub machine.

**What it's allowed to do:**
- **The workflow** can read the code and comment on the PR, nothing else
  (`contents: read`, `pull-requests: write`).
- **Claude** can only run the diff script, read and search files, and use the
  docs-impact MCP tools. Editing files, committing and pushing are blocked.
- **Claude doesn't post the comment.** A plain step (`post_comment.py`) does,
  so the agent never needs GitHub write access.
- **PRs from forks are skipped,** because GitHub doesn't give them the
  repository's secrets.

**One-time setup:** add your Anthropic API key as a repository secret named
`ANTHROPIC_API_KEY`. Either go to **Settings › Secrets and variables › Actions ›
New repository secret**, or run:

```bash
gh secret set ANTHROPIC_API_KEY   # paste the key when asked; it isn't echoed
```

GitHub stores the key encrypted and never shows it in logs. You don't need to
install the Claude GitHub App: the workflow uses its own GitHub token.

**Approving and applying from a PR comment:** the comment is for reading.
Approving still happens on your machine:

```bash
gh run download <run id> -n docs-impact-review -D docs_impact/reviews/
# edit the file: set each Decision to approved or rejected
docs-impact-apply docs_impact/reviews/<branch>.md
```

The run id is in the link at the bottom of the comment. `docs-impact-apply`
creates the docs branch from `main`, as always.

**Cost and time:** each run uses Anthropic API tokens, similar to a local
`/docs-impact` run. It takes a few minutes, mostly installing dependencies
(PyTorch is installed CPU-only to keep it small, and the search model is cached
between runs).

### First run on GitHub

The first real run was on a demo pull request (#13, closed without merging)
that renamed the Web UI's "LLM Provider" setting to "AI Provider"
([review](reviews/demo-docs-impact-action.md)).

- **It triggered by itself** when the PR changed `frontend/src/`, and every
  step passed.
- **The comment** proposed exactly the two expected updates: the user guide's
  "Configuration Panel" (`review` mode) and the README's "Settings Panel"
  (`check` mode). It left the CLI's "LLM provider" wording alone, because the
  CLI hadn't changed.
- **Time and cost:** 3 minutes 48 seconds in total. Claude took about 42
  seconds over 13 turns, and the rest was setup. The run cost **$0.19** in API
  usage.
- **The MCP server was used, not bypassed.** Claude was blocked from editing
  files, so the review file could only have been written through the
  docs-impact tools. Its structure, including the "Current text" the server
  copies in itself, confirms it.
- **Human approval, end to end:** the review file was downloaded with
  `gh run download`, both proposals were approved, and `docs-impact-apply`
  made one commit on a branch from `main`, changing one line in each of
  `docs/USER_GUIDE.md` and `README.md`. It was discarded afterwards, because the
  demo change wasn't shipping.
- **Fixed after the run:** the review file's "How to approve" note only
  mentioned running `docs-impact-apply` on the current branch. In a PR comment
  the right step is "download, then `docs-impact-apply <file>`", so the note
  now gives both.

## Results on real changes

Each test is one small, real product change on its own branch. I ran
`/docs-impact` on it, reviewed the proposals, and applied the approved ones. The
review file from each run is in [reviews/](reviews/).

| # | Change | Flagged | Right? | Missed | Flagged wrongly |
|---|---|---|---|---|---|
| 1 | New CLI option: `rag-cli query --json` | Querying Documents | Yes | Nothing | Nothing |
| 2 | Changed default: top-k 5 → 8 | Configuration Options, Querying Documents, Web UI Configuration Panel | Yes (3 of 3) | Nothing | Nothing |
| 3 | Renamed Web UI label: Context Chunks → Passages to Retrieve | Web UI Configuration Panel, Web UI Example | Yes (2 of 2) | Screenshot (optional); README.md (not managed yet; fixed with `check` mode) | Nothing |
| 4 | Internal refactor (no user-visible change) | Nothing: "No documentation updates needed" | Yes | Nothing | Nothing |
| 5 | API errors redact API keys (SECURITY.md) | Error Message Security, Verified Safe, Changelog | Yes (2 of 2 expected, plus 1 debatable) | Nothing | Nothing clearly wrong; Verified Safe was a judgement call |
| 6 | Web UI temperature fallback 0.7 → 0.3 | Nothing: "the docs already describe the new behaviour" | Yes | Nothing | Nothing |

**Overall:** across six changes, it found every section that needed updating
(8 of 8) and flagged one extra that was a judgement call. It correctly
reported "no updates needed" for both changes that needed none. Tests 2–6 ran
blind, in a fresh session, against answer keys written in advance. Its one
real miss was outside its reach: a screenshot showing an old label. The
README gap in test 3 was a scope problem, and adding `check` mode fixed it.

### Test 1: a new CLI option

**Change:** `rag-cli query` gained a `--json` flag that prints the answer and
sources as JSON ([review](reviews/test-cli-json-option.md)).

**What it flagged:** one section, **CLI Interface › Querying Documents**
(confidence: high). That section shows an example for every `query` option, so
the new one was missing. The draft added a `--json` example plus a sentence
describing the output fields.

**Considered and correctly left alone:** the Quick Reference command table
(it lists commands, not options), the CLI example walkthrough, and a
SECURITY.md section that uses `rag-cli query` only to test an API key.

**Review:** approved, after editing the draft to drop the extra sentence and
keep only the example, which matches the style of the other options.
`docs-impact-apply` applied the edited text exactly.

**What it taught me:**
- **The reviewer can rewrite, not just accept or reject.** Editing the
  Proposed text in the review file is enough. No special tool is needed.
- **The workflow needed fixes:**
  - The instructions named a Grep tool that the Claude Code session didn't
    have, so the exact-text search needed a permission prompt. Fixed by
    allowing `grep` in the slash command.
  - The apply command was long. Shortened to `docs-impact-apply`.
  - Applying the same review twice crashed with a git error. It now explains
    what to do.
- **Caveat:** the same Claude session wrote the change and ran the check, so it
  knew the intent beyond the diff. Running `/docs-impact` in a fresh session is
  the fairer test.

### Test 2: a changed default, mentioned in passing

**Change:** the default number of chunks retrieved went from 5 to 8, in the
config setting, the CLI's `--top-k` option and the Web UI's fallback
([review](reviews/test-top-k-default.md)). This is the subtle case: the guide
mentions the old default in three places, and only one of them is a settings
table.

**How it was run:** blind. Before the run, I wrote down an answer key of which
sections should and shouldn't be flagged. Then `/docs-impact` ran in a fresh
Claude Code session that saw only the diff.

**What it flagged:** all three sections in the answer key, each with high
confidence and each changing only the number:
- **CLI Interface › Configuration Options**: the `retrieval.top_k` default in
  the settings table.
- **CLI Interface › Querying Documents**: the passing mention, "retrieve 10
  chunks instead of 5".
- **Web UI Interface › Configuration Panel**: "Default: 5" under Context Chunks.

**Considered and correctly left alone:** the `.env` example (`TOP_K_RESULTS=10`),
the CLI and Web UI examples that raise it to 10, and the Troubleshooting tip to
use `--top-k 3`. All are still true.

**Review:** all three approved as drafted.

**What it taught me:**
- **Exact-text search is essential, not a nice extra.** In both runs (an early
  trial and the blind run), semantic search ranked the Web UI section low or
  missed it. The `grep` step found it. The agent's own summary said so: "Semantic
  search missed this section; only grep found it."
- **One small wording quibble.** Proposal 3's reason leads with the Web UI's
  fallback value, but in normal use the default comes from the backend setting.
  The proposed text was right, so it didn't matter here, but reasons are worth
  reading, not just the diff.
- **The workflow needed a fix:** applying the updates stacked the docs branch on
  top of the product branch. `docs-impact-apply` now always starts the docs
  branch from `main`, so doc changes get their own branch.

### Test 3: a renamed label in the web UI

**Change:** the settings slider label "Context Chunks" was renamed to
"Passages to Retrieve" in `SettingsPanel.jsx`
([review](reviews/test-rename-settings-label.md)).

**How it was run:** blind, in a fresh session, against an answer key written
in advance.

**What it flagged:** both sections in the answer key, with high confidence:
- **Web UI Interface › Configuration Panel**: the setting's heading.
- **Examples › Web UI Example: Step-by-Step Workflow**: the passing mention
  in step 4, "Increase 'Context Chunks' to 10".

**Considered and correctly left alone:** the CLI's `retrieval.top_k` and
`--top-k`, which the change doesn't touch. It also noticed that the slider's
hint text still says "chunks", so "chunks" elsewhere in the guide is still
accurate.

**Review:** both approved as drafted. `docs-impact-apply` created
`docs-updates/test-rename-settings-label` from `main`, with one commit and no
product commit underneath. That confirms the branching fix from test 2.

**What it missed:**
- **The screenshot.** `[Screenshot: Settings panel]` would now show the old
  label. The agent can't fix an image, but it could flag it for retaking. A
  help centre full of screenshots would need this.
- **The main README.** `README.md` describes the same Settings Panel and uses
  "Context Chunks" too, but it isn't a managed doc, so the workflow never
  looks at it. That's scope, not a search failure. Fixed after this test by
  adding the three README files to `managed_docs.toml` in the new `check` mode.

### Test 4: a change that needs no doc updates

**Change:** a pure refactor in `src/vector_store.py`. The sum that turns a
search distance into a similarity score moved into its own private helper,
`_distance_to_similarity()`. The formula and results are identical
([review](reviews/test-internal-refactor.md)).

**Why it's a useful test:** the diff script still reports a product change,
so the agent has to decide for itself that nothing is affected. This was also
the first run with the README files in scope (in the new `check` mode), and
they mention similarity in several places: example output showing
`avg similarity: 0.72`, the architecture table and the project structure.

**How it was run:** blind, in a fresh session, against an answer key of
"no updates".

**Result:** no proposals, and a summary saying plainly "No documentation updates
needed". It explained why: the scores, CLI output, API responses,
configuration and project structure are all unchanged. The wider scope didn't
make it over-flag.

**What it taught me:** a check that only ever finds problems isn't
trustworthy. Being able to say "nothing to do, and here's why" is what makes
it safe to run on every change, and the reasoning gives the reviewer something
to check in seconds.

### Test 5: a security change (SECURITY.md)

**Change:** the REST API's error clean-up (`sanitize_error` in
`backend/api/routes.py`) already removed file paths from error messages. It now
also replaces any Anthropic API key (`sk-ant-…`) with `[REDACTED API KEY]`
([review](reviews/test-sanitize-api-keys.md)).

**Why it's a useful test:** it's the first change aimed at SECURITY.md and
the first to touch the API. It also has a trap. The diff contains `sk-ant-`,
and the docs contain about eight example keys (`sk-ant-your-key-here`) in setup
instructions. An exact-text search finds them all, and nearly all are
irrelevant.

**How it was run:** blind, in a fresh session, against an answer key written
in advance.

**What it flagged:**
- **Error Message Security** (confidence: high): now says errors are sanitized
  to "remove sensitive paths and redact API keys", with a before/after example
  and an extra bullet under "This prevents". Expected.
- **Changelog** (confidence: low): a dated entry for the change. Expected,
  although I'd have rated it higher: a security doc's changelog is where this
  belongs.
- **Security Audit Summary › Verified Safe** (confidence: medium): a new row,
  "API key in error messages · SAFE". Not in the answer key. It's accurate, but
  that table records what the original audit verified, so adding to it is a
  judgement call. The agent used exactly that reasoning to skip the neighbouring
  "Fixed Issues" table, so it was slightly inconsistent.

**Considered and correctly left alone:** every example `sk-ant-` key, the
pre-commit key check, and all four other docs. It avoided the trap completely.

**Review:** proposals 1 and 2 approved, and 3 (Changelog) rejected,
deliberately, to test rejection. `docs-impact-apply` applied only the two
approved proposals, on a branch started from `main`. The Changelog was left
unchanged.

**What it taught me:**
- **Confidence levels are useful, but they're the agent's opinion.** Here the
  low-confidence Changelog entry was arguably the most clearly needed (it was
  rejected only to test rejection), and the medium-confidence one was the
  debatable one. Read the reason, not just the rating.
- **Rejection is just as safe as approval.** A rejected proposal is simply
  never applied, and nothing else is needed.

### Test 6: fixing code to match the docs

**Change:** the Web UI's fallback temperature in `ChatInterface.jsx` went from
0.7 to 0.3, to match the backend default
([review](reviews/test-temperature-fallback.md)). This closes the loop on the
drift found while building. The docs were fixed by hand first (the user
guide, then the main README), and then the code was fixed through the
workflow.

**Why it's a useful test:** the docs were already right, so the correct
answer is "nothing to do". The diff contains both 0.7 and 0.3, and the README
has an example API request that sets `"temperature": 0.7` on purpose. A
careless agent could "fix" that example, or even change a default back to 0.7.

**How it was run:** blind, in a fresh session, against an answer key of "no
updates".

**Result:** no proposals. The summary said "No documentation updates needed:
the docs already describe the new behaviour" and listed each place it checked,
quoting the text that already says 0.3. It identified the README's 0.7 as "a
deliberate override, not a default, so it's still correct".

**What it taught me:** the workflow checks what the docs say *after* a change,
not just whether a change happened. When docs and code already agree, it says
so, so running it after a hand fix confirms nothing slipped.

### Beyond code changes: a review started by hand

The GitHub Action added the repo's first CI job that uses an Anthropic API
key, and SECURITY.md didn't say how that key is stored or limited. A workflow
file isn't product code, so the diff script doesn't see it. Instead, the review
was started by hand with the same MCP tools
([review](reviews/security-ci-docs.md)).

- **One proposal:** add a short paragraph to SECURITY.md's "CI/CD Environments"
  section covering where the key is stored, using a separate key with a
  spending limit, why fork PRs are skipped, and the job's limited access.
- **Considered and left alone:** the Verified Safe table and the Changelog,
  for the same reasons as in test 5.
- **Review:** approved, applied with `docs-impact-apply`, and merged.

**What it taught me:** the tools aren't tied to code diffs. Any reason to
update a doc (a new process, a policy change, a support ticket) can go through
the same propose, approve and apply steps, with the same safeguards.

### Found while building

- **Semantic search misses passing mentions.** Searching "change the default
  number of chunks retrieved" finds the configuration table but not "Querying
  Documents", which says `--top-k 10 # instead of 5` in passing. That's why the
  instructions also tell the agent to search for the exact old strings.
- **The guide already had drift that a change-based check can't see.** The Web
  UI's "Configuration Panel" section said the temperature default was 0.7. In
  normal use, the UI loads 0.3 from the backend (`LLM_TEMPERATURE`); 0.7 is only
  a fallback in `ChatInterface.jsx` for when the backend can't be reached. This
  workflow only checks *changes*, so it could never have caught that, and a
  periodic full audit would be a separate job. I fixed it by hand in the user
  guide before the test runs, and later in the main README too, so the tests
  start from accurate docs.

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
- **Automation.** Already built here as a GitHub Action (see
  [Automatic checks on pull requests](#automatic-checks-on-pull-requests)). For a
  help centre, the same trigger could open a draft article revision instead of a
  PR comment.
- **Search.** A larger help centre would need a hosted index, plus exact-match
  search alongside semantic search, for the passing mentions noted above.
