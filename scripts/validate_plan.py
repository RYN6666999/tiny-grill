#!/usr/bin/env python3
"""驗證 .grill/plan.json 的結構完整性、DAG 無環性、不變量與驗收標準。

用法:
    python3 validate_plan.py <plan.json>
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ALLOWED_TRACKS = {"Software", "Strategy"}
ALLOWED_MODELS = {"pro", "flash", "flash_lite"}
WEAK_VERIFY_WORDS = {"ok", "done", "pass", "passed", "完成", "通過", "待補", "tbd", "todo"}


def _is_non_empty_str(val: Any) -> bool:
    return isinstance(val, str) and bool(val.strip())


def _find_cycle(graph: dict[str, list[str]]) -> list[str] | None:
    """使用三色 DFS 檢查依賴圖是否存在環，回傳環路徑或 None。"""
    state: dict[str, int] = {}  # 0=未訪, 1=訪問中, 2=已完成
    stack: list[str] = []

    def dfs(node: str) -> list[str] | None:
        state[node] = 1
        stack.append(node)
        for dep in graph.get(node, []):
            dep_state = state.get(dep, 0)
            if dep_state == 1:
                idx = stack.index(dep)
                return stack[idx:] + [dep]
            if dep_state == 0:
                cycle = dfs(dep)
                if cycle:
                    return cycle
        stack.pop()
        state[node] = 2
        return None

    for nid in graph:
        if state.get(nid, 0) == 0:
            cycle = dfs(nid)
            if cycle:
                return cycle
    return None


def validate_plan_data(data: Any) -> list[str]:
    """驗證 plan.json 資料結構，回傳錯誤訊息列表（空串列代表通過）。"""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["plan.json 頂層必須是 JSON 物件"]

    if not _is_non_empty_str(data.get("title")):
        errors.append("缺少有效的專案標題 'title'")

    track = data.get("track")
    if track not in ALLOWED_TRACKS:
        errors.append(f"'track' 必須是 {sorted(ALLOWED_TRACKS)} 之一，目前為 {track!r}")

    invariants = data.get("invariants")
    if not isinstance(invariants, list) or not invariants:
        errors.append("必須至少定義 1 條專案級硬性不變量 'invariants'（非空陣列）")
    else:
        for i, inv in enumerate(invariants):
            if not _is_non_empty_str(inv):
                errors.append(f"invariants[{i}] 不可為空字串")

    nodes = data.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        errors.append("'nodes' 必須是非空陣列")
        return errors

    node_ids: set[str] = set()
    subtask_ids: set[str] = set()
    graph: dict[str, list[str]] = defaultdict(list)

    for idx, node in enumerate(nodes):
        if not isinstance(node, dict):
            errors.append(f"nodes[{idx}] 必須是物件")
            continue

        nid = node.get("id")
        if not _is_non_empty_str(nid):
            errors.append(f"nodes[{idx}] 缺少有效的 'id'")
            continue
        if nid in node_ids:
            errors.append(f"重複的節點 id: {nid!r}")
        node_ids.add(nid)

        if not _is_non_empty_str(node.get("title")):
            errors.append(f"節點 {nid} 缺少有效的 'title'")

        deps = node.get("deps", [])
        if not isinstance(deps, list) or not all(_is_non_empty_str(d) for d in deps):
            errors.append(f"節點 {nid} 的 'deps' 必須是字串陣列")
        else:
            if nid in deps:
                errors.append(f"節點 {nid} 不可自我依賴")
            graph[nid] = list(deps)

        subtasks = node.get("subtasks")
        if not isinstance(subtasks, list) or not subtasks:
            errors.append(f"節點 {nid} 必須至少包含 1 個 'subtasks'")
            continue

        for s_idx, st in enumerate(subtasks):
            if not isinstance(st, dict):
                errors.append(f"節點 {nid}.subtasks[{s_idx}] 必須是物件")
                continue

            sid = st.get("id")
            if not _is_non_empty_str(sid):
                errors.append(f"節點 {nid}.subtasks[{s_idx}] 缺少有效的 'id'")
                continue
            if sid in subtask_ids:
                errors.append(f"重複的子任務 id: {sid!r}")
            subtask_ids.add(sid)

            if not _is_non_empty_str(st.get("title")):
                errors.append(f"子任務 {sid} 缺少有效的 'title'")

            model = st.get("model")
            if model not in ALLOWED_MODELS:
                errors.append(
                    f"子任務 {sid} 的 'model' 必須為 {sorted(ALLOWED_MODELS)} 之一，目前為 {model!r}"
                )

            if not _is_non_empty_str(st.get("spec")):
                errors.append(f"子任務 {sid} 缺少具體規格 'spec'")

            verify = st.get("verify")
            if not _is_non_empty_str(verify):
                errors.append(f"子任務 {sid} 缺少客觀驗收條件 'verify'")
            elif verify.strip().lower() in WEAK_VERIFY_WORDS or len(verify.strip()) < 4:
                errors.append(f"子任務 {sid} 的 'verify' 過於空泛（{verify!r}），請寫出可證偽的檢查標準")

    # 檢查外部/未知依賴
    for nid, deps in graph.items():
        for dep in deps:
            if dep not in node_ids:
                errors.append(f"節點 {nid} 依賴了不存在的節點 {dep!r}")

    # 若節點定義無缺漏，檢查 DAG 環路
    if not any("不存在的節點" in e or "自我依賴" in e for e in errors):
        cycle = _find_cycle(graph)
        if cycle:
            errors.append(f"偵測到依賴環路（非合法 DAG）：{' -> '.join(cycle)}")

    return errors


def validate_plan_file(plan_path: Path) -> list[str]:
    """讀取並驗證指定路徑的 plan.json。"""
    if not plan_path.exists():
        return [f"找不到檔案：{plan_path}"]
    try:
        data = json.loads(plan_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"JSON 解析失敗：{exc}"]
    return validate_plan_data(data)


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: python3 validate_plan.py <plan.json>", file=sys.stderr)
        return 1

    plan_path = Path(sys.argv[1])
    errors = validate_plan_file(plan_path)
    if errors:
        print(f"[FAIL] {plan_path} 驗證未通過（共 {len(errors)} 項錯誤）：", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"[PASS] {plan_path} 結構、DAG 與不變量契約驗證通過")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
