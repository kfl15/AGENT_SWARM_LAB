# Source Registry Agent — Plan and progress

[Lab plan](../plan&progress.md) · [Bank data](../0_DATA/planandprogress.md) · [Earlier lessons and handover](plann&prrogress.md) · [Reference notes](SOURCE_REGISTRY_NOTES.md)

## Goal

Give the Supervisor an approved catalog of bank sources. Each entry needs a stable ID, relative path, type, fingerprint, availability and extraction method. Include tables and columns for SQLite. Let search and database specialists fetch the evidence they need separately.

## Next lesson

Start with a read-only Python inventory of `../0_DATA/documents` and `../0_DATA/databases` from this folder. Resolve paths relative to the script. Print sorted names, suffixes and the role of each file. Expect nine documents, one SQLite file and one schema note. Keep the existing `sample_files/` demo intact. Stop after inspecting the list together.

## Current prototype

- [x] Scan sample files through MCP and validate the returned list in [real_agent.py](real_agent.py).
- [x] Detect additions, edits and deletions by fingerprint, reuse summaries and prepare a JSON proposal in [workflow.py](workflow.py).
- [x] Support a human decision, saved workflow status, tracing and [resuming a pending approval](resume.py) with a freshness check.
- [x] Report the workflow outcome separately from scan completion. A rejected save and invalid action were tested previously.
- [ ] Check approval and save through `real_agent.py` in an isolated copy, then repeat for no changes. The ignored registry did not come with the clone.
- [ ] Handle a failed MCP call, invalid result, model failure and exhausted step limit with explicit terminal states. Check that a failed scan never triggers a save.

## From sample scanner to bank agent

1. **Discovery** — Expose the inventory through a restricted MCP tool. Validate paths against approved roots. Use one validated scan for planning and proposal creation. Recheck freshness at approval.
2. **Extraction** — Add TXT and Markdown, text PDF and scanned PDF detection in small lessons. Record when OCR is required. Inspect the SQLite schema read-only without copying applicant rows into the catalog.
3. **Planning and memory** — Let the plan control scan, inspect, compare, propose and finish. Keep task state separate from durable catalog entries. Keep the sample and bank registries separate.
4. **Verification** — Test same-size edits, deletions, duplicate IDs, stale proposals, unreadable files and a denied path. Review size and file limits for each format. Never interpret an unavailable folder as approval to remove every entry.
5. **Handoff** — Return catalog version, changed IDs, failures and approval status to the Supervisor. Trigger reindexing only for approved changes. An optional Excel export can follow.

**Done when** a first run can propose the bank catalog, rejection preserves the existing version, approval publishes it and an unchanged run avoids redundant summaries. A stale proposal cannot be saved.

## Log

- **2026-12-17 to 19** — The [original log](plann&prrogress.md) records the sample exercises and earlier tests. Its machine paths and model inventory are historical.
- **2026-12-22** — Confirmed the current entry point launches a second scan in the workflow. Ran `python mcp_client.py` in the shared environment and saw nine sample names. The full model-driven loop awaits the chat model listed in the [lab checkpoint](../plan&progress.md).
