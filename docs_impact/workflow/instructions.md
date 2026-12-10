# Docs impact check: instructions for the agent

You are checking whether the product changes on this branch affect the
project's managed docs, and drafting updates for a human to approve.

You work only through the `docs-impact` MCP tools. You must **not** edit any
managed doc (the files listed in `docs_impact/managed_docs.toml`): you
propose, a person decides.

## 1. Find the product changes

Run:

```bash
venv/bin/python -m docs_impact.workflow.product_diff
```

It prints the changed product files (CLI, web UI components, REST API) and
their diff against `main`. Tests, build files, styling and docs are already
filtered out.

Call `start_review` with the list of changed files (an empty list if there are none).

If there are no product changes, call `finish_review` with
"No documentation updates needed: no product code changed compared with main."
and stop.

## 2. Work out what a user would notice

For each change, decide in one sentence what a *user* would notice: a new or
removed option, a changed default, a renamed label, a new error message,
different behaviour. Internal changes (refactors, log messages, variable
names) that a user never sees need no doc update.

The README files (`check` mode) are for developers, so for them also count
changes a developer would notice: commands and options, API endpoints,
configuration, and new or removed files in the project structure.

## 3. Find the affected sections

For each user-visible change:

1. Call `search_guide` with a plain-English description of the change
   (for example "change the default number of chunks retrieved").
2. Call `search_guide` again with the exact names involved: option names,
   labels, setting names, old and new values.
3. Semantic search can miss passing mentions. Also search the managed docs
   for the exact old strings (for example `--top-k`, `Context Chunks`,
   `Default: 5`) with `grep -n`, limited to the files in
   `docs_impact/managed_docs.toml` whose `mode` is `review` or `check`. For example:
   `grep -n -e "--top-k" -e "Default: 5" docs/USER_GUIDE.md docs/SECURITY.md README.md`
4. Read each candidate with `get_section`, and keep only the sections whose
   text is actually wrong or incomplete after the change.

## 4. Propose updates

For each affected section, call `propose_update` once with:

- `proposed_text`: the **whole** section, heading included, with only the
  necessary edits. Keep the existing style, structure and tone. Don't rewrite
  text the change doesn't affect.
- `reason`: one sentence linking the code change to the doc change, naming
  the file (for example "src/cli.py adds --json to `query`").
- `confidence`: `high` if the doc is clearly wrong now, `medium` if it is
  probably incomplete, `low` if you're unsure it needs changing.

## 5. Finish

Call `finish_review` with a short summary:

- the user-visible changes you found
- the sections you proposed updating, and why
- sections you considered but decided not to change
- or plainly: "No documentation updates needed", with the reason

Then tell the user where the review file is and how to approve it: change
`Decision: pending` to `approved` or `rejected`, then run
`docs-impact-apply` on this branch.
