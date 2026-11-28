---
name: iterate
description: >-
  Run one full adversarial Evaluate -> Plan -> Stage-Execute iteration cycle via
  /iterate without touching live workspace files or pushing to GitHub. Mirrors
  target files into an isolated staging sandbox, dispatches fresh clean-room
  workspace-aware critic subagents (7-seat Council in Claire, 3-seat domain panels
  in Grant, Chad, Andy, Elmer, and Xander) pointed at the staged tree as if previous rounds
  were already executed live, folds the changes into an environment-agnostic Master
  Plan artifact backed by staged file snapshots, and pauses for the next /iterate
  round or explicit environment submission. Automatically halts early when the
  critic panel reaches consensus (NO_CHANGES_REQUIRED or zero round delta), even
  when multiple iterations were requested.
---

# Adversarial Staged Iteration Protocol (`/iterate`)

Use this skill whenever the user invokes `/iterate` (or asks to run an iterative evaluate-plan-stage cycle on a repository, workspace, prompt, strategy, protocol, song chart, campaign prep, or draft).

## Hard Architectural Invariants (Non-Negotiable)

1. **Zero Default Live Mutation or Git Push:**
   - `/iterate` never modifies live workspace files, never mutates NotebookLM Vault sources, and never runs `git commit` or `git push` on live repositories by default.
   - All intermediate edits are executed strictly inside the conversation's isolated staging directory (`<artifact_dir>/scratch/iterate_stage/current/`).
2. **Cycle Cadence (`Evaluate -> Update Master Plan -> Apply in Staging -> Snapshot`):**
   - By default, `/iterate` completes **one** full round per turn and stops so the operator can inspect the round delta and either run `/iterate` (or say `"again"`) for the next round, steer the focus, or ask the workspace to submit the resulting plan to any named environment(s).
   - When the operator explicitly requests $K$ rounds up front (for example, `"/iterate 4 rounds"`), execute sequential rounds inside staging, subject to Hard Invariant 4.
3. **Simulated Execution via Clean-Room Staging ("Make Them Think They Executed"):**
   - Never reuse prior subagent `conversationId`s across rounds.
   - On Round $N$, apply the newly planned changes directly to the files inside `<artifact_dir>/scratch/iterate_stage/current/`.
   - On Round $N+1$, spawn **fresh** clean-room critic subagents and point their prompt directly at `<artifact_dir>/scratch/iterate_stage/current/` presented as the current live build, with zero mention that prior rounds occurred or that the directory is a staging copy. This prevents evaluators from rubber-stamping their own prior edits and forces them to hunt for second-order flaws and remaining slop.
4. **Automatic Supermajority Consensus Early-Stop (Overrides Requested Round Count):**
   - Whenever the critic panel reaches supermajority consensus on Round $N$, **immediately stop the `/iterate` loop**, skipping all remaining requested rounds (`N < K`), unless the operator explicitly passed `--force-rounds`.
   - **Supermajority Thresholds, Zero-Delta Invariant, & Hard-Defect Veto:** Convergence requires **zero unreviewed file mutations** in the current round (`files_changed_vs_prev: []`) and **zero** verifiable correctness, security, test, or anti-slop defects (`--hard-defects 0`) in any dissenting seat, plus:
     - **7-Seat Full Council:** **`>=5/7`** seats returning `NO_CHANGES_REQUIRED`.
     - **3-Seat Domain Panels:** **`>=2/3`** seats returning `NO_CHANGES_REQUIRED`.
     - **2-Seat `[ROUND_2_DIFF]` Verification Pair:** The `1.0x` primary lead returning `NO_CHANGES_REQUIRED` (`--primary-lead-converged`) with zero concrete defects from `*-entp`, or `2/2` `NO_CHANGES_REQUIRED`.
     - **Omitted-Count Zero-Delta Fallback:** Any zero-delta round (`files_changed_vs_prev: []` and `--hard-defects 0`) when explicit seat counts are omitted.
   - Any round that modifies or deletes staged files (`files_changed_vs_prev` non-empty) records `SNAPSHOT_RECORDED` (`converged: false`) so newly written edits cannot bypass verification. Subjective style preferences or optional suggestions from `<=2` dissenting seats are logged as non-blocking notes in `iterate_plan.md` without triggering another round. Never manufacture cosmetic churn edits just to consume remaining requested rounds.

---

## Step-by-Step Round Execution

### Step 1: Initialize or Inspect the Isolated Staging Sandbox (`iterate_stage.py` vs. Native `share` / Swarm)

