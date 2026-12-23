from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "dev-quick-test"
LOADER = importlib.machinery.SourceFileLoader("dev_quick_test_cli", str(SCRIPT))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[LOADER.name] = MODULE
SPEC.loader.exec_module(MODULE)


def digest_tree(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


class DevQuickTestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.state_directory = tempfile.TemporaryDirectory()
        self.previous_state = os.environ.get("DEV_QUICK_TEST_STATE_DIR")
        os.environ["DEV_QUICK_TEST_STATE_DIR"] = self.state_directory.name

    def tearDown(self) -> None:
        if self.previous_state is None:
            os.environ.pop("DEV_QUICK_TEST_STATE_DIR", None)
        else:
            os.environ["DEV_QUICK_TEST_STATE_DIR"] = self.previous_state
        self.state_directory.cleanup()

    def run_main(self, *arguments: str) -> tuple[int, str, str]:
        from contextlib import redirect_stderr, redirect_stdout
        from io import StringIO

        output = StringIO()
        error = StringIO()
        with redirect_stdout(output), redirect_stderr(error):
            code = MODULE.main(list(arguments))
        return code, output.getvalue(), error.getvalue()

    def write_project(
        self,
        root: Path,
        *,
        unit: str = "example",
        state: str = "complete",
        phase: str = "report",
        result: str = "implemented",
        task_status: str = "resolved",
        weak_statuses: tuple[str, str, str] = ("pass", "pass", "pass"),
        source_unit: str = "none",
    ) -> None:
        root.mkdir(parents=True, exist_ok=True)
        (root / "requirements.md").write_text("# Requirement\n\nReturn a stable response.\n", encoding="utf-8")
        (root / "src").mkdir(exist_ok=True)
        (root / "src" / "api.py").write_text("def response():\n    return {'ok': True}\n", encoding="utf-8")
        (root / "AGENTS.md").write_text(MODULE.managed_rules() + "\n", encoding="utf-8")
        input_revision = MODULE.digest_specs(root, ["path:requirements.md"])
        scope_revision = MODULE.digest_specs(root, ["path:src"])
        frozen_revision = scope_revision if phase in {"semantic-and-mock-test", "report"} else "none"
        final_evidence = "report recorded" if state == "complete" else "none"
        (root / f"QUICK-TEST-{unit}.md").write_text(
            f"""# Quick Test: {unit}

<!-- dev-quick-test:unit unit={unit} schema=2 -->

## Tasks

| ID | Task | Development check | Status | Evidence | Disposition |
| --- | --- | --- | --- | --- | --- |
| T001 | Implement endpoint | Syntax check | {task_status} | {'syntax passed' if task_status == 'resolved' else 'none'} | none |

## Weak Checks

| ID | Kind | Scenario | Command | Expected | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| W001 | semantic | Requirement mapping | source inspection | Contract matches | {weak_statuses[0]} | {'mapping recorded' if weak_statuses[0] != 'pending' else 'none'} |
| W002 | typecheck | Changed scope | python -m compileall src | Exit code 0 | {weak_statuses[1]} | {'exit recorded' if weak_statuses[1] != 'pending' else 'none'} |
| W003 | mock | Normal input | python tests/mock_api.py | Expected response | {weak_statuses[2]} | {'response recorded' if weak_statuses[2] != 'pending' else 'none'} |

## Report

- Successful results: `implementation recorded`
- Failed results: `{'weak validation failed' if any(status in {'fail', 'blocked', 'not_available'} for status in weak_statuses) else 'none'}`
- Coverage gaps: `{'failed checks remain' if any(status in {'fail', 'blocked', 'not_available'} for status in weak_statuses) else 'none'}`
- Next repair plan: `{'create a new repair unit' if any(status in {'fail', 'blocked', 'not_available'} for status in weak_statuses) else 'none'}`
- User action: `start a new unit when repair is required`
""",
            encoding="utf-8",
        )
        (root / "QUICK-TESTS.md").write_text(
            f"""# Quick Test Registry

<!-- dev-quick-test:registry schema=2 -->

## Unit: `{unit}`

- State: `{state}`
- Phase: `{phase}`
- Result: `{result}`
- Current report: `QUICK-TEST-{unit}.md`
- Source unit: `{source_unit}`
- Authoritative inputs: `["path:requirements.md"]`
- Input revision: `{input_revision}`
- Implementation scope: `["path:src"]`
- Dependencies: `[]`
- Blocker type: `none`
- Blockers: `none`
- Resume condition: `none`
- Disposition: `none`
- Frozen revision: `{frozen_revision}`
- Final evidence: `{final_evidence}`
""",
            encoding="utf-8",
        )

    def test_empty_invocation_prints_core_help_only(self) -> None:
        code, output, _ = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("--list-projects", output)
        self.assertIn("--doctor", output)
        self.assertNotIn("--migrate", output)
        self.assertNotIn("--handoff", output)

    def test_init_is_idempotent_and_registers_project(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(self.run_main("--init", str(root))[0], 0)
            before = digest_tree(root)
            self.assertEqual(self.run_main("--init", str(root))[0], 0)
            self.assertEqual(before, digest_tree(root))
            code, output, _ = self.run_main("--list-projects")
            self.assertEqual(code, 0)
            self.assertIn(f"- {root.resolve()}: schema=2, status=available", output)

    def test_list_projects_preserves_unavailable_entry(self) -> None:
        root = Path(self.state_directory.name) / "project"
        root.mkdir()
        self.assertEqual(self.run_main("--init", str(root))[0], 0)
        moved = root.with_name("moved")
        root.rename(moved)
        code, output, _ = self.run_main("--list-projects")
        self.assertEqual(code, 0)
        self.assertIn(f"- {root.resolve()}: schema=unavailable", output)

    def test_framework_conflict_refuses_init(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "AGENTS.md").write_text("<!-- dev-review-loop:rules:start schema=4 -->\n", encoding="utf-8")
            code, _, error = self.run_main("--init", str(root))
            self.assertEqual(code, 1)
            self.assertIn("another development workflow", error)

    def test_valid_completed_project_passes_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root)
            before = digest_tree(root)
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 0)
            self.assertIn("Quick-test check passed", output)
            self.assertEqual(before, digest_tree(root))

    def test_archive_complete_unit_keeps_project_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root)
            code, output, error = self.run_main("--archive", str(root), "--unit", "example")
            self.assertEqual((code, error), (0, ""))
            self.assertIn("Archived quick-test unit: example", output)
            self.assertTrue((root / "archive" / "QUICK-TEST-example.md").is_file())
            self.assertIn("archive/QUICK-TEST-example.md", (root / "QUICK-TESTS.md").read_text(encoding="utf-8"))
            self.assertEqual(self.run_main("--check", str(root))[0], 0)
            status_code, status_output, _ = self.run_main("--status", str(root), "--unit", "example")
            self.assertEqual(status_code, 0)
            self.assertIn("TASK: pending=0", status_output)

    def test_error_messages_reference_schema_two(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "AGENTS.md").write_text("# empty\n", encoding="utf-8")
            (root / "QUICK-TESTS.md").write_text("# empty\n", encoding="utf-8")
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 1)
            self.assertIn("schema 2", output)
            self.assertNotIn("schema 1", output)

    def test_archive_rejects_noncomplete_unit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root, state="active", phase="development", result="pending", task_status="pending", weak_statuses=("pending", "pending", "pending"))
            code, _, error = self.run_main("--archive", str(root), "--unit", "example")
            self.assertEqual(code, 1)
            self.assertIn("complete unit", error)
            self.assertTrue((root / "QUICK-TEST-example.md").is_file())

    def test_failed_weak_check_still_allows_complete_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root, weak_statuses=("pass", "fail", "blocked"))
            self.assertEqual(self.run_main("--check", str(root))[0], 0)

    def test_missing_typecheck_and_blocked_mock_still_complete(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root, weak_statuses=("pass", "not_available", "blocked"))
            self.assertEqual(self.run_main("--check", str(root))[0], 0)

    def test_not_available_is_only_valid_for_typecheck(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root, weak_statuses=("not_available", "pass", "pass"))
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 1)
            self.assertIn("DQT214", output)

    def test_frozen_revision_detects_scope_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root)
            (root / "src" / "api.py").write_text("def response():\n    return {'ok': False}\n", encoding="utf-8")
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 1)
            self.assertIn("DQT124", output)

    def test_started_repair_allows_completed_source_scope_to_change(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "project"
            repair_root = Path(temporary) / "repair-fixture"
            self.write_project(root)
            self.write_project(
                repair_root,
                unit="repair",
                state="active",
                phase="development",
                result="pending",
                task_status="pending",
                weak_statuses=("pending", "pending", "pending"),
                source_unit="example",
            )
            (root / "QUICK-TEST-repair.md").write_bytes((repair_root / "QUICK-TEST-repair.md").read_bytes())
            repair_section = (repair_root / "QUICK-TESTS.md").read_text(encoding="utf-8").split("## Unit: `repair`", 1)[1]
            with (root / "QUICK-TESTS.md").open("a", encoding="utf-8") as registry:
                registry.write("\n## Unit: `repair`" + repair_section)
            (root / "src" / "api.py").write_text("def response():\n    return {'ok': False}\n", encoding="utf-8")
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 0, output)

    def test_pending_repair_does_not_hide_completed_source_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "project"
            repair_root = Path(temporary) / "repair-fixture"
            self.write_project(root)
            self.write_project(
                repair_root,
                unit="repair",
                state="pending",
                phase="plan",
                result="pending",
                task_status="pending",
                weak_statuses=("pending", "pending", "pending"),
                source_unit="example",
            )
            (root / "QUICK-TEST-repair.md").write_bytes((repair_root / "QUICK-TEST-repair.md").read_bytes())
            repair_section = (repair_root / "QUICK-TESTS.md").read_text(encoding="utf-8").split("## Unit: `repair`", 1)[1]
            with (root / "QUICK-TESTS.md").open("a", encoding="utf-8") as registry:
                registry.write("\n## Unit: `repair`" + repair_section)
            (root / "src" / "api.py").write_text("def response():\n    return {'ok': False}\n", encoding="utf-8")
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 1)
            self.assertIn("DQT124", output)

    def test_started_dependency_allows_completed_shared_scope_to_change(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "project"
            repair_root = Path(temporary) / "repair-fixture"
            self.write_project(root)
            self.write_project(
                repair_root,
                unit="followup",
                state="active",
                phase="development",
                result="pending",
                task_status="pending",
                weak_statuses=("pending", "pending", "pending"),
            )
            (root / "QUICK-TEST-followup.md").write_bytes((repair_root / "QUICK-TEST-followup.md").read_bytes())
            repair_section = (repair_root / "QUICK-TESTS.md").read_text(encoding="utf-8").split("## Unit: `followup`", 1)[1]
            repair_section = repair_section.replace("- Dependencies: `[]`", '- Dependencies: `["example"]`')
            with (root / "QUICK-TESTS.md").open("a", encoding="utf-8") as registry:
                registry.write("\n## Unit: `followup`" + repair_section)
            (root / "src" / "api.py").write_text("def response():\n    return {'ok': False}\n", encoding="utf-8")
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 0, output)

    def test_source_unit_must_be_complete(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root, source_unit="missing")
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 1)
            self.assertIn("DQT127", output)

    def test_source_unit_rejects_self_reference(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root, source_unit="example")
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 1)
            self.assertIn("DQT136", output)

    def test_development_phase_rejects_completed_weak_check(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(
                root,
                state="active",
                phase="development",
                result="pending",
                task_status="pending",
                weak_statuses=("pass", "pending", "pending"),
            )
            code, output, _ = self.run_main("--check", str(root))
            self.assertEqual(code, 1)
            self.assertIn("DQT218", output)

    def test_pause_resume_and_status_counts(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(
                root,
                state="active",
                phase="development",
                result="pending",
                task_status="pending",
                weak_statuses=("pending", "pending", "pending"),
            )
            self.assertEqual(self.run_main("--pause", str(root), "--unit", "example")[0], 0)
            self.assertEqual(self.run_main("--resume", str(root), "--unit", "example")[0], 0)
            code, output, _ = self.run_main("--status", str(root), "--unit", "example")
            self.assertEqual(code, 0)
            self.assertIn("TASK: pending=1", output)
            self.assertIn("WEAK: pending=3", output)

    def test_refresh_backs_up_old_agents_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.assertEqual(self.run_main("--init", str(root))[0], 0)
            agents = root / "AGENTS.md"
            old = agents.read_text(encoding="utf-8")
            agents.write_text(old.replace("# Dev Quick Test", "# Old Quick Test", 1), encoding="utf-8")
            self.assertEqual(self.run_main("--init", str(root))[0], 0)
            backup = root / ".dev-quick-test" / "backups" / "AGENTS.old.md"
            self.assertTrue(backup.is_file())
            self.assertIn("# Old Quick Test", backup.read_text(encoding="utf-8"))

    def test_concurrent_init_preserves_registrations(self) -> None:
        roots = [Path(self.state_directory.name) / f"project-{index}" for index in range(8)]
        for root in roots:
            root.mkdir()
        environment = os.environ.copy()
        with ThreadPoolExecutor(max_workers=len(roots)) as executor:
            results = list(executor.map(lambda root: subprocess.run([sys.executable, str(SCRIPT), "--init", str(root)], env=environment, capture_output=True, text=True, check=False), roots))
        self.assertTrue(all(result.returncode == 0 for result in results))
        registry = json.loads(MODULE.project_registry_path().read_text(encoding="utf-8"))
        self.assertEqual({item["path"] for item in registry["projects"]}, {str(root.resolve()) for root in roots})

    def test_doctor_is_read_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.write_project(root)
            before = digest_tree(root)
            os.environ["DEV_QUICK_TEST_DOCTOR_CHILD"] = "1"
            try:
                code, output, _ = self.run_main("--doctor", str(root))
            finally:
                os.environ.pop("DEV_QUICK_TEST_DOCTOR_CHILD", None)
            self.assertEqual(code, 0)
            self.assertIn("Doctor passed", output)
            self.assertEqual(before, digest_tree(root))


if __name__ == "__main__":
    unittest.main()
