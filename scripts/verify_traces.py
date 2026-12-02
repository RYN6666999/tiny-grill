#!/usr/bin/env python3
"""機讀檢查 .grill/traces/*.log 是否符合 Tool Trace 硬性契約，杜絕口頭交差。

用法:
    python3 verify_traces.py <plan.json> <traces_dir> [--audit]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

HEADER_RE = re.compile(
    r"^===\s*NODE:\s*(?P<node>\S+)\s*\|\s*MODEL:\s*(?P<model>pro|flash|flash_lite)\s*\|\s*TIMESTAMP:\s*(?P<ts>\S+)\s*===$"
)
EXIT_CODE_RE = re.compile(r"^EXIT_CODE:\s*(-?\d+)\s*$")


def verify_trace_content(content: str, label: str) -> list[str]:
    """檢查單一 trace log 內容是否符合契約，回傳錯誤列表。"""
    errors: list[str] = []
    lines = content.splitlines()
    if not lines:
        return [f"{label}: Trace 檔案為空"]

    if not HEADER_RE.match(lines[0].strip()):
        errors.append(
            f"{label}: 第一行標頭格式不符，應為 '=== NODE: <id> | MODEL: <pro|flash|flash_lite> | TIMESTAMP: <ISO8601> ==='"
        )

    if "[EXECUTED COMMANDS & RAW OUTPUT]" not in content:
        errors.append(f"{label}: 缺少 '[EXECUTED COMMANDS & RAW OUTPUT]' 區塊")
    else:
        cmd_block = content.split("[EXECUTED COMMANDS & RAW OUTPUT]", 1)[1]
        if "[SELF-CHECK AGAINST ACCEPTANCE]" in cmd_block:
            cmd_block = cmd_block.split("[SELF-CHECK AGAINST ACCEPTANCE]", 1)[0]

        block_lines = [ln.rstrip() for ln in cmd_block.splitlines() if ln.strip()]
        has_cmd = any(ln.lstrip().startswith("$ ") and len(ln.lstrip()) > 2 for ln in block_lines)
        exit_matches = [EXIT_CODE_RE.match(ln.strip()) for ln in block_lines]
        exit_codes = [int(m.group(1)) for m in exit_matches if m]

        if not has_cmd:
            errors.append(f"{label}: '[EXECUTED COMMANDS & RAW OUTPUT]' 內缺少實際執行的 '$ <command>'")
        if not exit_codes:
            errors.append(f"{label}: '[EXECUTED COMMANDS & RAW OUTPUT]' 內缺少 'EXIT_CODE: <num>'")
        elif any(code != 0 for code in exit_codes):
            errors.append(f"{label}: 偵測到非零 EXIT_CODE ({exit_codes})，不可宣稱完成")

    if "[SELF-CHECK AGAINST ACCEPTANCE]" not in content:
        errors.append(f"{label}: 缺少 '[SELF-CHECK AGAINST ACCEPTANCE]' 區塊")
    else:
        check_block = content.split("[SELF-CHECK AGAINST ACCEPTANCE]", 1)[1]
        check_lines = [ln.strip() for ln in check_block.splitlines() if ln.strip().startswith("- ")]
        if not check_lines:
            errors.append(f"{label}: '[SELF-CHECK AGAINST ACCEPTANCE]' 內至少需有一條 '- <item>: PASS' 紀錄")
        else:
            for item in check_lines:
                if not item.upper().endswith(": PASS"):
                    errors.append(f"{label}: 驗收條目未通過 -> {item!r}")

    return errors


def verify_traces(plan_path: Path, traces_dir: Path, require_audit: bool = False) -> list[str]:
    """依 plan.json 驗證 traces_dir 內所有必要 trace 檔。"""
    if not plan_path.exists():
        return [f"找不到 plan.json：{plan_path}"]
    try:
        data: Any = json.loads(plan_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"plan.json 解析失敗：{exc}"]

    if not traces_dir.is_dir():
        return [f"找不到 traces 目錄：{traces_dir}"]

    errors: list[str] = []
    nodes = data.get("nodes", [])
    for node in nodes:
        nid = str(node.get("id", ""))
        for st in node.get("subtasks", []):
            sid = str(st.get("id", ""))
            sub_log = traces_dir / f"{sid}.log"
            node_log = traces_dir / f"{nid}.log"
            target = sub_log if sub_log.exists() else (node_log if node_log.exists() else None)
            if target is None:
                errors.append(f"缺少子任務 {sid} 的 Tool Trace（預期 {sub_log.name}）")
                continue
            errors.extend(verify_trace_content(target.read_text(encoding="utf-8"), target.name))

    if require_audit:
        audit_log = traces_dir / "audit.log"
        if not audit_log.exists():
            errors.append("缺少 Step 7 獨立審驗官日誌：audit.log")
        else:
            errors.extend(verify_trace_content(audit_log.read_text(encoding="utf-8"), "audit.log"))

    return errors


def main() -> int:
    if len(sys.argv) < 3:
        print("用法: python3 verify_traces.py <plan.json> <traces_dir> [--audit]", file=sys.stderr)
        return 1

    plan_path = Path(sys.argv[1])
    traces_dir = Path(sys.argv[2])
    require_audit = "--audit" in sys.argv[3:]

    errors = verify_traces(plan_path, traces_dir, require_audit=require_audit)
    if errors:
        print(f"[FAIL] Tool Trace 驗證未通過（共 {len(errors)} 項問題）：", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("[PASS] 所有 Tool Trace 均符合契約且指令全數成功（EXIT_CODE: 0）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