- **Workspace-Local Multi-Variant Edits:** For parallel implementation or exploration inside a single workspace (when zero cross-workspace kernel diffs or slop-gated staging bundles are required), use native `invoke_subagent(..., Workspace="share")` or Antigravity Swarm (`workspace: "share"`), each isolated in its own Git working copy. Reserve `iterate_stage.py` below for cross-workspace shared-kernel fan-out, cumulative `iterate_plan.md` convergence tracking, and anti-slop gated staging.

Determine the conversation's staging path (`STAGE_DIR="<artifact_dir>/scratch/iterate_stage"`) and locate `ITERATE_STAGE_CLI` (`.agents/skills/iterate/scripts/iterate_stage.py` when present locally, or `~/.gemini/config/plugins/coarchitect-kernel/skills/iterate/scripts/iterate_stage.py` via the shared kernel plugin):

- **On Round 1** (when `manifest.json` does not yet exist in `STAGE_DIR` or when switching targets):
  Mirror the target file(s) or directory tree into `STAGE_DIR/current/`:
  ```bash
  ITERATE_CLI=".agents/skills/iterate/scripts/iterate_stage.py"
  [ -f "$ITERATE_CLI" ] || ITERATE_CLI="$HOME/.gemini/config/plugins/coarchitect-kernel/skills/iterate/scripts/iterate_stage.py"
  python3 "$ITERATE_CLI" init \
    --stage-dir "<artifact_dir>/scratch/iterate_stage" \
    --source "<target_path_1>" \
    --reset
  ```
- **On Round $N > 1$** (when continuing an active `/iterate` loop):
  Check the current round, staged state, and convergence circuit breaker before spawning any critics (pass `--reopen` only when the operator supplied a new scope modification on an already-converged tree, or omit `--require-unconverged` only when `--force-rounds` was explicitly requested):
  ```bash
  ITERATE_CLI=".agents/skills/iterate/scripts/iterate_stage.py"
  [ -f "$ITERATE_CLI" ] || ITERATE_CLI="$HOME/.gemini/config/plugins/coarchitect-kernel/skills/iterate/scripts/iterate_stage.py"
  python3 "$ITERATE_CLI" status \
    --stage-dir "<artifact_dir>/scratch/iterate_stage" \
    --require-unconverged
  ```
  If `status --require-unconverged` exits with code `2` (`CONVERGENCE CIRCUIT BREAKER ACTIVE`), halt immediately without dispatching subagents.

### Step 2: Workspace-Aware Clean-Room Critic Dispatch (Tapered `Round 1 -> Round 2` Cadence)

Select the critic panel based on the active workspace (unless the user explicitly overrides with `/iterate full-council`, `/iterate --full`, or a custom evaluation lens), reading [critic_panels.md](./references/critic_panels.md). Every critic seat executes an active 1-to-2 function lens tuned for `<=125`-word single-shot review. Recommended Parent UI tier during `/iterate` orchestration is **Gemini 4 Hydrogen (`Medium` | `High`)** or **Orchestrator (Carbon)** for cross-workspace builds (reserve standalone **Gemini 4 Carbon (`Low` / `Medium`)** for single-session security or apex architectural overhauls so rolling 5-hour/weekly Ultra caps stay protected). Routine `/iterate` loops cap at **2 rounds** (`Round 1 Full Panel` on `Model: "pro"` -> `Round 2 Tapered Diff Verification Pair` on `Model: "flash"`); when the operator explicitly requests $K > 2$ rounds, Rounds $2..K$ continue using the `[ROUND_2_DIFF]` verification pair on `Model: "flash"` (unless `--full` / `full-council` was requested) until supermajority/lead convergence triggers:

