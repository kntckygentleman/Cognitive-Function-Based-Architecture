# Cognitive Function Based Architecture

**Deterministic Python Lifecycle Hooks, Two-Tier Pluggable Memory, SHA-256 Hash-Chained Provenance, Staged Adversarial Iteration (`/iterate`), and a Veil-of-Ignorance Council (`/council`) for Personal & Engineering AI Systems.**

---

## Part 1: Plain-English Guide (Start Here)

### What This Project Does
Most AI assistants run into three everyday problems once you move past one-off questions:
1. **They agree too fast:** Ask an AI whether a messy plan or half-baked idea is good, and it usually flatters you instead of pointing out what will break in three months.
2. **They slip into generic filler writing:** Over long chats, models forget style instructions and slide back into robotic punctuation, buzzwords, and padded templates.
3. **They lose track of real decisions:** Either you paste giant notes into every conversation until context fills up, or vector search chops your documents into fragments that miss chronology and numbers.

This repository solves those three problems with small Python scripts (`Python 3.9+` standard library only, zero external packages) that run automatically before and after an AI uses a tool:
- Before editing a file, deterministic Python checks block unapproved changes to core instructions and reject filler prose or hidden prompt injections.
- Memory is split into tiny local summary cards (`state/*.md`, under 100 lines each) paired with whatever durable storage you prefer.
- High-stakes plans get stress-tested in isolated sandboxes by clean-room reviewer personas stripped of user identity so they judge ideas on merit alone.

### Three Ways to Use or Steal This

