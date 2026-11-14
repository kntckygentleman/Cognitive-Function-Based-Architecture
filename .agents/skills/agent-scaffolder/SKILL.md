---
name: agent-scaffolder
description: >-
  Use this skill when the user approves building a new skill or subagent
  in the claire-architect workspace. Generates a compliant .agents/skills/<name>/SKILL.md
  (or .agents/agents/<name>.md via --legacy-agent-file) pre-wired with NotebookLM
  Vault UUID bindings and Kortex MCP token-conservation constraints.
---

# Workspace Skill & Subagent Scaffolder

Use this skill to stamp out new domain skills (`.agents/skills/<name>/SKILL.md`, default) or custom subagents (`.agents/agents/<name>.md`, via `--legacy-agent-file`) without hand-writing boilerplate or omitting Kortex token-conservation rules. Note that `.agents/rules/human-voice.md` is already hydrated at Turn 0 (`always_on`), so generated skills do not duplicate an `@` include for it.

## Pre-Scaffold Check
1. Confirm the build is approved in `state/active_sprint.md`.
2. Identify which NotebookLM Vault notebook(s) in `state/ecosystem_registry.md` the skill or subagent will read or mutate (`architecture`, `media`, or `brand`), including their exact `notebook_id` and canonical `00_STATE_` / `01_STATE_` `source_id` UUIDs.

## Steps

1. Run the generator script [scaffold_agent.py](./scripts/scaffold_agent.py) with the skill name, description, and target notebook key(s):
   ```bash
   python3 .agents/skills/agent-scaffolder/scripts/scaffold_agent.py \
     --name "media-storyboard-director" \
     --description "Media storyboard bible and video prompt skill." \
     --notebooks "media"
   ```
   Pass `--legacy-agent-file` only when explicitly creating a standalone `.agents/agents/<name>.md` subagent definition.
2. Inspect the generated `.agents/skills/<name>/SKILL.md` file and fill in domain-specific operational rules under `## Domain Operational Protocol`.
3. Update `state/ecosystem_registry.md` and `state/active_sprint.md` once verified.
