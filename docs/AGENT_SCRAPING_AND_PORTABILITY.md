# Agent Scraping & Platform Portability Guide

The six-workspace reference setup in `workspaces/` and `claire_hooks.py` was built inside Google Antigravity, while the underlying engineering primitives are standard-library Python (`3.9+`) and plain Markdown. Use this guide to translate those primitives to **Claude Code**, **Cursor**, **Codex CLI**, **Windsurf**, **Cline**, or custom Python/TypeScript agent loops.

For automated installation across all platforms out of the box, see [Co-architect-Starter](https://github.com/kntckygentleman/Co-architect-Starter).

---

## 1. Platform Feature Translation Matrix

| Harness Concept | Google Antigravity (Reference) | Claude Code | Cursor | Codex CLI / OpenCode / Generic | Custom Python / TS Agent Loop |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Root Instruction Prompt** | `GEMINI.md` / `SYSTEM_PROMPT.md` | `CLAUDE.md` | `.cursor/rules/*.mdc` (`alwaysApply: true`) | `AGENTS.md` | System message / prompt loader |
| **Pre-Execution Tool Guard** | `.agents/hooks.json` (`PreToolUse`) | `.claude/settings.json` (`PreToolUse`, exit `2` + `hookSpecificOutput`) | `.git/hooks/pre-commit` + CLI check script | Git pre-commit + shell check wrapper | Call `evaluate_base_pre_tool_use()` before dispatching tool |
| **Post-Execution Audit Log** | `.agents/hooks.json` (`PostToolUse`) | `.claude/settings.json` (`PostToolUse`) | Optional post-edit script | Wrap CLI / tool runner | Call `handle_post_tool_use()` after tool returns |
| **Session Startup Audit** | `.agents/hooks.json` (`SessionStart`) | `.claude/settings.json` (`SessionStart`) | Startup task or CLI check | Startup shell check | Call `audit_state_files()` at boot |
| **Isolated Review Subagents** | `define_subagent` / `invoke_subagent` | `Task` / `Agent` read-only subagent | Subagent / background agent | Spawn read-only CLI worker | Spawn separate LLM call without write/MCP tools |
| **Long-Term SSoT Store** | NotebookLM (`get_source_content`) | Any local file, Obsidian, Notion MCP, SQLite, Drive | Any local file or MCP server | Local Markdown + Git (`ssot/*.md`) | DB / file / API matching OCC read gate |

---

## 2. Hook Stdin/Stdout Contract & 25-Line Adapter

[`core_hooks.py`](../.agents/scripts/core_hooks.py) expects an Antigravity-shaped `toolCall` dictionary (`{"toolCall": {"name": "...", "args": {...}}, "lastUserInput": "..."}`). Adapting Claude Code (which sends `tool_name` and `tool_input` JSON on `stdin` and blocks on exit code `2` or `hookSpecificOutput.permissionDecision == "deny"`) takes a small normalization wrapper:

```python
import json, sys
from core_hooks import evaluate_base_pre_tool_use

TOOL_MAP = {
    "Write": lambda ti: ("write_file", {"Path": ti.get("file_path", ""), "Content": ti.get("content", "")}),
    "Edit": lambda ti: ("edit_file", {"Path": ti.get("file_path", ""), "Replacement": ti.get("new_string", "")}),
    "Bash": lambda ti: ("run_command", {"CommandLine": ti.get("command", "")}),
    "WebFetch": lambda ti: ("read_url_content", {"Url": ti.get("url", "")}),
}

raw = json.load(sys.stdin)
t_name = raw.get("tool_name", "")
mapped_name, mapped_args = TOOL_MAP.get(t_name, lambda ti: (t_name, ti))(raw.get("tool_input") or {})
decision = evaluate_base_pre_tool_use(
    {"toolCall": {"name": mapped_name, "args": mapped_args}, "lastUserInput": raw.get("prompt", "")},
    workspace_root=".",
    locked_paths=set(),
    locked_rel_paths=("SYSTEM_PROMPT.md", "CLAUDE.md", "AGENTS.md"),
    debug_phrase="[Architect Debug Mode]",
)
if decision.get("decision") == "deny":
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": decision["reason"]}}))
    sys.exit(2)
```

*(Co-architect-Starter ships a built-in normalizer handling `Write`, `Edit`, `MultiEdit`, `Read`, `Bash`, `Task`, `Agent`, `WebSearch`, `WebFetch`, and `mcp__*` natively in `core_hooks.py`.)*

---

## 3. Four Standalone Extraction Recipes

### Recipe 1: Safety, Anti-Slop, & Audit Hooks Only
- **Take:** `.agents/scripts/core_hooks.py`, `.agents/rules/human-voice.md`, `.agents/scripts/audit_log.py`.
- **Skip:** `claire_hooks.py`, `beeper-sms-triage/`, `workspaces/`, Kortex UUID tables.
- **Outcome:** Deterministic write-time rejection of hidden Unicode (`U+E0000..U+E007F`), em/en dashes, contrast formulas, `.env` shell reads, and core config edits, plus a tamper-evident SHA-256 `state/audit_log.jsonl` ledger.

### Recipe 2: Adversarial `/council` & `/iterate` Critique Loop
- **Take:** `.agents/skills/council/`, `.agents/skills/iterate/`.
- **Adapt:** Map `define_subagent`/`invoke_subagent` to read-only `Task`/`Agent` workers (Claude Code), sub-prompts without write tools (LangGraph/CrewAI), or clean subprocess calls. Preserve two constraints: (a) keep the 150-word anonymized Bailiff Brief stripped of user history, and (b) keep the 125-word plain-paragraph response cap per seat.

### Recipe 3: Two-Tier Memory Hydration & Pluggable SSoT
- **Take:** `.agents/rules/state-hydration-example.md`, line/byte caps in `audit_state_files()`, and the SSoT adapter rules in [`PLUGGABLE_SSOT_ARCHITECTURE.md`](PLUGGABLE_SSOT_ARCHITECTURE.md).
- **Adapt:** Replace NotebookLM UUID lookups with plain `ssot/00_STATE_PROJECT_CANON.md`, an Obsidian vault note, Notion MCP pages, or SQLite queries while retaining `state/*.md` `<100`-line caches at Turn 0.

### Recipe 4: Cognitive Counterweight Prompts
- **Take:** Structural pattern in `workspaces/01..06` (baseline profile -> explicit counterweight functions -> Two-Volley Debate Cap -> `Observed Reality > Typology Heuristic` precedence rule).
- **Adapt:** Swap out domain-specific constraints (quant trade gates, biometric recency windows, SMS triage) for your own project gates while keeping numeric cutoffs enforced in Python hooks rather than prose alone.