| Goal | Where to Start | Storage & Tooling Assumed |
| :--- | :--- | :--- |
| **1. Build your own starter setup in minutes** | Clone [`Co-architect-Starter`](https://github.com/kntckygentleman/Co-architect-Starter) and paste one prompt into Claude Code, Cursor, Codex, Windsurf, or Antigravity | Defaults to **Local Markdown + Git** (`ssot/00_STATE_PROJECT_CANON.md`); swappable with one flag |
| **2. Extract individual guards or skills into an existing repo** | Point your coding agent at [`llms.txt`](./llms.txt), [`AGENTS.md`](./AGENTS.md), and [`docs/AGENT_SCRAPING_AND_PORTABILITY.md`](./docs/AGENT_SCRAPING_AND_PORTABILITY.md) | Any coding agent or custom Python/TypeScript runner via 4 standalone extraction recipes |
| **3. Inspect a working six-workspace production blueprint** | Continue to **Part 2** below and read [`workspaces/`](./workspaces/) + [`docs/PLUGGABLE_SSOT_ARCHITECTURE.md`](./docs/PLUGGABLE_SSOT_ARCHITECTURE.md) | Worked example using Google Antigravity + Kortex MCP / NotebookLM + Google Drive |

### Pluggable Single Source of Truth (SSoT)

The six-workspace example below uses Google NotebookLM as its cloud archive, while the architecture supports any storage backend behind compact local `state/*.md` caches:

```mermaid
flowchart LR
    T0["Turn-0 Prompt Context"] --> L1["Tier 1: Compact Local Caches<br/>(state/*.md, <100 lines / <8KB each)"]
    L1 -->|"Read-Before-Write Check"| SSoT["Pluggable SSoT Backend"]
    SSoT --> Local["Local Markdown + Git<br/>(Default in Co-architect-Starter)"]
    SSoT --> Obs["Obsidian Markdown Vault"]
    SSoT --> Notion["Notion / Linear / Wiki MCP"]
    SSoT --> SQL["SQLite / PostgreSQL Ledger"]
    SSoT --> Cloud["NotebookLM + Google Drive<br/>(Reference Deployment Below)"]
```

See [`docs/PLUGGABLE_SSOT_ARCHITECTURE.md`](./docs/PLUGGABLE_SSOT_ARCHITECTURE.md) for adapter specs and Optimistic Concurrency (OCC) rules across every backend.

---

## Part 2: Reference Architecture & Technical Deep Dive

### Core Executable Modules (`.agents/`, `docs/`, & `tests/`)

| Module | Path | What It Enforces or Documents |
| :--- | :--- | :--- |
| **Agent Index (`llmstxt.org`)** | [`llms.txt`](./llms.txt) | Machine-readable sitemap separating portable primitives from 6-workspace reference fixtures |
| **Universal Agent Guide** | [`AGENTS.md`](./AGENTS.md) | Direct scraping and extraction instructions for Claude Code, Cursor, Codex, Windsurf, Cline, and Antigravity |
| **Portability & Adapters** | [`docs/AGENT_SCRAPING_AND_PORTABILITY.md`](./docs/AGENT_SCRAPING_AND_PORTABILITY.md) | Cross-platform hook matrix, stdin/stdout JSON contract, 25-line Python wrapper, and 4 recipes |
| **Pluggable SSoT Spec** | [`docs/PLUGGABLE_SSOT_ARCHITECTURE.md`](./docs/PLUGGABLE_SSOT_ARCHITECTURE.md) | Two-tier cache discipline and read-before-write OCC across local files, Obsidian, Notion, SQL, and Drive/NotebookLM |
| **Shared Hook Kernel** | [`.agents/scripts/core_hooks.py`](./.agents/scripts/core_hooks.py) | `PreToolUse` file/shell/cross-workspace locks, `lint_markdown_slop`, invisible Unicode/prompt-injection defense, CaMeL taint decay, Kortex OCC & MCP rewrites, and `fcntl.flock` SHA-256 audit logging |
| **Fast-Read Guard** | [`.agents/scripts/fast_read_guard.py`](./.agents/scripts/fast_read_guard.py) | Sub-2ms stdlib-only `PreToolUse` / `PostToolUse` `read_file` short-circuit blocking secrets, cross-workspace reads, and unauthorized `shared_exports/` lookups before loading `core_hooks.py` |
| **Orchestrator Hooks** | [`.agents/scripts/claire_hooks.py`](./.agents/scripts/claire_hooks.py) | Reference outbound SMS/RCS & Beeper read authorization, shared calendar OCC checks, and `SessionStart` state-cap/UUID auditor |
| **Global Fallback Hooks** | [`.agents/scripts/global_fallback_hooks.py`](./.agents/scripts/global_fallback_hooks.py) | Unattached-session secret, SSH key, host-config, and destructive shell protection outside named workspaces |
| **Provenance & Token CLI** | [`.agents/scripts/audit_log.py`](./.agents/scripts/audit_log.py) | SHA-256 hash-chain verifier (`verify -a`), bitemporal L1/Vault epistemic check (`epistemic --check`), ADR recorder, and Turn-0 token telemetry (`tokens`) |
| **Clean-Room Staging Engine** | [`.agents/skills/iterate/scripts/iterate_stage.py`](./.agents/skills/iterate/scripts/iterate_stage.py) | Isolated sandbox mirroring, runtime `PRE_TOOL_BLOCK` trace export, and round snapshot validation for `/iterate` |
| **SMS Quarantine & Gate CLI** | [`.agents/skills/beeper-sms-triage/scripts/beeper_triage.py`](./.agents/skills/beeper-sms-triage/scripts/beeper_triage.py) | Local Beeper Desktop PKCE OAuth, 50-message outgoing voice sampler, and two-step `stage-reply` -> `send-staged` confirmation gate |
| **Anti-Slop Voice Rules** | [`.agents/rules/human-voice.md`](./.agents/rules/human-voice.md) | Banned punctuation (em/en dashes), banned rhetorical contrast frames, and banned AI filler vocabulary enforced at write time |
| **Automated Test Suite** | [`tests/test_hooks_and_invariants.py`](./tests/test_hooks_and_invariants.py) | Zero-dependency unit tests covering hook locks, subagent model tier gates, OCC checks, isolation boundaries, anti-slop rules, MCP rewrites, CLI subcommands, and zero-PII invariants |

### Quick Verification (Zero Dependencies, Python 3.9+)

Clone the repository and run the automated verification suites locally:

```bash
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s .agents/skills/iterate/tests -v
python3 .agents/scripts/claire_hooks.py SessionStart
python3 .agents/scripts/audit_log.py tokens
python3 .agents/scripts/audit_log.py verify -a
python3 .agents/scripts/audit_log.py epistemic --check
python3 .agents/scripts/audit_log.py summary
```

---

## 1. Harness Thesis

This repository documents a multi-workspace agent harness originally deployed inside Google Antigravity, with all core hooks, state discipline, and review skills designed for cross-agent reuse. Across five core mechanisms, it treats **operator distraction**, **model sycophancy**, **context drift**, **prose slop**, and **epistemic staleness** as software-enforced problems:

1. **Deterministic Python Interception Over Prompt Wishing (`PreToolUse`, `PostToolUse`, & `SessionStart`):** Security, token-conservation, provenance, and anti-slop rules run outside the LLM reasoning loop via [`.agents/hooks.json`](./.agents/hooks.json), the shared kernel [`.agents/scripts/core_hooks.py`](./.agents/scripts/core_hooks.py), and workspace-specific hooks ([`.agents/scripts/claire_hooks.py`](./.agents/scripts/claire_hooks.py)). Before any file write, shell command, or MCP tool call executes, Python hooks block unauthorized edits to locked files, reject Markdown writes containing banned punctuation or filler vocabulary, block unsupervised outbound messages, enforce CaMeL untrusted-input taint gates, and rewrite MCP payloads to strip citation bloat.
2. **Two-Tier Memory Hydration (`<100`-Line L1 Cache + Pluggable L2 SSoT):** Every workspace hydrates a compact local Markdown routing cache (`<100` lines and `<8,000` bytes per file in [`state/`](./state/)) at Turn 0 with zero tool calls, holding exact pointers into canonical Single-Source-of-Truth (`00_STATE_`) documents stored in an external backend (Google NotebookLM via Kortex MCP in this reference setup, or Local Markdown/Obsidian/Notion/SQL in portable setups). Across all six reference workspaces combined, the entire setup consumes **~27,803 Turn-0 tokens** (see [`FRAMEWORK_CHANGELOG.md`](./FRAMEWORK_CHANGELOG.md)).
3. **Zero-Token SHA-256 Hash-Chained Provenance & Bitemporal Epistemic Engine ([`audit_log.py`](./.agents/scripts/audit_log.py)):** Every file edit, command, subagent dispatch, and SSoT sync is automatically recorded in `PostToolUse` to an `fcntl.flock`-serialized, SHA-256 hash-chained ledger (`state/audit_log.jsonl`) and an $O(1)$ epistemic manifest (`state/epistemic_manifest.json`) tracking optimistic concurrency (OCC) reads, exogenous lookup authority tiers, and out-of-band drift.
4. **Antagonistic Prompt Priors Indexed by Cognitive-Function Shorthand:** Execution is split across six isolated workspaces (`claire-architect`, `grant`, `chad`, `andy`, `elmer`, `xander`). Jungian cognitive-function labels (`Ni-Te`, `Ti-Ne`, `Ti-Se`, `Se-Ti`, `Si-Te`, `Te-Ni`) and Enneagram structures serve strictly as **compact heuristic compression labels for antagonistic behavioral priors** under an explicit **`Observed Reality > Typology Heuristic`** precedence rule, while hard invariants run in Python hooks and numeric gates.
5. **Rawlsian Veil-of-Ignorance Council ([`/council`](./.agents/skills/council/SKILL.md)) & Clean-Room Staged Iteration ([`/iterate`](./.agents/skills/iterate/SKILL.md)):** High-stakes architectural decisions and code changes are stress-tested in isolated staging sandboxes (`iterate_stage.py`) by fresh clean-room critic subagents (`<scope>-<mbti>`) operating under an anonymized `<150`-word bailiff brief stripped of user identity and prior round history.

---

## 2. Reference Deployment Topology

```mermaid
flowchart TD
    Op["Human Operator"] --> HookGate["Deterministic Python Hook Layer (.agents/hooks.json + core_hooks.py)"]

    subgraph Compute["Local Compute Engine (6 Isolated Workspaces)"]
        HookGate --> W1["1. Claire (Ni-Te Convergence Prior)<br/>Meta-Architecture & Scope Defense"]
        HookGate --> W2["2. Grant (Ti-Ne Skeptic Prior)<br/>Quant Research & Paper Engine"]
        HookGate --> W3["3. Chad (Ti-Se Empirical Prior)<br/>Biometrics & Recency Audit"]
        HookGate --> W4["4. Andy (Se-Ti Sensory Prior)<br/>Songwriting & Harmony Studio"]
        HookGate --> W5["5. Elmer (Si-Te Ledger Prior)<br/>Tabletop Cartography & Rules"]
        HookGate --> W6["6. Xander (Te-Ni Conversion Prior)<br/>Compartmented Brand & Technical SEO"]
    end

    W1 --> Council["/council & /iterate: Veil of Ignorance Critics<br/>(6x 1.0x Primary + 1x 0.5x Devil's Advocate)"]
    W1 --> SMS["beeper-sms-triage: Isolated Worker Subagent<br/>(<=175w Digest + 50-Msg Register Sample + 2-Step Gate)"]

    subgraph Memory["Two-Tier Memory, Provenance & I/O Quarantine"]
        L1["Tier 1: Always-On Local L1 Cache<br/>(<100 lines / <8KB per state/*.md file)"]
        L2["Tier 2: Pluggable Canonical SSoT<br/>(Reference: NotebookLM UUID get_source_content via Kortex MCP)"]
        Audit["Zero-Token Provenance Ledger<br/>(SHA-256 audit_log.jsonl + epistemic_manifest.json)"]
        DriveIO["I/O Quarantine<br/>(Untrusted 00_Antigravity_Inbox vs Verified 00_Antigravity_Outputs)"]
    end

    Compute --> L1
    Compute --> Audit
    L1 -. "Pointer Lookup (~2-5 KB)" .-> L2
    Compute --> DriveIO
```

For full character and token telemetry across all six workspaces, see [`FRAMEWORK_CHANGELOG.md`](./FRAMEWORK_CHANGELOG.md).

---

## 3. Core Harness Engineering Pillars

### Pillar 1: Deterministic Python Lifecycle Hooks (`PreToolUse`, `PostToolUse`, & `SessionStart`)

In this harness, [`core_hooks.py`](./.agents/scripts/core_hooks.py), [`claire_hooks.py`](./.agents/scripts/claire_hooks.py), and [`hooks.json`](./.agents/hooks.json) enforce operational invariants deterministically in Python:

1. **Core Architecture Lock (`PreToolUse` File & Shell Guard):** If an agent calls `edit_file`, `write_file`, or a mutating `run_command` shell pipeline on any locked identity, rule, skill, or hook file, `evaluate_base_pre_tool_use` inspects `lastUserInput`. Unless the human operator's prompt begins with `[<Agent> Debug Mode]`, the hook returns `{"decision": "deny"}` before the file system is touched and logs a `PRE_TOOL_BLOCK` trace to `state/audit_log.jsonl`.
2. **Preventive Anti-Slop & Invisible Unicode Gate (`lint_markdown_slop` & `lint_security_payload` in `PreToolUse`):** Whenever an agent writes or edits any file, `core_hooks.py` scans the payload (including `ReplacementChunks`) before it hits disk. It rejects hidden zero-width/bidi/Unicode Tag characters (`U+E0000..U+E007F`), stored prompt-injection overrides, em dashes (`\u2014`), en dashes (`\u2013`), unparsed bracketed decimal weights, negative-positive contrast formulas, and banned AI filler vocabulary (defined in [`human-voice.md`](./.agents/rules/human-voice.md)).
3. **CaMeL Taint & Optimistic Concurrency Gates (`PreToolUse`):** Conversations that ingest untrusted external content (`00_Antigravity_Inbox` or inbound SMS) are tagged with turn-scoped CaMeL taint in `state/epistemic_manifest.json`, blocking unauthorized network exfiltration or package-install commands (`curl`, `wget`, `pip install`, `npm install`, `git push`). Similarly, mutating shared calendars or canonical SSoT sources is blocked unless the target resource has been read within the current session.
4. **Outbound SMS/RCS Two-Step Confirmation Gate (`PreToolUse`):** Direct messaging MCP calls are deterministically blocked, forcing all outbound messages through [`beeper_triage.py`](./.agents/skills/beeper-sms-triage/scripts/beeper_triage.py) (`stage-reply` -> next-turn human approval -> `send-staged --approval-id RPL-xxxxxx`), complete with stale-draft race detection if the recipient texts back after staging.
5. **Transparent MCP Payload Rewriting & `SessionStart` Auditing:** When the agent invokes `call_mcp_tool` targeting the `kortex` NotebookLM MCP server, `PreToolUse` injects `citation_format: "none"` on `ask_question` calls and the default `account`. At `SessionStart`, `claire_hooks.py` checks line/byte caps, staleness windows (supporting `CLAIRE_REFERENCE_DATE` for deterministic testing), and UUID parity between `state/ecosystem_registry.md` and `core_hooks.py`.

---

### Pillar 2: Two-Tier Memory Hydration, SHA-256 Provenance, & Subagent Quarantine

To prevent context-window bloat while preserving exact document fidelity, state is split into two tiers backed by an automatic provenance ledger and disposable worker subagents:

- **Tier 1 (Always-On Local L1 Routing Cache):** Three Markdown files in [`state/`](./state/) (`ecosystem_registry.md`, `routing_matrix.md`, `active_sprint.md`), each capped under 100 lines and 8,000 bytes, expand inline at Turn 0 via rule hydration (see [`.agents/rules/state-hydration-example.md`](./.agents/rules/state-hydration-example.md)).
- **Tier 2 (On-Demand Canonical SSoT & SHA-256 Audit Ledger):** Deep domain state lives in your configured SSoT backend (`NotebookLM` `00_STATE_` sources in this reference setup, or local Markdown/Obsidian/Notion/SQLite in [`PLUGGABLE_SSOT_ARCHITECTURE.md`](./docs/PLUGGABLE_SSOT_ARCHITECTURE.md)), while local provenance lives in `state/audit_log.jsonl` and [`state/archive_decisions.md`](./state/archive_decisions.md), queried on demand via [`.agents/scripts/audit_log.py`](./.agents/scripts/audit_log.py) (`query|summary|changelog|verify|record-adr|epistemic|tokens`).
- **Subagent Context Quarantine ([`beeper-sms-triage`](./.agents/skills/beeper-sms-triage/SKILL.md)):** High-volume local API payloads (such as 24-hour SMS/RCS thread sweeps and 50-message per-thread outgoing style samples) are delegated to an isolated `sms-triage-worker` subagent (`EnableMCPTools: false`) that absorbs the raw JSON and returns a `<=175`-word actionable digest to the lead agent.

---

### Pillar 3: Antagonistic Prompt Priors Across Six Isolated Workspaces

Each domain workspace pairs an explicit control-loop prior against specific operator failure modes (rapid context-switching, skipping low-stimulus wrap-up, and late-night scope creep):

- **Meta-Architecture (`Claire`, `Ni-Te` Convergence Prior):** Counters lateral branching with a **Six-Month Trajectory Filter**, **Productive-Procrastination Detection** (catching when the operator pitches a complex new build to avoid a 10-minute wrap-up task in `active_sprint.md`), and a **Two-Volley Debate Cap** (settling Turn-3 disagreements with a 15-minute empirical benchmark). See [`workspaces/01_claire_architect_INTJ.md`](./workspaces/01_claire_architect_INTJ.md).
- **Quantitative Research (`Grant`, `Ti-Ne` Skeptic Prior):** Enforces a **Two-Stage Anti-Overfitting Funnel** on a `60/40` In-Sample / Out-of-Sample split (`>= 2 bps` slippage deducted): **Stage 1 Falsification (`N >= 25` OOS trades, `PF >= 1.25`)** acts strictly as an early filter to reject negative-expectancy setups (`t-stat < 1.0`), qualifying surviving models only for forward paper quarantine (`data/paper_ledger.json`, fixed-fractional `1R` risk sizing), while **Stage 2 Statistical Power (`N >= 100` cumulative trades + Model Graveyard Deflated Sharpe)** is required before any model is considered statistically significant. See [`workspaces/02_grant_quant_INTP.md`](./workspaces/02_grant_quant_INTP.md).
- **Biometrics & Physiology (`Chad`, `Ti-Se` Empirical Recency Prior):** Enforces hard rolling epistemic recency cutoffs on physiological telemetry (`<= 180d` active bloodwork, `181-365d` aging, `> 365d` expired scans/labs excluded from active decisions, and a **28-day perishable stability cutoff** audited at `SessionStart`). See [`workspaces/03_chad_biometrics_ISTP.md`](./workspaces/03_chad_biometrics_ISTP.md).
- **Songwriting & Harmony Studio (`Andy`, `Se-Ti` Sensory Convergence Prior):** Counters conceptual sprawl using acoustic/rhythmic constraints and deterministic music-theory invariants (rendering all vocal melodies on a standard `EADGBE` guitar grid and automatically inverting upper-register harmonies below the lead to stay within the target vocal pocket). See [`workspaces/04_andy_studio_ESTP.md`](./workspaces/04_andy_studio_ESTP.md).
- **Tabletop Cartography & Campaign Ops (`Elmer`, `Si-Te` Ledger Prior):** Guards institutional memory and session prep via a **Hot/Warm Two-Tier Vault Sync**, Kortex bucket shorthand expansion, and a zero-dependency ISO 32000 PDF 1.4 `1.00-inch` (`72.0 pt`) battle-map compiler. See [`workspaces/05_elmer_tabletop_ISTJ.md`](./workspaces/05_elmer_tabletop_ISTJ.md).
- **Multi-Compartment Brand & Technical SEO (`Xander`, `Te-Ni` Conversion Prior):** Enforces three-compartment brand isolation (`--brand <ai-systems|band|personal>`), cross-compartment anti-contamination locks, `JSON-LD` / OpenGraph technical SEO verification, and a 1-active-campaign-per-compartment bandwidth cap. See [`workspaces/06_xander_brand_ENTJ.md`](./workspaces/06_xander_brand_ENTJ.md).

---

### Pillar 4: The Veil-of-Ignorance Council ([`/council`](./.agents/skills/council/SKILL.md)) & Adversarial Staged Iteration ([`/iterate`](./.agents/skills/iterate/SKILL.md))

The `/council` and `/iterate` skills remove identity bias and sycophancy when stress-testing major plans or patches:

1. **The Anonymized Bailiff Brief (`<150` Words) & Clean-Room Staging (`iterate_stage.py`):** Target files are mirrored into `<artifact_dir>/scratch/iterate_stage/current/` alongside recent runtime `PRE_TOOL_BLOCK` failure traces. The lead architect strips personal names, cognitive typology labels, and prior round history, presenting the staged directory to fresh critics as if it were the current live build.
2. **Zero-Tool `<scope>-<mbti>` Critic Subagents:** Seven council seats (or 3-seat domain panels in `grant`, `chad`, `andy`, `elmer`, and `xander`) run as read-only, tool-restricted subagents dispatched in parallel:
   - **Rational Wing (`1.0x` weight each):** `council-intj` (6-to-36-month structural degradation), `council-intp` (hidden premises, statistical power & survivorship bias), `council-entj` (14-day ROI, execution paths & opportunity cost).
   - **Human & Somatic Wing (`1.0x` weight each):** `council-enfj` (reputational & interpersonal landing), `council-istj` (physical fatigue & tired-Tuesday maintenance base rates), `council-isfp` (where performative complexity masks avoidance).
   - **Mandatory Devil's Advocate Dissenter (`0.5x` weight):** `council-entp` (structural duty to invert the core premise and show how the plan's biggest apparent strength becomes a trap; elevated to `1.0x` whenever it catches a concrete flaw missed by the primary seats).