| Active Workspace | Round 1 Full Panel (`Model: "pro"`) | Devil's Advocate Weight | Round 2 Tapered Diff Pair (`Model: "flash"`, `[ROUND_2_DIFF]`) |
| :--- | :--- | :--- | :--- |
| **`claire-architect`** (or outside-of-project meta) | `council-intj`, `council-intp`, `council-entj`, `council-enfj`, `council-istj`, `council-isfp` | `council-entp` (`1.0x` code/security; `0.5x` open strategy) | `council-intj` + `council-entp` |
| **`grant`** (Quantitative Research) | `quant-intp` (Overfitting/Stats), `quant-istj` (Slippage/Drawdown) | `quant-entp` (`1.0x` Regime/Crowding) | `quant-intp` + `quant-entp` |
| **`chad`** (Biometrics & Physiology) | `bio-istp` (Endocrinology/Recency), `bio-istj` (Recovery/Adherence) | `bio-entp` (`1.0x` Confounding/Bloat) | `bio-istp` + `bio-entp` |
| **`andy`** (Studio & Songwriting) | `studio-estp` (Pocket/Mouthfeel), `studio-isfp` (Anti-Cliche/Imagery) | `studio-entp` (`0.5x` Hook/Arrangement) | `studio-estp` + `studio-entp` |
| **`elmer`** (Tabletop & Campaign) | `dm-istj` (Canon/2024 5e RAW), `dm-entj` (Pacing/Player Agency) | `dm-entp` (`0.5x` PC Derailment) | `dm-istj` + `dm-entp` |
| **`xander`** (Brand, SEO & Growth) | `brand-entj` (Conversion/SEO/Funnel), `brand-isfp` (Voice/Anti-Cringe) | `brand-entp` (`0.5x` Channel/Contamination) | `brand-entj` + `brand-entp` |

1. Register any needed critic seats via `define_subagent` (`EnableMCPTools: false`, `EnableWriteTools: false`, `EnableSubagentTools: false`).
2. Draft an **Anonymized Case Brief (`<150` Words)**:
   - Strip all personal names and workspace lore.
   - **On Round 1:** Point critics directly at all context bundle shard path(s) (`round_1_context_bundle_paths` from `iterate_stage.py init`, sized `<=760` lines and `<=44KB` per shard so each shard fits inside a single `read_file` call without silent mid-file truncation).
   - **On Round 2+:** Tag the prompt with `[ROUND_2_DIFF]` and point the 2-seat verification pair directly at the unified diff bundle (`<artifact_dir>/scratch/iterate_stage/round_<N-1>_diff_bundle.patch`, which includes incremental and cumulative additions, modifications, and `DELETED:<path>` removals alongside the target directory path) so they audit the modified hunks and regression surface cleanly.
   - Never mention previous `/iterate` rounds or tell the subagents that changes were staged; let them inspect the bundle cold as if that state is already executed and live.
   - **Convergence Pass Instruction:** Include this explicit line in every Case Brief: *"When zero substantive correctness, security, structural, domain, or anti-slop defects remain, begin your reply with `NO_CHANGES_REQUIRED` and make zero cosmetic churn suggestions."*
   - **Zero Training Wheels (Outcome-Over-Implementation Framing):** State only the *operational goal* (what the system must achieve and its resource/token bounds), never earlier conversational assumptions about *how* to structure the files (unless the operator explicitly marked a constraint as non-negotiable). Explicitly authorize critics to delete redundant files, collapse dual-write ceremonies, and challenge the initial implementation shape from first principles.
