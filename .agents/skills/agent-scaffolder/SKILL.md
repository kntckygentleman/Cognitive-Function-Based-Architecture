---
name: agent-scaffolder
description: >-
  Use this skill when the user approves building a new skill, flash worker, or
  critic seat in an operational workspace. Generates a validated
  .agents/skills/<name>/SKILL.md (or .agents/agents/<name>.md via
  --legacy-agent-file) pre-wired with Vault bindings, model-tiering rules, and
  anti-slop checks.
---

# Workspace Skill & Subagent Scaffolder

Use this skill to stamp out validated domain skills (`domain-skill`), disposable payload absorbers (`flash-worker`), or Veil-of-Ignorance critic seats (`critic-seat`) without hand-writing boilerplate or omitting token-conservation rules. Note that `.agents/rules/human-voice.md` is already hydrated at Turn 0 (`always_on`), so generated skills do not duplicate an `@` include for it.

## Pre-Scaffold Check
1. Confirm the build is approved in `state/active_sprint.md`.
2. Choose `--archetype` (`domain-skill`, `flash-worker`, `critic-seat`), optional `--target-workspace`, and optional `--notebooks` keys (`architecture`, `media`, `brand`, or `local` if configured).

## Steps

1. Preview or write the scaffolded spec with [scaffold_agent.py](./scripts/scaffold_agent.py):
   ```bash
   python3 .agents/skills/agent-scaffolder/scripts/scaffold_agent.py \
     --name "media-storyboard-director" \
     --description "Media storyboard bible and video prompt skill." \
     --archetype "domain-skill" \
     --notebooks "media" \
     --dry-run
   ```
   Omit `--dry-run` to write disk (`scaffold_agent.py` enforces `lint_markdown_slop` and `lint_security_payload` automatically). Pass `--legacy-agent-file` only when explicitly creating `.agents/agents/<name>.md`.
2. Inspect the generated `.agents/skills/<name>/SKILL.md` file and fill in domain-specific operational rules.
3. Update `state/ecosystem_registry.md` and `state/active_sprint.md` once verified.
