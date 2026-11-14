# AGENT EXTRACTION & ADAPTATION GUIDE

This file gives coding agents (**Claude Code**, **Cursor**, **Codex CLI**, **Windsurf**, **Cline**, **OpenCode**, **Google Antigravity**, and custom agent frameworks) direct instructions for reusing parts of this repository cleanly without importing Antigravity-specific wiring or NotebookLM assumptions.

Wait: if you want a pre-built, platform-agnostic workspace template instead of extracting modules by hand, use [`Co-architect-Starter`](https://github.com/kntckygentleman/Co-architect-Starter) and run `python3 bootstrap.py build --platform all --ssot local`.

---

## 1. Separate Portable Primitives from Reference Fixtures

This repository contains two distinct layers:

1. **Portable Primitives (Safe to Extract Anywhere):**
   - Deterministic Python hooks: `.agents/scripts/core_hooks.py` (anti-slop regexes, hidden Unicode & stored prompt-injection scanner, core file/shell lock evaluator, CaMeL taint tracker, cross-platform file locking via `fcntl` / `msvcrt`, SHA-256 hash-chained `audit_log.jsonl`).
   - Provenance & telemetry CLI: `.agents/scripts/audit_log.py`.
   - Editorial prose constraints: `.agents/rules/human-voice.md`.
   - Adversarial critique skills: `.agents/skills/council/` and `.agents/skills/iterate/`.
   - Two-Tier memory architecture: small Turn-0 Markdown caches (`state/*.md`, `<100` lines each) backed by an external Single Source of Truth (`docs/PLUGGABLE_SSOT_ARCHITECTURE.md`).

2. **Reference Deployment Fixtures (Do Not Copy Blindly):**
   - `claire_hooks.py`, `beeper-sms-triage/`, `agent-scaffolder/`, `workspaces/01..06`, and hardcoded UUIDs in `state/` (`00000000-0000-4000-8000-000000000001`..`012`) illustrate one six-workspace Antigravity + NotebookLM deployment. Treat those files as worked examples, not required dependencies.

---

## 2. Choose Your Extraction Recipe

Follow [docs/AGENT_SCRAPING_AND_PORTABILITY.md](docs/AGENT_SCRAPING_AND_PORTABILITY.md) to select one of four extraction recipes:
- **Recipe 1 (Hooks & Safety Gates):** Port `lint_markdown_slop`, `lint_security_payload`, core file locks, and SHA-256 audit logging via a 25-line payload adapter (`tool_name`/`tool_input` for Claude Code, CLI pre-commit checks for Cursor/Codex/Windsurf).
- **Recipe 2 (Adversarial `/council` & `/iterate`):** Adapt the 7-seat Veil-of-Ignorance Council and `iterate_stage.py` clean-room staging sandbox to your runtime's subagent tool (`Task`/`Agent` in Claude Code, custom workers in CrewAI/LangGraph/AutoGen).
- **Recipe 3 (Pluggable SSoT Memory):** Pair compact `state/*.md` caches (`<=8,000` bytes each) with **Local Markdown + Git**, **Obsidian**, **Notion MCP**, **SQLite/Postgres**, **Google Drive**, or **NotebookLM** (`docs/PLUGGABLE_SSOT_ARCHITECTURE.md`).
- **Recipe 4 (Cognitive Counterweight Prompts):** Use the persona pairing structure without coupling to specific domain workflows.

---

## 3. Repository Rules When Contributing or Testing

- Keep all Markdown and `.txt` documentation compliant with `.agents/rules/human-voice.md` (zero em dashes, zero en dashes, zero banned filler terms, zero negative-positive contrast formulas).
- Never add real emails, hardcoded user home directory paths, non-placeholder UUIDs, or personal telemetry into repository files.
- Verify everything after edits by running:
  ```bash
  python3 -m unittest discover -s tests -v
  python3 -m unittest discover -s .agents/skills/iterate/tests -v
  ```
