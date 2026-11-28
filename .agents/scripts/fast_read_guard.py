#!/usr/bin/env python3
"""Stdlib-only sub-2 ms fast-path read_file isolation guard for specialist workspaces.

Imported at the top of `<boy>_hooks.py` before loading `vault_manifest.json` or importing
`core_hooks.py`. Any safe `read_file` call exits immediately with `{"decision": "allow"}`.
Secrets, cross-workspace reads, disallowed `shared_exports/` reads, and non-`read_file`
tools fall through to `core_hooks.py` for full policy enforcement and audit logging.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

ALL_WORKSPACE_NAMES = ("claire-architect", "elmer", "chad", "andy", "grant", "xander")
STANDALONE_WORKSPACE_NAMES: tuple[str, ...] = ()
SHARED_EXPORTS_DIRNAME = "shared_exports"
ALLOWED_SHARED_EXPORTS: dict[str, tuple[str, ...]] = {"xander": ("andy",), "claire-architect": ("*",)}


def _fast_path_is_within(child: str, parent: str) -> bool:
    c = os.path.normpath(child)
    p = os.path.normpath(parent)
    return c == p or c.startswith(p + os.sep)


def _resolve_ecosystem_root(ws_root: str) -> str:
    env_eco = os.environ.get("CLAIRE_ECOSYSTEM_ROOT")
    if env_eco:
        return os.path.abspath(env_eco)
    return os.path.dirname(os.path.abspath(ws_root).rstrip("/"))


def check_specialist_fast_read_isolation(
    target_path: str,
    *,
    workspace_root: str,
) -> str | None:
    """Return a non-empty reason if `read_file` must fall through to `core_hooks`, else None."""
    if not target_path:
        return None

    abs_target = os.path.abspath(os.path.expanduser(target_path))
    resolved = os.path.realpath(abs_target)

    for cand in (abs_target, resolved):
        norm_c = cand.replace("\\", "/")
        base_c = os.path.basename(norm_c).lower()
        if base_c == ".env" or (
            base_c.startswith(".env.")
            and base_c not in (".env.example", ".env.sample", ".env.template")
        ):
            return "Secret Isolation Gate: '.env' blocked."
        if (
            norm_c.endswith("/.gemini/config/mcp_config.json")
            or norm_c.endswith("/jetski-standalone-oauth-token")
        ):
            return "Secret Isolation Gate: OAuth/bearer credential blocked."
        if "/.gemini/config/plugins/" in norm_c and norm_c.endswith("/auth.json"):
            plugin_tail = norm_c.split("/.gemini/config/plugins/", 1)[1].split("/")
            if len(plugin_tail) == 2 and plugin_tail[0] and plugin_tail[1] == "auth.json":
                return "Secret Isolation Gate: OAuth/bearer credential blocked."
        if "/.ssh/" in norm_c:
            if base_c not in ("config", "known_hosts", "known_hosts.old") and not base_c.endswith(".pub"):
                return "Secret Isolation Gate: SSH credential blocked."

    abs_ws = os.path.abspath(workspace_root).rstrip("/")
    cur_ws = os.path.basename(abs_ws)
    eco_abs = _resolve_ecosystem_root(abs_ws)

    claire_abs = os.path.abspath(os.path.join(eco_abs, "claire-architect"))
    shared_agents_abs = os.path.abspath(os.path.join(claire_abs, ".agents"))
    shared_agents_real = os.path.realpath(shared_agents_abs)
    if _fast_path_is_within(resolved, shared_agents_real) and (
        not _fast_path_is_within(abs_target, claire_abs)
        or _fast_path_is_within(abs_target, shared_agents_abs)
    ):
        return None

    shared_root_abs = os.path.abspath(os.path.join(eco_abs, SHARED_EXPORTS_DIRNAME))
    shared_root_real = os.path.realpath(shared_root_abs)
    if _fast_path_is_within(abs_target, shared_root_abs) or _fast_path_is_within(
        resolved, shared_root_real
    ):
        base_for_rel = (
            shared_root_abs
            if _fast_path_is_within(abs_target, shared_root_abs)
            else shared_root_real
        )
        rel_cand = abs_target if base_for_rel == shared_root_abs else resolved
        rel_export = os.path.relpath(rel_cand, base_for_rel).replace("\\", "/")
        producer = "" if rel_export in (".", "") else rel_export.split("/", 1)[0]
        allowed_producers = ALLOWED_SHARED_EXPORTS.get(cur_ws, ())
        if not (
            producer in ("", "schemas", cur_ws)
            or "*" in allowed_producers
            or producer in allowed_producers
        ):
            return "Shared Exports Allowlist Gate: producer blocked."

    for other_ws in ALL_WORKSPACE_NAMES + STANDALONE_WORKSPACE_NAMES:
        if other_ws == cur_ws:
            continue
        other_abs = os.path.abspath(os.path.join(eco_abs, other_ws))
        other_real = os.path.realpath(other_abs)
        if _fast_path_is_within(abs_target, other_abs) or _fast_path_is_within(resolved, other_real):
            return f"Cross-Workspace Read Isolation Gate: '{cur_ws}' cannot read '{other_ws}'."

    return None


def try_specialist_fast_read_cli(
    workspace_root: str,
    *,
    argv: list[str] | None = None,
    stdin_stream: Any = None,
    stdout_stream: Any = None,
) -> tuple[dict[str, Any] | None, str | None]:
    """Short-circuit safe `read_file` PreToolUse/PostToolUse CLI invocations in <2 ms."""
    args_v = argv if argv is not None else sys.argv
    in_s = stdin_stream if stdin_stream is not None else sys.stdin
    out_s = stdout_stream if stdout_stream is not None else sys.stdout

    if len(args_v) < 2 or args_v[1] not in ("PreToolUse", "PostToolUse") or (
        hasattr(in_s, "isatty") and in_s.isatty()
    ):
        return None, None

    raw_input = in_s.read()
    try:
        payload = json.loads(raw_input) if raw_input.strip() else {}
    except Exception:
        return None, raw_input
    if not isinstance(payload, dict):
        return None, raw_input

    t_call = payload.get("toolCall")
    if isinstance(t_call, dict) and t_call.get("name") == "read_file":
        if args_v[1] == "PostToolUse":
            out_s.write("{}\n")
            raise SystemExit(0)
        t_args = t_call.get("args")
        t_path = str(t_args.get("Path") or "") if isinstance(t_args, dict) else ""
        if check_specialist_fast_read_isolation(t_path, workspace_root=workspace_root) is None:
            out_s.write('{"decision": "allow"}\n')
            raise SystemExit(0)

    return payload, raw_input