3. Dispatch all selected seats in parallel via `invoke_subagent`:
   - **Round 1 Full Panel:** `Workspace: "inherit"`, `Model: "pro"` (`Model: "inherit"` clones the active Parent UI model including Gemini 4 Carbon or Orchestrator (Carbon) planning turns and is blocked by `core_hooks.py` unless the human operator's current prompt explicitly includes `[RELEASE_GATE]` or `[CARBON_INHERIT]`).
   - **Round 2+ Diff Pair:** `Workspace: "inherit"`, `Model: "flash"` with `[ROUND_2_DIFF]` in the prompt.
   - **Mechanical Format, Schema Lint, Classification & Diff-Check Helpers:** Route purely mechanical `[FORMAT_CHECK]` / `[SCHEMA_LINT]` / `[MECHANICAL_CHECK]` helpers explicitly to `Model: "flash_lite"` (`core_hooks.py` blocks `flash` or `pro` on `*-linter` / `*-checker` / `[FORMAT_CHECK]` helpers).

### Step 3: Execute Round $N$ Fixes, Kill Subagents, & Snapshot

Once all critic seats report back:

1. **Terminate Round Subagents Immediately (`Zero Stragglers`):**
   - Call `manage_subagents(Action="kill_all")` as soon as all Round $N$ critics have reported back so zero idle or hung subagent processes accumulate across rounds.
2. **Weigh, Check Supermajority Consensus, & Synthesize:**
   - Weigh primary seats at `1.0x`. Weigh `council-entp` (on code, hook, and security rounds), `quant-entp`, and `bio-entp` at `1.0x` peer weight; weigh `studio-entp`, `dm-entp`, `brand-entp`, and open strategy `council-entp` runs at `0.5x` (elevating to `1.0x` whenever they catch a concrete mechanical, schema, privacy, or self-contradiction flaw missed by the primary seats).
   - **Supermajority Early-Stop Check:** Count `NO_CHANGES_REQUIRED` verdicts (`--converged-seats <C> --panel-size <P>`) and verifiable correctness, security, test, or anti-slop defects (`--hard-defects <D>`). When `--hard-defects` is `0` and supermajority quorum holds (`>=5/7` on Full Council, `>=2/3` on Domain Panels, or `--primary-lead-converged` on 2-seat `[ROUND_2_DIFF]` pairs, with `--force-rounds` absent), make zero edits to `<artifact_dir>/scratch/iterate_stage/current/`, log any `<=2` subjective dissenting notes as non-blocking remarks in `iterate_plan.md`, record the converged snapshot, mark `iterate_plan.md` as `CONVERGED (Early Stop at Round <N>)`, and **stop immediately**, skipping all remaining requested rounds:
     ```bash
     python3 .agents/skills/iterate/scripts/iterate_stage.py snapshot-round \
       --stage-dir "<artifact_dir>/scratch/iterate_stage" \
       --converged-seats <C> \
       --panel-size <P> \
       --hard-defects 0 \
       --summary "Round <N>: Supermajority consensus (<C>/<P> NO_CHANGES_REQUIRED, 0 hard defects)"
     ```
     (Add `--primary-lead-converged` on 2-seat `[ROUND_2_DIFF]` pairs when `1/2` converged via the `1.0x` lead.)
3. **Apply Changes to Staged Files (`<artifact_dir>/scratch/iterate_stage/current/`):**
   - When actionable defects remain (`--hard-defects > 0` or supermajority quorum not yet met), use `edit_file` or `write_file` to apply the round's fixes directly to the mirrored files inside `<artifact_dir>/scratch/iterate_stage/current/`.
   - If the staged tree contains a test suite or verification script (such as `unittest`, `audit_log.py epistemic --check`, or `<agent>_hooks.py SessionStart`), run it inside `<artifact_dir>/scratch/iterate_stage/current/` to verify all tests pass.
4. **Record the Round Snapshot & Generate the Diff Bundle:**
   ```bash
   python3 .agents/skills/iterate/scripts/iterate_stage.py snapshot-round \
     --stage-dir "<artifact_dir>/scratch/iterate_stage" \
     --converged-seats <C> \
     --panel-size <P> \
     --hard-defects <D> \
     --summary "Round <N>: <concise summary of flaws fixed and staged>"
   ```
   If `snapshot-round` flags any `human-voice.md` anti-slop violation in the staged `.md` files, fix the offending staged file immediately and re-run `snapshot-round` until `slop_lint` returns `"PASS"`. If `snapshot-round` returns `"status": "CONVERGED_HALT"` (`halt_remaining_rounds: true`), stop immediately after updating `iterate_plan.md` without launching Round $N+1$.

### Step 4: Update the Environment-Agnostic Master Plan Artifact (`iterate_plan.md`)

Create or update `<artifact_dir>/iterate_plan.md` (`UserFacing: true`, `RequestFeedback: false` during ongoing iteration rounds) using this exact portable structure so the operator can ask any workspace to submit the plan to any environment on demand:

1. **Cumulative Executive Summary & Current Round Verdict:**
   - State the current round number (`Round N`), the sharp splits from the critic panel, and what changed in this pass.
2. **Portable Logical Targets (Environment-Agnostic Action Plan):**
   - Group all cumulative modifications by logical target environment (for example: **Target A: Live Operating Workspace(s)**, **Target B: Public GitHub Showcase Repository**, **Target C: NotebookLM SSoT Vault**) so the operator can later say *"Submit Target A and Target B"* or *"Apply this plan to the showcase repo"*.
3. **Staged Snapshot Manifest & Round-by-Round Delta Log:**
   - Table linking each modified file in `<artifact_dir>/scratch/iterate_stage/current/<rel_path>` alongside its line count, token delta vs. baseline (`round_0_baseline`), and per-round changelog (`Round 1`, `Round 2`, ...).

### Step 5: Stop and Await Next Command

Present the concise Round $N$ synthesis and link to [`iterate_plan.md`](file://<artifact_dir>/iterate_plan.md) without re-summarizing the full artifact. Remind the operator they can:
- Run `/iterate` (or reply `"again"` / add a focus note) to launch **Round $N+1$** with fresh clean-room critics auditing the newly staged state as if it were already live, or
- Ask the workspace to submit [`iterate_plan.md`](file://<artifact_dir>/iterate_plan.md) to any target environment (using `iterate_stage.py apply --stage-dir ... --target <env_path>`).
