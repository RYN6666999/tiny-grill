"""tiny-grill 自動化測試套件（含 DAG 屬性測試與邊界/惡意輸入防禦測試）。"""

from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from render_graph import render_plan_to_html  # noqa: E402
from validate_plan import validate_plan_data  # noqa: E402
from verify_traces import verify_trace_content, verify_traces  # noqa: E402


def _make_valid_plan() -> dict:
    return {
        "title": "測試專案",
        "track": "Software",
        "first_push": "1.1 建立契約",
        "invariants": ["任何重試不得產生重複寫入"],
        "nodes": [
            {
                "id": "Node-1",
                "title": "核心契約",
                "deps": [],
                "subtasks": [
                    {
                        "id": "1.1",
                        "title": "定義 Schema",
                        "model": "pro",
                        "spec": "輸入輸出鎖死為 JSON Schema",
                        "verify": "python3 -m unittest 覆蓋所有邊界輸入且 exit code = 0",
                    }
                ],
            },
            {
                "id": "Node-2",
                "title": "API 路由",
                "deps": ["Node-1"],
                "subtasks": [
                    {
                        "id": "2.1",
                        "title": "建立端點",
                        "model": "flash",
                        "spec": "呼叫 Node-1 驗證器",
                        "verify": "整合測試驗證 200 與 400 回應碼",
                    }
                ],
            },
        ],
    }


def _make_valid_trace(node_id: str = "1.1") -> str:
    return (
        f"=== NODE: {node_id} | MODEL: pro | TIMESTAMP: 2026-12-03T00:00:00Z ===\n"
        "[MODIFIED FILES]\n"
        "- src/schema.py (L1-L25)\n\n"
        "[EXECUTED COMMANDS & RAW OUTPUT]\n"
        "$ python3 -m unittest\n"
        "Ran 4 tests in 0.01s\nOK\n"
        "EXIT_CODE: 0\n\n"
        "[SELF-CHECK AGAINST ACCEPTANCE]\n"
        "- 邊界輸入全數通過: PASS\n"
    )


class ValidatePlanTests(unittest.TestCase):
    def test_valid_plan_passes(self) -> None:
        self.assertEqual(validate_plan_data(_make_valid_plan()), [])

    def test_missing_invariants_rejected(self) -> None:
        plan = _make_valid_plan()
        plan["invariants"] = []
        errors = validate_plan_data(plan)
        self.assertTrue(any("invariants" in e for e in errors))

    def test_weak_verify_rejected(self) -> None:
        plan = _make_valid_plan()
        plan["nodes"][0]["subtasks"][0]["verify"] = "OK"
        errors = validate_plan_data(plan)
        self.assertTrue(any("空泛" in e for e in errors))

    def test_cycle_detected(self) -> None:
        plan = _make_valid_plan()
        plan["nodes"][0]["deps"] = ["Node-2"]
        errors = validate_plan_data(plan)
        self.assertTrue(any("環路" in e for e in errors))

    def test_property_random_dag_and_forced_cycle(self) -> None:
        """屬性測試：隨機生成的有向無環圖必通過；任意加入一條反向邊成環必被攔截。"""
        rng = random.Random(42)
        for trial in range(25):
            n_nodes = rng.randint(2, 8)
            nodes = []
            for i in range(n_nodes):
                # 只允許依賴編號比自己小的節點，保證天然無環
                deps = [f"N-{j}" for j in range(i) if rng.random() < 0.4]
                nodes.append(
                    {
                        "id": f"N-{i}",
                        "title": f"節點 {i}",
                        "deps": deps,
                        "subtasks": [
                            {
                                "id": f"{i}.1",
                                "title": f"子任務 {i}.1",
                                "model": rng.choice(["pro", "flash", "flash_lite"]),
                                "spec": "固定輸出結構",
                                "verify": f"trial {trial} 檢查 exit code = 0",
                            }
                        ],
                    }
                )
            plan = {
                "title": f"PBT-{trial}",
                "track": rng.choice(["Software", "Strategy"]),
                "invariants": ["不可出現未定義依賴"],
                "nodes": nodes,
            }
            self.assertEqual(validate_plan_data(plan), [])

            # 強制製造一條從 N-0 連回最後一個節點鏈上的環（若存在邊）
            if nodes[-1]["deps"]:
                first_dep = nodes[-1]["deps"][0]
                dep_idx = int(first_dep.split("-")[1])
                nodes[dep_idx]["deps"].append(nodes[-1]["id"])
                cycle_errors = validate_plan_data(plan)
                self.assertTrue(any("環路" in e for e in cycle_errors))


class VerifyTracesTests(unittest.TestCase):
    def test_valid_trace_passes(self) -> None:
        self.assertEqual(verify_trace_content(_make_valid_trace(), "1.1.log"), [])

    def test_nonzero_exit_code_rejected(self) -> None:
        bad = _make_valid_trace().replace("EXIT_CODE: 0", "EXIT_CODE: 1")
        errors = verify_trace_content(bad, "1.1.log")
        self.assertTrue(any("非零 EXIT_CODE" in e for e in errors))

    def test_missing_command_rejected(self) -> None:
        bad = _make_valid_trace().replace("$ python3 -m unittest\n", "")
        errors = verify_trace_content(bad, "1.1.log")
        self.assertTrue(any("$ <command>" in e for e in errors))

    def test_audit_flag_requires_audit_log(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_path = root / "plan.json"
            traces_dir = root / "traces"
            traces_dir.mkdir()
            plan_path.write_text(json.dumps(_make_valid_plan()), encoding="utf-8")
            (traces_dir / "1.1.log").write_text(_make_valid_trace("1.1"), encoding="utf-8")
            (traces_dir / "2.1.log").write_text(_make_valid_trace("2.1"), encoding="utf-8")

            self.assertEqual(verify_traces(plan_path, traces_dir, require_audit=False), [])
            audit_errors = verify_traces(plan_path, traces_dir, require_audit=True)
            self.assertTrue(any("audit.log" in e for e in audit_errors))

            (traces_dir / "audit.log").write_text(_make_valid_trace("audit"), encoding="utf-8")
            self.assertEqual(verify_traces(plan_path, traces_dir, require_audit=True), [])


class RenderGraphTests(unittest.TestCase):
    def test_script_tag_breakout_escaped(self) -> None:
        plan = _make_valid_plan()
        plan["invariants"] = ["防禦 </script><script>alert(1)</script> 注入"]
        html = render_plan_to_html(plan)
        self.assertIn("<\\/script>", html)
        self.assertNotIn("</script><script>alert(1)", html)

    def test_cli_aborts_on_invalid_plan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_path = root / "bad_plan.json"
            out_path = root / "graph.html"
            bad_plan = _make_valid_plan()
            bad_plan["invariants"] = []
            plan_path.write_text(json.dumps(bad_plan), encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "render_graph.py"), str(plan_path), str(out_path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertFalse(out_path.exists())


if __name__ == "__main__":
    unittest.main()