3. **125-Word Output Contract & Snapshot Verification:** Each seat replies in `<=125` words of plain paragraphs with zero pleasantries, stating: (1) the domain vulnerability, (2) the concrete real-world failure mode, and (3) the exact fix or cut. Fixes are applied in staging and verified by `iterate_stage.py snapshot-round` (`lint_markdown_slop`, `ast.parse`, and `json.loads`) before updating the Master Plan artifact.

---

## 4. Repository Layout

```text
Cognitive-Function-Based-Architecture/
├── README.md                                          # Layperson guide, technical overview, and verification
├── llms.txt                                           # Machine-readable agent index (llmstxt.org format)
├── AGENTS.md                                          # Cross-agent scraping & adaptation instructions
├── FRAMEWORK_CHANGELOG.md                             # Single-source Turn-0 token telemetry & invariants
├── LICENSE                                            # MIT License
├── .gitignore                                         # Python bytecode, cache, and scratch exclusions
├── docs/
│   ├── AGENT_SCRAPING_AND_PORTABILITY.md              # Cross-platform hook matrix, adapter, and 4 recipes
│   └── PLUGGABLE_SSOT_ARCHITECTURE.md                 # Pluggable SSoT specification & OCC invariants
├── state/                                             # Mock <100-line L1 state caches audited by SessionStart
│   ├── active_sprint.md
│   ├── archive_decisions.md
│   ├── ecosystem_registry.md
│   └── routing_matrix.md
├── tests/
│   └── test_hooks_and_invariants.py                   # Automated unittest suite for hooks, congruence & zero-PII
├── .agents/
│   ├── hooks.json                                     # Reference SessionStart, PreToolUse & PostToolUse bindings
│   ├── rules/
│   │   ├── human-voice.md                             # Anti-LLM prose & anti-slop protocol
│   │   └── state-hydration-example.md                 # Turn-0 L1 cache hydration rule
│   ├── scripts/
│   │   ├── core_hooks.py                              # Shared security, anti-slop, CaMeL taint & SHA-256 kernel
│   │   ├── claire_hooks.py                            # Reference orchestrator locks, SMS/Calendar/Vault OCC & SessionStart
│   │   ├── global_fallback_hooks.py                   # Host-level fallback hooks for unattached sessions
│   │   └── audit_log.py                               # Provenance query, hash-chain verifier, epistemic & token CLI
│   └── skills/
│       ├── agent-scaffolder/
│       │   ├── SKILL.md                               # Subagent generator skill specification
│       │   └── scripts/scaffold_agent.py              # CLI generator pre-wiring voice & Vault invariants
│       ├── beeper-sms-triage/
│       │   ├── SKILL.md                               # Subagent SMS quarantine, 50-msg style sample & 2-step gate
│       │   └── scripts/beeper_triage.py               # Beeper Desktop PKCE OAuth, triage, voice-sample & reply CLI
│       ├── council/
│       │   ├── SKILL.md                               # 7-seat Veil-of-Ignorance Council protocol (<scope>-<mbti>)
│       │   └── references/personas.md                 # Clean-room SystemPrompt specs for all 7 Council seats
│       └── iterate/
│           ├── SKILL.md                               # Adversarial Evaluate -> Plan -> Stage-Execute loop
│           ├── references/critic_panels.md            # All 22 <scope>-<mbti> Council & domain critic seats
│           ├── scripts/iterate_stage.py               # Isolated staging, failure-trace export, snapshot & apply CLI
│           └── tests/test_iterate_stage.py                # Clean-room sharding, deletion symmetry & convergence unit tests
└── workspaces/
    ├── 01_claire_architect_INTJ.md                    # Meta-Architect (Ni-Te convergence counterweight)
    ├── 02_grant_quant_INTP.md                         # Quant Skeptic (Ti-Ne, Two-Stage 60/40 OOS funnel)
    ├── 03_chad_biometrics_ISTP.md                     # Physiology Auditor (Ti-Se, epistemic recency cutoffs)
    ├── 04_andy_studio_ESTP.md                         # Studio Producer (Se-Ti, acoustic rhythm & EADGBE vocal tabs)
    ├── 05_elmer_tabletop_ISTJ.md                      # Tabletop Archivist (Si-Te, Hot/Warm Vault & 1.00-in PDF engine)
    └── 06_xander_brand_ENTJ.md                        # Brand & SEO Showrunner (Te-Ni, 3-compartment isolation & schema gates)
```
