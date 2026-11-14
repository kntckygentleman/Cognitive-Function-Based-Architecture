#!/usr/bin/env python3
"""Unit tests for iterate_stage.py staging, fanout, deletion symmetry, sharding, and convergence."""

from __future__ import annotations

import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

_STAGE_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "iterate_stage.py"
_SPEC = importlib.util.spec_from_file_location("iterate_stage_under_test", _STAGE_SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
iterate_stage = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(iterate_stage)


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    parser = iterate_stage.build_parser()
    args = parser.parse_args(argv)
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    code = 0
    with mock.patch.object(sys, "stdout", out_buf), mock.patch.object(sys, "stderr", err_buf):
        try:
            args.func(args)
        except SystemExit as exc:
            code = int(exc.code) if isinstance(exc.code, int) else 1
    return code, out_buf.getvalue(), err_buf.getvalue()


class IterateStageTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.eco_root = self.root / "eco"
        for ws in ("claire-architect", "elmer", "grant"):
            skill_dir = self.eco_root / ws / ".agents" / "skills" / "iterate"
            (skill_dir / "scripts").mkdir(parents=True, exist_ok=True)
            (skill_dir / "references").mkdir(parents=True, exist_ok=True)
            (skill_dir / "SKILL.md").write_text("# Skill Baseline\nClean prose.\n", encoding="utf-8")
            (skill_dir / "references" / "critic_panels.md").write_text(
                "# Panels\nClean prose.\n", encoding="utf-8"
            )
            (skill_dir / "scripts" / "iterate_stage.py").write_text(
                "x = 1\n", encoding="utf-8"
            )

        self.eco_patch = mock.patch.multiple(
            iterate_stage,
            ECOSYSTEM_ROOT=str(self.eco_root),
            ALL_WORKSPACE_NAMES=("claire-architect", "elmer", "grant"),
        )
        self.eco_patch.start()

    def tearDown(self) -> None:
        self.eco_patch.stop()
        self._tmp.cleanup()

    def test_scoped_subfolder_preserves_workspace_anchor_and_fans_out(self) -> None:
        stage_dir = self.root / "stage_scoped"
        src_skill = self.eco_root / "claire-architect" / ".agents" / "skills" / "iterate"

        rc, out, err = _run_cli(["init", "--stage-dir", str(stage_dir), "--source", str(src_skill), "--reset"])
        self.assertEqual(rc, 0, err)
        init_payload = json.loads(out)
        self.assertEqual(init_payload["sources"][0]["staged_rel"], ".agents/skills/iterate")

        staged_skill_md = stage_dir / "current" / ".agents" / "skills" / "iterate" / "SKILL.md"
        self.assertTrue(staged_skill_md.is_file())
        staged_skill_md.write_text("# Skill Updated\nVerified prose.\n", encoding="utf-8")

        # Apply to external showcase repository root: must preserve .agents/skills/iterate/ subpath
        showcase_root = self.root / "showcase_repo"
        showcase_root.mkdir()
        rc, out, err = _run_cli(["apply", "--stage-dir", str(stage_dir), "--target", str(showcase_root)])
        self.assertEqual(rc, 0, err)
        self.assertTrue((showcase_root / ".agents" / "skills" / "iterate" / "SKILL.md").is_file())
        self.assertFalse((showcase_root / "SKILL.md").exists())

        # Apply to origin: must fan out across claire-architect, elmer, and grant
        rc, out, err = _run_cli(["apply", "--stage-dir", str(stage_dir), "--target", "origin"])
        self.assertEqual(rc, 0, err)
        apply_payload = json.loads(out)
        self.assertEqual(apply_payload["files_count"], 3)
        for ws in ("claire-architect", "elmer", "grant"):
            content = (self.eco_root / ws / ".agents" / "skills" / "iterate" / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(content, "# Skill Updated\nVerified prose.\n")

    def test_legacy_flattened_manifest_still_fans_out_and_preserves_external_subpath(self) -> None:
        stage_dir = self.root / "stage_legacy"
        src_skill = self.eco_root / "claire-architect" / ".agents" / "skills" / "iterate"
        (stage_dir / "current").mkdir(parents=True)
        (stage_dir / "rounds" / "round_0_baseline").mkdir(parents=True)
        iterate_stage.copy_filtered_tree(src_skill, stage_dir / "current")
        iterate_stage.copy_filtered_tree(src_skill, stage_dir / "rounds" / "round_0_baseline")

        base_stats = iterate_stage.collect_tree_stats(stage_dir / "current")
        manifest = {
            "current_round": 0,
            "converged": False,
            "sources": [{"source_path": str(src_skill), "staged_rel": "."}],
            "rounds": [{"round": 0, "label": "round_0_baseline", "timestamp": "2026-11-10T00:00:00Z", "summary": "base", "files": base_stats}],
        }
        (stage_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        (stage_dir / "current" / "SKILL.md").write_text("# Legacy Scoped Update\n", encoding="utf-8")

        ext_repo = self.root / "ext_repo"
        ext_repo.mkdir()
        rc, _, err = _run_cli(["apply", "--stage-dir", str(stage_dir), "--target", str(ext_repo)])
        self.assertEqual(rc, 0, err)
        self.assertTrue((ext_repo / ".agents" / "skills" / "iterate" / "SKILL.md").is_file())
        self.assertFalse((ext_repo / "SKILL.md").exists())

        rc, out, err = _run_cli(["apply", "--stage-dir", str(stage_dir), "--target", "origin"])
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["files_count"], 3)
        for ws in ("claire-architect", "elmer", "grant"):
            self.assertEqual(
                (self.eco_root / ws / ".agents" / "skills" / "iterate" / "SKILL.md").read_text(encoding="utf-8"),
                "# Legacy Scoped Update\n",
            )

    def test_deletion_visibility_in_status_diff_bundles_and_fanout_apply(self) -> None:
        stage_dir = self.root / "stage_del"
        src_skill = self.eco_root / "claire-architect" / ".agents" / "skills" / "iterate"
        # Add an empty file and a non-empty file to test both deletion paths
        for ws in ("claire-architect", "elmer", "grant"):
            p_empty = self.eco_root / ws / ".agents" / "skills" / "iterate" / "empty_marker.py"
            p_empty.write_text("", encoding="utf-8")

        rc, _, err = _run_cli(["init", "--stage-dir", str(stage_dir), "--source", str(src_skill), "--reset"])
        self.assertEqual(rc, 0, err)

        staged_panels = stage_dir / "current" / ".agents" / "skills" / "iterate" / "references" / "critic_panels.md"
        staged_empty = stage_dir / "current" / ".agents" / "skills" / "iterate" / "empty_marker.py"
        staged_panels.unlink()
        staged_empty.unlink()

        rc, snap_out, err = _run_cli([
            "snapshot-round",
            "--stage-dir", str(stage_dir),
            "--converged-seats", "1",
            "--panel-size", "7",
            "--hard-defects", "1",
            "--summary", "Deleted redundant files",
        ])
        self.assertEqual(rc, 0, err)
        snap = json.loads(snap_out)
        self.assertIn("DELETED:.agents/skills/iterate/references/critic_panels.md", snap["files_changed_vs_baseline"])
        self.assertIn("DELETED:.agents/skills/iterate/empty_marker.py", snap["files_changed_vs_baseline"])

        patch_text = Path(snap["diff_bundle_path"]).read_text(encoding="utf-8")
        self.assertIn("critic_panels.md", patch_text)
        self.assertIn("# DELETED EMPTY FILE: .agents/skills/iterate/empty_marker.py", patch_text)
        self.assertIn("# Identical to Incremental Delta on Round 1", patch_text)

        rc, stat_out, err = _run_cli(["status", "--stage-dir", str(stage_dir)])
        self.assertEqual(rc, 0, err)
        mod_files = {m["file"]: m["status"] for m in json.loads(stat_out)["modified_files_vs_baseline"]}
        self.assertEqual(mod_files["DELETED:.agents/skills/iterate/references/critic_panels.md"], "DELETED")

        rc, diff_out, err = _run_cli(["diff", "--stage-dir", str(stage_dir)])
        self.assertEqual(rc, 0, err)
        self.assertIn("--- baseline/.agents/skills/iterate/references/critic_panels.md", diff_out)
        self.assertIn("+++ /dev/null", diff_out)

        # Apply to origin should remove shared critic_panels.md across all 3 workspaces
        rc, apply_out, err = _run_cli(["apply", "--stage-dir", str(stage_dir), "--target", "origin"])
        self.assertEqual(rc, 0, err)
        apply_data = json.loads(apply_out)
        self.assertGreaterEqual(apply_data["removed_count"], 4)
        for ws in ("claire-architect", "elmer", "grant"):
            self.assertFalse((self.eco_root / ws / ".agents" / "skills" / "iterate" / "references" / "critic_panels.md").exists())

    def test_zero_delta_guard_prevents_unreviewed_mutation_convergence(self) -> None:
        stage_dir = self.root / "stage_conv"
        src_skill = self.eco_root / "claire-architect" / ".agents" / "skills" / "iterate"
        _run_cli(["init", "--stage-dir", str(stage_dir), "--source", str(src_skill), "--reset"])

        # Mutate a file in Round 1, even if caller passes 6/7 converged seats and 0 hard defects
        staged_skill = stage_dir / "current" / ".agents" / "skills" / "iterate" / "SKILL.md"
        staged_skill.write_text("# Mutated in Round 1\n", encoding="utf-8")
        rc, out, err = _run_cli([
            "snapshot-round",
            "--stage-dir", str(stage_dir),
            "--converged-seats", "6",
            "--panel-size", "7",
            "--hard-defects", "0",
            "--summary", "Round 1 mutation must not auto-converge",
        ])
        self.assertEqual(rc, 0, err)
        r1 = json.loads(out)
        self.assertFalse(r1["converged"])
        self.assertEqual(r1["status"], "SNAPSHOT_RECORDED")

        # Bundle subcommand switches from ROUND_1_CONTEXT to ROUND_2_DIFF after Round 1
        rc, b_out, err = _run_cli(["bundle", "--stage-dir", str(stage_dir)])
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(b_out)["active_mode"], "ROUND_2_DIFF")

        # Round 2 makes zero edits and lead converges -> CONVERGED_HALT
        rc, out2, err = _run_cli([
            "snapshot-round",
            "--stage-dir", str(stage_dir),
            "--converged-seats", "1",
            "--panel-size", "2",
            "--primary-lead-converged",
            "--hard-defects", "0",
            "--summary", "Round 2 verified clean",
        ])
        self.assertEqual(rc, 0, err)
        r2 = json.loads(out2)
        self.assertTrue(r2["converged"])
        self.assertEqual(r2["status"], "CONVERGED_HALT")

        # Circuit breaker blocks subsequent round with exit code 2
        rc, _, err = _run_cli(["status", "--stage-dir", str(stage_dir), "--require-unconverged"])
        self.assertEqual(rc, 2)
        self.assertIn("CONVERGENCE CIRCUIT BREAKER ACTIVE", err)

    def test_context_bundle_sharding_and_syntax_gates(self) -> None:
        stage_dir = self.root / "stage_shards"
        big_dir = self.root / "big_src"
        big_dir.mkdir()
        (big_dir / "large.py").write_text("\n".join(f"val_{i} = {i}" for i in range(1100)) + "\n", encoding="utf-8")

        rc, out, err = _run_cli(["init", "--stage-dir", str(stage_dir), "--source", str(big_dir), "--reset"])
        self.assertEqual(rc, 0, err)
        data = json.loads(out)
        self.assertEqual(data["bundle_shard_count"], 2)
        for sp in data["round_1_context_bundle_paths"]:
            lines = Path(sp).read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(len(lines), 800)
        combined = "\n".join(Path(sp).read_text(encoding="utf-8") for sp in data["round_1_context_bundle_paths"])
        self.assertIn("val_0 = 0", combined)
        self.assertIn("val_1099 = 1099", combined)

        # Syntax error is still caught even when --skip-slop-lint is passed
        (stage_dir / "current" / "bad.py").write_text("def broken(:\n", encoding="utf-8")
        rc, _, err = _run_cli([
            "snapshot-round",
            "--stage-dir", str(stage_dir),
            "--skip-slop-lint",
            "--summary", "Should fail AST parse",
        ])
        self.assertEqual(rc, 1)
        self.assertIn("SyntaxError", err)

    def test_showcase_repo_co_staging_never_contaminates_live_workspaces(self) -> None:
        showcase_dir = self.eco_root / "Cognitive-Function-Based-Architecture"
        for base_dir, marker in (
            (self.eco_root / "claire-architect", "LIVE_CANONICAL"),
            (self.eco_root / "elmer", "LIVE_CANONICAL"),
            (self.eco_root / "grant", "LIVE_CANONICAL"),
            (showcase_dir, "SCRUBBED_SHOWCASE"),
        ):
            scripts_dir = base_dir / ".agents" / "scripts"
            scripts_dir.mkdir(parents=True, exist_ok=True)
            (scripts_dir / "core_hooks.py").write_text(f"MODE = '{marker}'\n", encoding="utf-8")

        stage_dir = self.root / "stage_co"
        rc, _, err = _run_cli([
            "init",
            "--stage-dir", str(stage_dir),
            "--source", str(self.eco_root / "claire-architect" / ".agents" / "scripts" / "core_hooks.py"),
            "--source", str(showcase_dir / ".agents" / "scripts" / "core_hooks.py"),
            "--reset",
        ])
        self.assertEqual(rc, 0, err)

        (stage_dir / "current" / "claire-architect" / ".agents" / "scripts" / "core_hooks.py").write_text(
            "MODE = 'LIVE_UPDATED'\n", encoding="utf-8"
        )
        (
            stage_dir / "current" / "Cognitive-Function-Based-Architecture" / ".agents" / "scripts" / "core_hooks.py"
        ).write_text("MODE = 'SHOWCASE_UPDATED'\n", encoding="utf-8")

        rc, out, err = _run_cli(["apply", "--stage-dir", str(stage_dir), "--target", str(self.eco_root)])
        self.assertEqual(rc, 0, err)
        for ws in ("claire-architect", "elmer", "grant"):
            self.assertEqual(
                (self.eco_root / ws / ".agents" / "scripts" / "core_hooks.py").read_text(encoding="utf-8"),
                "MODE = 'LIVE_UPDATED'\n",
            )
        self.assertEqual(
            (showcase_dir / ".agents" / "scripts" / "core_hooks.py").read_text(encoding="utf-8"),
            "MODE = 'SHOWCASE_UPDATED'\n",
        )


if __name__ == "__main__":
    unittest.main()
