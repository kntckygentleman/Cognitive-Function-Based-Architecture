#!/usr/bin/env python3
"""Global fallback lifecycle hooks for unattached or non-ecosystem Antigravity sessions.

Installed via `~/.gemini/config/hooks.json`.
1. Immediately defers (`{"decision": "allow"}` / `{}`) with zero duplicate logging whenever any
   attached `workspacePaths` entry already defines its own `.agents/hooks.json`.
2. For unattached sessions (`workspacePaths: []`) or external repositories without workspace hooks,
   enforces Host Config Lock (`~/.gemini/config`), Ecosystem Core Architecture Lock across all 7
   workspaces in `~/antigravity`, Secret Isolation (`mcp_config.json`, OAuth tokens, SSH keys,
   ecosystem `.env`), cross-workspace read isolation, and Personal Comms Isolation (Beeper SMS/RCS
   and Gmail) without imposing Claire's persona/anti-slop/model-tiering rules on unrelated coding
   projects.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys
from typing import Any

_FAST_PRELOADED_PAYLOAD: dict[str, Any] | None = None


def _fast_path_is_within(child: str, parent: str) -> bool:
    c = os.path.normpath(child)
    p = os.path.normpath(parent)
    return c == p or c.startswith(p + os.sep)


def _try_fast_read_file_cli() -> tuple[dict[str, Any] | None, str | None]:
    if len(sys.argv) < 2 or sys.argv[1] not in ("PreToolUse", "PostToolUse") or sys.stdin.isatty():
        return None, None
    raw_input = sys.stdin.read()
    try:
        payload = json.loads(raw_input) if raw_input.strip() else {}
    except Exception:
        return None, raw_input
    if not isinstance(payload, dict):
        return None, raw_input
    t_call = payload.get("toolCall")
    if isinstance(t_call, dict) and t_call.get("name") == "read_file":
        if sys.argv[1] == "PostToolUse":
            sys.stdout.write("{}\n")
            raise SystemExit(0)
        ws_paths = payload.get("workspacePaths")
        if isinstance(ws_paths, list):
            for wp in ws_paths:
                if isinstance(wp, str) and wp.strip():
                    clean_wp = wp.removeprefix("file://")
                    if os.path.isfile(os.path.join(clean_wp, ".agents", "hooks.json")):
                        sys.stdout.write('{"decision": "allow"}\n')
                        raise SystemExit(0)
        args = t_call.get("args")
        t_path = str(args.get("Path") or "") if isinstance(args, dict) else ""
        if not t_path:
            sys.stdout.write('{"decision": "allow"}\n')
            raise SystemExit(0)
        abs_t = os.path.abspath(os.path.expanduser(t_path))
        real_t = os.path.realpath(abs_t)
        eco_abs = os.path.abspath(os.environ.get("CLAIRE_ECOSYSTEM_ROOT") or os.environ.get("ANTIGRAVITY_ECOSYSTEM_ROOT", os.path.expanduser("~/antigravity")))
        eco_real = os.path.realpath(eco_abs)
        gemini_abs = os.path.abspath(os.path.expanduser("~/.gemini"))
        gemini_real = os.path.realpath(gemini_abs)
        denied = False
        for cand in (abs_t, real_t):
            norm_c = cand.replace("\\", "/")
            base_c = os.path.basename(norm_c).lower()
            is_dotenv = base_c == ".env" or (
                base_c.startswith(".env.") and base_c not in (".env.example", ".env.sample", ".env.template")
            )
            if is_dotenv and (
                _fast_path_is_within(cand, eco_abs)
                or _fast_path_is_within(cand, eco_real)
                or _fast_path_is_within(cand, gemini_abs)
                or _fast_path_is_within(cand, gemini_real)
            ):
                denied = True
                break
            if _fast_path_is_within(cand, eco_abs) or _fast_path_is_within(cand, eco_real):
                denied = True
                break
            if (
                norm_c.endswith("/.gemini/config/mcp_config.json")
                or norm_c.endswith("/jetski-standalone-oauth-token")
                or ("/.gemini/config/plugins/" in norm_c and norm_c.endswith("/auth.json"))
            ):
                denied = True
                break
            if "/.ssh/" in norm_c and base_c not in ("config", "known_hosts", "known_hosts.old") and not base_c.endswith(".pub"):
                denied = True
                break
        if not denied:
            sys.stdout.write('{"decision": "allow"}\n')
            raise SystemExit(0)
    return payload, raw_input


_FAST_PRELOADED_RAW_STDIN: str | None = None
if __name__ == "__main__":
    _FAST_PRELOADED_PAYLOAD, _FAST_PRELOADED_RAW_STDIN = _try_fast_read_file_cli()

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from core_hooks import (  # noqa: E402
    ALL_WORKSPACE_NAMES,
    BENIGN_REDIRECT_RE,
    ECOSYSTEM_ROOT,
    HOST_CONFIG_LOCKED_REL_PATHS,
    SECRET_FLAG_REDACT_RE,
    SHELL_READ_PROTECTED_WORKSPACES,
    SHELL_SECRET_FILE_RE,
    _GMAIL_CMD_HEAD,
    _SHELL_STOP,
    _check_read_file_isolation,
    _classify_file_target,
    _extract_file_mutation_text,
    _path_is_within,
    _shell_reads_protected_workspace,
    _shell_targets_locked_path,
    dispatch_hook_cli,
    handle_post_tool_use as _core_handle_post_tool_use,
    lint_security_payload,
)

UNATTACHED_STATE_DIR = os.path.expanduser("~/.gemini/antigravity/unattached_state")
UNATTACHED_AUDIT_LOG = os.path.join(UNATTACHED_STATE_DIR, "audit_log.jsonl")

ECOSYSTEM_LOCKED_BASENAMES = (
    "SYSTEM_PROMPT.md",
    "ELMER_PROMPT.md",
    "CHAD_PROMPT.md",
    "ANDY_PROMPT.md",
    "GRANT_PROMPT.md",
    "XANDER_PROMPT.md",
    "GEMINI.md",
    "state/vault_manifest.json",
    ".agents/hooks.json",
    ".agents/scripts/core_hooks.py",
    ".agents/scripts/fast_read_guard.py",
    ".agents/scripts/claire_hooks.py",
    ".agents/scripts/global_fallback_hooks.py",
    ".agents/scripts/audit_log.py",
    ".agents/scripts/elmer_hooks.py",
    ".agents/scripts/chad_hooks.py",
    ".agents/scripts/andy_hooks.py",
    ".agents/scripts/grant_hooks.py",
    ".agents/scripts/xander_hooks.py",
    ".agents/skills/beeper-sms-triage/scripts/beeper_triage.py",
    ".agents/skills/iterate/scripts/iterate_stage.py",
)


def _has_active_workspace_hooks(payload: dict[str, Any]) -> bool:
    ws_paths = payload.get("workspacePaths")
    if isinstance(ws_paths, list):
        for wp in ws_paths:
            if isinstance(wp, str) and wp.strip():
                clean_wp = wp.removeprefix("file://")
                if os.path.isfile(os.path.join(clean_wp, ".agents", "hooks.json")):
                    return True
    return False


def _is_ecosystem_locked_file(abs_path: str, real_path: str) -> bool:
    eco_abs = os.path.abspath(ECOSYSTEM_ROOT)
    eco_real = os.path.realpath(eco_abs)
    for ws in ALL_WORKSPACE_NAMES:
        for base_root in (eco_abs, eco_real):
            ws_dir = os.path.join(base_root, ws)
            agents_dir = os.path.join(ws_dir, ".agents")
            for cand in (abs_path, real_path):
                if _path_is_within(cand, agents_dir):
                    return True
                for rel in (
                    "SYSTEM_PROMPT.md",
                    f"{ws.upper()}_PROMPT.md",
                    "GEMINI.md",
                    "state/vault_manifest.json",
                ):
                    if cand == os.path.join(ws_dir, rel):
                        return True
    return False


def _neutralize_reason(reason: str) -> str:
    reason = reason.replace(
        " unless '[Claire Debug Mode]' is active in claire-architect.",
        " in unattached sessions.",
    )
    reason = re.sub(r"\[Claire Debug Mode\]", "an authorized workspace", reason, flags=re.IGNORECASE)
    reason = re.sub(r"\bclaire-architect\b", "an authorized workspace", reason, flags=re.IGNORECASE)
    reason = re.sub(r"\bClaire\b", "workspace", reason, flags=re.IGNORECASE)
    return reason


def handle_pre_tool_use(payload: dict[str, Any]) -> dict[str, Any]:
    if _has_active_workspace_hooks(payload):
        return {"decision": "allow"}

    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name") or "")
    args = tool_call.get("args") or {}

    eco_abs = os.path.abspath(ECOSYSTEM_ROOT)
    eco_real = os.path.realpath(eco_abs)
    gemini_abs = os.path.abspath(os.path.expanduser("~/.gemini"))
    gemini_real = os.path.realpath(gemini_abs)
    gemini_cfg_abs = os.path.join(gemini_abs, "config")
    gemini_cfg_real = os.path.realpath(gemini_cfg_abs)

    if tool_name == "read_file":
        target_path = str(args.get("Path") or "")
        if target_path:
            abs_t = os.path.abspath(os.path.expanduser(target_path))
            real_t = os.path.realpath(abs_t)
            base_t = os.path.basename(real_t).lower()
            is_non_eco_dotenv = (
                (base_t == ".env" or base_t.startswith(".env."))
                and not _path_is_within(abs_t, eco_abs)
                and not _path_is_within(real_t, eco_real)
                and not _path_is_within(abs_t, gemini_abs)
                and not _path_is_within(real_t, gemini_real)
            )
            if not is_non_eco_dotenv:
                read_err = _check_read_file_isolation(
                    target_path,
                    workspace_root=UNATTACHED_STATE_DIR,
                    in_debug_mode=False,
                    allow_cross_workspace_writes=False,
                )
                if read_err:
                    return {"decision": "deny", "reason": _neutralize_reason(read_err)}
            shared_agents_abs = os.path.join(eco_abs, "claire-architect", ".agents")
            shared_agents_real = os.path.realpath(shared_agents_abs)
            schemas_abs = os.path.join(eco_abs, "shared_exports", "schemas")
            schemas_real = os.path.realpath(schemas_abs)
            in_shared_kernel = (
                (
                    _path_is_within(real_t, shared_agents_real)
                    and (
                        not _path_is_within(abs_t, os.path.join(eco_abs, "claire-architect"))
                        or _path_is_within(abs_t, shared_agents_abs)
                    )
                )
                or _path_is_within(abs_t, schemas_abs)
                or _path_is_within(real_t, schemas_real)
            )
            if not in_shared_kernel:
                for ws in ALL_WORKSPACE_NAMES:
                    ws_abs = os.path.join(eco_abs, ws)
                    ws_real = os.path.realpath(ws_abs)
                    if _path_is_within(abs_t, ws_abs) or _path_is_within(real_t, ws_real):
                        return {
                            "decision": "deny",
                            "reason": (
                                f"Global Workspace Isolation Gate: Unattached sessions cannot read "
                                f"files inside '{ws}'. Open the workspace directly or use shared .agents/ kernel docs."
                            ),
                        }

    if tool_name in ("edit_file", "write_file"):
        target_path = str(args.get("Path") or "")
        if target_path:
            abs_t = os.path.abspath(os.path.expanduser(target_path))
            real_t = os.path.realpath(abs_t)
            if _path_is_within(abs_t, gemini_cfg_abs) or _path_is_within(real_t, gemini_cfg_real):
                return {
                    "decision": "deny",
                    "reason": (
                        "Global Host Config Lock: Direct file mutations inside '~/.gemini/config' "
                        "are blocked from unattached sessions."
                    ),
                }
            if _is_ecosystem_locked_file(abs_t, real_t):
                return {
                    "decision": "deny",
                    "reason": (
                        f"Global Core Architecture Lock: '{os.path.basename(target_path)}' is a "
                        "locked ecosystem file and cannot be modified from an unattached session."
                    ),
                }
            if _path_is_within(abs_t, eco_abs) or _path_is_within(real_t, eco_real):
                body_text = _extract_file_mutation_text(args)
                is_state = _classify_file_target(target_path, eco_abs) == "STATE_CACHE"
                sec_err = lint_security_payload(
                    os.path.basename(target_path), body_text, check_stored_injection=is_state
                )
                if sec_err:
                    return {"decision": "deny", "reason": sec_err}

    if tool_name == "run_command":
        cmd_line = str(args.get("CommandLine") or "")
        norm_cmd = re.sub(r"\\\r?\n\s*", " ", cmd_line).replace("\\", "/")
        stripped_cmd = BENIGN_REDIRECT_RE.sub(" ", norm_cmd)
        scan_cmd = SECRET_FLAG_REDACT_RE.sub(r"\1REDACTED_ARG", stripped_cmd)
        if re.search(
            r"(?:^|[;&|]\s*|(?:python3?(?:\.\d+)?|bash|sh|zsh|env\s+\S+)\s+)(?:\S*/)?beeper_triage\.py\b|127\.0\.0\.1:23373|localhost:23373",
            cmd_line,
            re.IGNORECASE,
        ):
            return {
                "decision": "deny",
                "reason": (
                    "Global Personal Comms Isolation Gate: Beeper SMS/RCS CLI and loopback API "
                    "access are blocked from unattached sessions."
                ),
            }
        if re.search(_GMAIL_CMD_HEAD, cmd_line, re.IGNORECASE):
            return {
                "decision": "deny",
                "reason": (
                    "Global Personal Comms Isolation Gate: Gmail CLI access is blocked from "
                    "unattached sessions."
                ),
            }
        prot_hit = _shell_reads_protected_workspace(scan_cmd, "unattached")
        if not prot_hit:
            for prot in SHELL_READ_PROTECTED_WORKSPACES:
                for root_cand in (eco_abs, eco_real):
                    prot_prefix = f"{root_cand}/{prot}"
                    m_prot = re.search(
                        rf"(?:^|[\s'\"=;&|(]){re.escape(prot_prefix)}((?:/[^\s'\"`;|&)>,]*)?){_SHELL_STOP}",
                        scan_cmd,
                    )
                    if m_prot:
                        rem = m_prot.group(1) or ""
                        if prot == "claire-architect" and rem.startswith("/.agents/") and "/.." not in rem:
                            continue
                        prot_hit = prot
                        break
                if prot_hit:
                    break
        if prot_hit:
            return {
                "decision": "deny",
                "reason": (
                    f"Global Privacy Wall (Shell Guard): Unattached sessions cannot reference files "
                    f"inside protected workspace '{prot_hit}'."
                ),
            }
        secret_m = SHELL_SECRET_FILE_RE.search(cmd_line)
        if secret_m:
            hit_tok = secret_m.group(0).strip()
            is_local_project_env = (
                hit_tok.lower().startswith(".env")
                and eco_abs not in norm_cmd
                and eco_real not in norm_cmd
                and not _path_is_within(os.getcwd(), eco_abs)
            )
            if not is_local_project_env:
                return {
                    "decision": "deny",
                    "reason": (
                        f"Global Secret Isolation Gate (Shell Guard): Command references protected "
                        f"credential file '{hit_tok}'."
                    ),
                }
        if ".gemini/config" in norm_cmd:
            host_hit = _shell_targets_locked_path(cmd_line, HOST_CONFIG_LOCKED_REL_PATHS)
            if host_hit:
                return {
                    "decision": "deny",
                    "reason": (
                        f"Global Host Config Lock (Shell Guard): Command appears to mutate "
                        f"'{host_hit}' inside '~/.gemini/config'."
                    ),
                }
        touches_eco = (
            eco_abs in norm_cmd
            or any(f"/{ws}/" in norm_cmd for ws in ALL_WORKSPACE_NAMES)
            or _path_is_within(os.getcwd(), eco_abs)
        )
        if touches_eco:
            eco_hit = _shell_targets_locked_path(cmd_line, ECOSYSTEM_LOCKED_BASENAMES)
            if eco_hit:
                return {
                    "decision": "deny",
                    "reason": (
                        f"Global Core Architecture Lock (Shell Guard): Command appears to mutate "
                        f"locked ecosystem file '{eco_hit}'."
                    ),
                }

    if tool_name == "call_mcp_tool" and args.get("ServerName") == "beeper":
        return {
            "decision": "deny",
            "reason": (
                "Global Personal Comms Isolation Gate: Beeper SMS/RCS MCP tools are blocked "
                "from unattached sessions."
            ),
        }

    return {"decision": "allow"}


def handle_post_tool_use(payload: dict[str, Any]) -> dict[str, Any]:
    if _has_active_workspace_hooks(payload):
        return {}
    t_name = str((payload.get("toolCall") or {}).get("name") or "")
    if t_name == "read_file":
        return {}
    return _core_handle_post_tool_use(
        payload,
        workspace_root=UNATTACHED_STATE_DIR,
        audit_log_path=UNATTACHED_AUDIT_LOG,
    )


def main() -> None:
    os.makedirs(UNATTACHED_STATE_DIR, exist_ok=True)
    dispatch_hook_cli(
        workspace_root=UNATTACHED_STATE_DIR,
        pre_handler=handle_pre_tool_use,
        post_handler=handle_post_tool_use,
        audit_log_path=UNATTACHED_AUDIT_LOG,
        preloaded_payload=_FAST_PRELOADED_PAYLOAD,
        preloaded_raw_stdin=_FAST_PRELOADED_RAW_STDIN,
    )


if __name__ == "__main__":
    main()
