---
name: council
description: >-
  Convene the 7-seat Impartial Adversarial Agent Council via /council (or
  wing/seat filters) under a strict Veil of Ignorance across Rational (INTJ,
  INTP, ENTJ), Human/Somatic (ENFJ, ISTJ, ISFP), and 0.5x Devil's Advocate (ENTP 8w7) seats.
---

# Impartial Adversarial Council Protocol (`/council`)

0. **Orchestrator Mode Alignment (`Orchestrator (Carbon)` / `Orchestrator (Argon)`):**
   - When invoked during an Antigravity Orchestrator planning turn or execution turn, skip redundant meta-planning rounds and dispatch the parallel seat subagents directly against the active case brief.

1. **Seat Selection:**
   - `/council` (default): All 7 seats (`council-intj`, `council-intp`, `council-entj`, `council-enfj`, `council-istj`, `council-isfp` at `1.0x` + `council-entp` at `0.5x`).
   - `/council rational`: `council-intj`, `council-intp`, `council-entj`, `council-entp` (`0.5x`).
   - `/council human`: `council-enfj`, `council-istj`, `council-isfp`, `council-entp` (`0.5x`).
   - `/council <seat>`: Named seat(s) only (`intj`, `intp`, `entj`, `enfj`, `istj`, `isfp`, `entp`).
   - Read [personas.md](./references/personas.md) on demand for the selected `SystemPrompt` blocks (each seat runs a focused 1-to-2 function lens tuned for `<=125`-word single-shot evaluation).

2. **Anonymized Bailiff Brief (`<150` Words, Zero Subagent Kortex Calls):**
   - If Vault facts are needed, Claire runs one `get_source_content` read herself.
   - Strip all personal names, cognitive typology labels, and workspace lore. State the factual constraints and proposal neutrally as an anonymous citizen's scenario.

3. **Clean-Room Registration & Parallel Dispatch (`Model: "pro"` Ceiling; Operator-Gated Inheritance):**
   - Register needed seats once per session via `define_subagent` (`EnableMCPTools: false`, `EnableWriteTools: false`, `EnableSubagentTools: false`).
   - Dispatch all selected seats in parallel via `invoke_subagent` (`Workspace: "inherit"`, `Model: "pro"`, `Prompt: <Anonymized Case Brief>`). Because `Model: "inherit"` clones the active Parent UI model (including Gemini 4 Carbon or Orchestrator (Carbon) planning turns) across all spawned seats, `core_hooks.py` blocks `Model: "inherit"` unless the human operator's current prompt (`lastUserInput`) explicitly includes `--deep`, `[DEEP_COUNCIL]`, or `[CARBON_INHERIT]` and the subagent prompt carries `[DEEP_COUNCIL]`.

4. **Weighted Synthesis & Cross-Examination:**
   - Weigh the 6 primary seats at `1.0x` and `council-entp` (mandatory Devil's Advocate dissent) at `0.5x` (elevate `council-entp` only if it catches a concrete flaw missed by the `1.0x` seats).
   - Never average into oatmeal: highlight the sharp splits, note any contrast between the impartial `council-intj` and Claire's dyadic `INTJ` view, and state Claire's ruling.
   - Retain each seat's `conversationId` and route follow-up challenges via `send_message`.
