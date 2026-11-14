# Pluggable Single Source of Truth (SSoT) Architecture

Large agent projects usually break down along two extremes: keeping everything in giant prompt files that exceed attention limits, or dumping every document into blind vector search where schema details and chronological state vanish. This architecture separates **Turn-0 working memory** from **canonical durable storage** so the storage engine stays completely swappable.

---

## 1. The Architectural Separation: L1 Cache vs. SSoT

```mermaid
flowchart LR
    T0["Turn-0 Context Window"] --> L1["Tier 1: Local L1 Caches<br/>(state/*.md, <100 lines / <8KB each)"]
    L1 -->|"Read Gate (OCC Check)"| Adapter["Pluggable SSoT Interface"]
    Adapter --> Local["Local Markdown + Git<br/>(ssot/00_STATE_CANON.md)"]
    Adapter --> Obs["Obsidian Vault<br/>(Vault Markdown Notes)"]
    Adapter --> Notion["Notion / Linear / Wiki MCP<br/>(API / MCP Page Read)"]
    Adapter --> SQL["SQLite / PostgreSQL<br/>(Structured Ledger Tables)"]
    Adapter --> Cloud["Cloud Vault / Drive<br/>(e.g. NotebookLM + Google Drive)"]
```

- **Tier 1 (L1 Routing Cache, Always Local):** Small Markdown files in `state/` (`active_sprint.md`, `routing_matrix.md`, plus your registry/profile file). Hard caps (`<=100` lines and `<=8,000` bytes each, checked at startup) prevent context bloat and require zero tool calls at Turn 0.
- **Tier 2 (Pluggable SSoT, Loaded On Demand):** Long-form decisions, project schemas, datasets, and full artifacts live in whatever durable backend fits your stack. L1 caches store concise pointers (file paths, vault note names, SQL table keys, page URLs, or UUIDs) to Tier 2.

---

## 2. How the Optimistic Concurrency (OCC) Invariant Generalizes

NotebookLM and Google Calendar in `claire_hooks.py` are just one concrete implementation of a generic safety rule: **never overwrite shared canonical state unless the current session has read that target state first.**

To adapt the OCC gate in [`core_hooks.py`](../.agents/scripts/core_hooks.py) to another SSoT backend, track session reads in `state/epistemic_manifest.json` under the target resource key before allowing mutations:

| SSoT Backend | Canonical Read Action (`PostToolUse` Tracks Read) | Protected Write Action (`PreToolUse` Verifies Prior Read) | Pointer Format in `state/` |
| :--- | :--- | :--- | :--- |
| **Local Markdown + Git** | `read_file` on `ssot/00_STATE_*.md` or `git show HEAD:ssot/...` | `write_file` / `edit_file` on `ssot/00_STATE_*.md` | Relative POSIX path |
| **Obsidian Vault** | Reading target vault `.md` file via file tool or Obsidian MCP | Writing or appending to target vault `.md` note | Vault note path / heading anchor |
| **Notion / Wiki MCP** | `notion.fetch_page` / API `GET` on canonical page ID | `notion.update_page` / `PATCH` on page ID | Page ID (e.g. Notion UUID) |
| **SQLite / PostgreSQL** | `SELECT` query recording current version/row hash | `INSERT` / `UPDATE` with `WHERE version = ?` | DSN + table/key (`sqlite:///ssot/canon.db`) |
| **Google Drive / NotebookLM** | `gdrive read` or `get_source_content` (`00000000-0000-4000-8000-000000000001`) | Updating Docs/Drive files or NotebookLM sources (`operator@example.com`) | File ID or Notebook/Source UUID |

---

## 3. Swapping Backends Without Breaking Hooks

1. Keep `state/active_sprint.md`, `state/routing_matrix.md`, and `state/archive_decisions.md` in plain Markdown regardless of backend so `SessionStart` line/byte/staleness auditing runs identically across every setup.
2. Point your backend instructions in `routing_matrix.md` to whichever read/write tool owns Tier 2 (standard file reads + Git commits for `local`, MCP calls for `obsidian`/`notion`/`notebooklm`, or SQL CLI calls for `sql`).
3. Keep raw untrusted external drops (`Inbox` exports, scraped web text, incoming emails) out of Tier 2 writes until sanitized and reviewed; preserve the inbound vs. verified-output boundary on disk or in database tables.
