#!/usr/bin/env python3
"""將 .grill/plan.json 渲染為互動式動態影響拓撲圖 (.grill/graph.html)。

無需任何外部套件或網路連線，純 HTML + SVG + Vanilla JS 單檔輸出。
支援：
1. DAG 自動分層排版
2. 點擊節點即高亮「上游依賴」與「下游連鎖影響 (Blast Radius)」，淡出無關節點
3. 右側即時展開該粗框架節點下的所有超細子類目、模型分級與驗收條件
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>tiny-grill 分形總綱與影響拓撲圖</title>
<style>
  :root {
    --bg: #0b0f17;
    --panel: #121826;
    --card: #1a2234;
    --border: #2a354d;
    --text: #e6edf7;
    --muted: #8b9bb4;
    --focus: #60a5fa;
    --upstream: #fbbf24;
    --downstream: #f87171;
    --edge: #334155;
    --pro: #c084fc;
    --flash: #34d399;
    --lite: #94a3b8;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans TC", sans-serif;
    background: var(--bg);
    color: var(--text);
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
  }
  header {
    padding: 12px 20px;
    background: var(--panel);
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }
  header h1 {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 0.3px;
  }
  .meta {
    display: flex;
    gap: 12px;
    font-size: 12px;
    color: var(--muted);
    align-items: center;
  }
  .legend {
    display: flex;
    gap: 14px;
    font-size: 12px;
  }
  .legend span {
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    display: inline-block;
  }
  .main {
    display: flex;
    flex: 1;
    overflow: hidden;
  }
  .canvas-wrap {
    flex: 1;
    position: relative;
    overflow: auto;
    background: radial-gradient(circle at 20% 20%, #111827 0%, var(--bg) 70%);
  }
  svg#edges {
    position: absolute;
    top: 0;
    left: 0;
    pointer-events: none;
  }
  .edge-path {
    fill: none;
    stroke: var(--edge);
    stroke-width: 2;
    transition: opacity 0.2s, stroke 0.2s, stroke-width 0.2s;
  }
  .edge-path.dimmed { opacity: 0.12; }
  .edge-path.upstream {
    stroke: var(--upstream);
    stroke-width: 2.8;
    stroke-dasharray: 6 4;
    animation: flow 1s linear infinite;
  }
  .edge-path.downstream {
    stroke: var(--downstream);
    stroke-width: 2.8;
    stroke-dasharray: 6 4;
    animation: flow 0.8s linear infinite;
  }
  @keyframes flow {
    from { stroke-dashoffset: 20; }
    to { stroke-dashoffset: 0; }
  }
  .node-card {
    position: absolute;
    width: 240px;
    background: var(--card);
    border: 1.5px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
    cursor: pointer;
    transition: transform 0.15s, border-color 0.2s, opacity 0.2s, box-shadow 0.2s;
    user-select: none;
  }
  .node-card:hover { transform: translateY(-2px); border-color: #475569; }
  .node-card.dimmed { opacity: 0.22; }
  .node-card.selected {
    border-color: var(--focus);
    box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.25);
  }
  .node-card.upstream {
    border-color: var(--upstream);
    box-shadow: 0 0 0 2px rgba(251, 191, 36, 0.2);
  }
  .node-card.downstream {
    border-color: var(--downstream);
    box-shadow: 0 0 0 2px rgba(248, 113, 113, 0.25);
  }
  .node-id {
    font-size: 11px;
    font-weight: 700;
    color: var(--focus);
    text-transform: uppercase;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
  }
  .node-title {
    font-size: 14px;
    font-weight: 600;
    line-height: 1.35;
    margin-bottom: 8px;
  }
  .node-stats {
    font-size: 11px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
  }
  aside {
    width: 400px;
    background: var(--panel);
    border-left: 1px solid var(--border);
    padding: 18px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .badge {
    font-size: 10px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    text-transform: uppercase;
  }
  .badge.pro { background: rgba(192, 132, 252, 0.16); color: var(--pro); border: 1px solid rgba(192, 132, 252, 0.4); }
  .badge.flash { background: rgba(52, 211, 153, 0.16); color: var(--flash); border: 1px solid rgba(52, 211, 153, 0.4); }
  .badge.flash_lite { background: rgba(148, 163, 184, 0.16); color: var(--lite); border: 1px solid rgba(148, 163, 184, 0.4); }
  .subtask {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 12px;
  }
  .subtask-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    margin-bottom: 6px;
  }
  .subtask-title { font-size: 13px; font-weight: 600; }
  .subtask-spec { font-size: 12px; color: #cbd5e1; line-height: 1.45; margin-bottom: 6px; }
  .subtask-verify { font-size: 11px; color: #93c5fd; background: rgba(59, 130, 246, 0.1); padding: 4px 8px; border-radius: 5px; }
  .section-label { font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.6px; }
  .impact-box {
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 12px;
    font-size: 12px;
    line-height: 1.5;
  }
  .pill-btn {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text);
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 12px;
    cursor: pointer;
  }
  .pill-btn:hover { border-color: var(--focus); }
</style>
</head>
<body>
<header>
  <div>
    <h1 id="project-title">tiny-grill 分形總綱</h1>
    <div class="meta" id="project-meta"></div>
  </div>
  <div class="legend">
    <span><i class="dot" style="background:var(--focus)"></i>目前選取</span>
    <span><i class="dot" style="background:var(--upstream)"></i>上游依賴</span>
    <span><i class="dot" style="background:var(--downstream)"></i>下游波及 (Blast Radius)</span>
    <button class="pill-btn" onclick="clearSelection()">重置視角</button>
  </div>
</header>
<div class="main">
  <div class="canvas-wrap" id="canvas">
    <svg id="edges"></svg>
  </div>
  <aside id="sidebar">
    <div class="section-label">點擊左側任一大方塊</div>
    <p style="font-size:13px; color:var(--muted); line-height:1.6;">
      選取節點後，圖上會即時顯示「一發動、萬法牽」的連鎖影響範圍，並在這裡展開該節點下的超細子類目、模型分級與驗收條件。
    </p>
  </aside>
</div>
<script>
const PLAN = __PLAN_JSON__;

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

const nodes = PLAN.nodes || [];
const nodeMap = Object.fromEntries(nodes.map(n => [n.id, n]));

// 計算拓撲層級 (Column)
const levelCache = {};
function getLevel(id, visiting = new Set()) {
  if (levelCache[id] !== undefined) return levelCache[id];
  if (visiting.has(id)) return 0;
  visiting.add(id);
  const n = nodeMap[id];
  if (!n || !n.deps || n.deps.length === 0) {
    levelCache[id] = 0;
    return 0;
  }
  const maxDep = Math.max(...n.deps.map(d => getLevel(d, visiting)));
  levelCache[id] = maxDep + 1;
  return levelCache[id];
}
nodes.forEach(n => getLevel(n.id));

const columns = {};
nodes.forEach(n => {
  const lvl = levelCache[n.id] || 0;
  if (!columns[lvl]) columns[lvl] = [];
  columns[lvl].push(n);
});

const COL_W = 310;
const ROW_H = 140;
const PAD_X = 50;
const PAD_Y = 50;

const positions = {};
let maxX = 800, maxY = 600;
Object.entries(columns).forEach(([lvl, list]) => {
  list.forEach((n, idx) => {
    const x = PAD_X + Number(lvl) * COL_W;
    const y = PAD_Y + idx * ROW_H;
    positions[n.id] = { x, y, w: 240, h: 98 };
    maxX = Math.max(maxX, x + 320);
    maxY = Math.max(maxY, y + 180);
  });
});

// 建立上下游遞迴索引
function getAncestors(id, acc = new Set()) {
  const n = nodeMap[id];
  if (!n || !n.deps) return acc;
  n.deps.forEach(d => {
    if (!acc.has(d)) {
      acc.add(d);
      getAncestors(d, acc);
    }
  });
  return acc;
}

const reverseDeps = {};
nodes.forEach(n => { reverseDeps[n.id] = []; });
nodes.forEach(n => {
  (n.deps || []).forEach(d => {
    if (reverseDeps[d]) reverseDeps[d].push(n.id);
  });
});

function getDescendants(id, acc = new Set()) {
  (reverseDeps[id] || []).forEach(child => {
    if (!acc.has(child)) {
      acc.add(child);
      getDescendants(child, acc);
    }
  });
  return acc;
}

// 渲染 Header
document.getElementById("project-title").textContent = PLAN.title || "tiny-grill 分形總綱";
const invCount = (PLAN.invariants || []).length;
document.getElementById("project-meta").innerHTML =
  `<span>軌道：${esc(PLAN.track || "未指定")}</span>` +
  `<span>節點數：${nodes.length}</span>` +
  `<span>不變量：${invCount}</span>` +
  (PLAN.first_push ? `<span>飛輪第一推：${esc(PLAN.first_push)}</span>` : "");

const canvas = document.getElementById("canvas");
const svg = document.getElementById("edges");
svg.setAttribute("width", maxX);
svg.setAttribute("height", maxY);

// 畫連線
const edgeElements = [];
nodes.forEach(n => {
  (n.deps || []).forEach(d => {
    const p1 = positions[d];
    const p2 = positions[n.id];
    if (!p1 || !p2) return;
    const x1 = p1.x + p1.w;
    const y1 = p1.y + p1.h / 2;
    const x2 = p2.x;
    const y2 = p2.y + p2.h / 2;
    const cx = (x1 + x2) / 2;
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", `M ${x1} ${y1} C ${cx} ${y1}, ${cx} ${y2}, ${x2} ${y2}`);
    path.setAttribute("class", "edge-path");
    path.dataset.from = d;
    path.dataset.to = n.id;
    svg.appendChild(path);
    edgeElements.push(path);
  });
});

// 畫節點卡片
const cardElements = {};
nodes.forEach(n => {
  const pos = positions[n.id];
  const card = document.createElement("div");
  card.className = "node-card";
  card.style.left = pos.x + "px";
  card.style.top = pos.y + "px";
  const subCount = (n.subtasks || []).length;
  const blastCount = getDescendants(n.id).size;
  card.innerHTML = `
    <div class="node-id"><span>${esc(n.id)}</span><span>波及 ${blastCount} 節點</span></div>
    <div class="node-title">${esc(n.title)}</div>
    <div class="node-stats"><span>子類目：${subCount}</span><span>依賴：${(n.deps || []).length}</span></div>
  `;
  card.onclick = () => selectNode(n.id);
  canvas.appendChild(card);
  cardElements[n.id] = card;
});

function selectNode(id) {
  const n = nodeMap[id];
  if (!n) return;
  const ups = getAncestors(id);
  const downs = getDescendants(id);

  Object.entries(cardElements).forEach(([nid, el]) => {
    el.classList.remove("selected", "upstream", "downstream", "dimmed");
    if (nid === id) el.classList.add("selected");
    else if (ups.has(nid)) el.classList.add("upstream");
    else if (downs.has(nid)) el.classList.add("downstream");
    else el.classList.add("dimmed");
  });

  edgeElements.forEach(edge => {
    edge.classList.remove("upstream", "downstream", "dimmed");
    const { from, to } = edge.dataset;
    if ((from === id || downs.has(from)) && downs.has(to)) {
      edge.classList.add("downstream");
    } else if ((ups.has(from)) && (ups.has(to) || to === id)) {
      edge.classList.add("upstream");
    } else {
      edge.classList.add("dimmed");
    }
  });

  renderSidebar(n, ups, downs);
}

function renderInvariantsHtml() {
  const invs = PLAN.invariants || [];
  if (!invs.length) return "";
  const items = invs.map((inv, idx) =>
    `<div style="font-size:12px; color:var(--text); padding:6px 8px; background:var(--card); border:1px solid var(--border); border-radius:6px;">
       <strong style="color:var(--upstream)">INV-${idx + 1}:</strong> ${esc(inv)}
     </div>`
  ).join("");
  return `<div class="section-label" style="margin-top:6px;">硬性不變量 (${invs.length})</div>${items}`;
}

function renderDefaultSidebar() {
  const sidebar = document.getElementById("sidebar");
  sidebar.innerHTML = `
    <div class="section-label">點擊左側任一大方塊</div>
    <p style="font-size:13px; color:var(--muted); line-height:1.6;">
      選取節點後，圖上會即時顯示「一發動、萬法牽」的連鎖影響範圍，並在這裡展開該節點下的超細子類目、模型分級與驗收條件。
    </p>
    ${renderInvariantsHtml()}
  `;
}

function clearSelection() {
  Object.values(cardElements).forEach(el => el.classList.remove("selected", "upstream", "downstream", "dimmed"));
  edgeElements.forEach(edge => edge.classList.remove("upstream", "downstream", "dimmed"));
  renderDefaultSidebar();
}

renderDefaultSidebar();

function renderSidebar(n, ups, downs) {
  const sidebar = document.getElementById("sidebar");
  const upNames = [...ups].map(i => esc(nodeMap[i]?.id || i)).join(", ") || "無（起點節點）";
  const downNames = [...downs].map(i => esc(nodeMap[i]?.id || i)).join(", ") || "無（孤立／終端節點，改動不波及他人）";
  const subsHtml = (n.subtasks || []).map(st => {
    const m = esc((st.model || "flash").toLowerCase());
    return `
      <div class="subtask">
        <div class="subtask-head">
          <div class="subtask-title">${esc(st.id)} ${esc(st.title)}</div>
          <span class="badge ${m}">${m}</span>
        </div>
        <div class="subtask-spec">${esc(st.spec || "")}</div>
        <div class="subtask-verify">驗收：${esc(st.verify || "需附 Tool Trace")}</div>
      </div>
    `;
  }).join("");

  sidebar.innerHTML = `
    <div>
      <div class="section-label">${esc(n.id)}</div>
      <h2 style="margin:4px 0 0; font-size:17px;">${esc(n.title)}</h2>
    </div>
    <div class="impact-box">
      <div><strong style="color:var(--upstream)">上游依賴：</strong>${upNames}</div>
      <div><strong style="color:var(--downstream)">下游波及：</strong>${downNames}</div>
    </div>
    <div class="section-label">超細子類目 (${(n.subtasks || []).length})</div>
    ${subsHtml || '<div style="color:var(--muted);font-size:13px;">尚無子類目</div>'}
    ${renderInvariantsHtml()}
  `;
}
</script>
</body>
</html>
"""


def render_plan_to_html(data: Any) -> str:
    """將已驗證的 plan dict 編譯為單檔 HTML 字串，並跳脫 </script> 避免標籤提早閉合。"""
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return HTML_TEMPLATE.replace("__PLAN_JSON__", payload)


def main() -> int:
    if len(sys.argv) < 3:
        print("用法: python3 render_graph.py <plan.json> <output.html> [--skip-validate]", file=sys.stderr)
        return 1

    plan_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])
    skip_validate = "--skip-validate" in sys.argv[3:]

    data: Any = json.loads(plan_path.read_text(encoding="utf-8"))
    if not skip_validate:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from validate_plan import validate_plan_data

        errors = validate_plan_data(data)
        if errors:
            print(f"[FAIL] {plan_path} 未通過結構驗證，中止渲染：", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    html = render_plan_to_html(data)
    out_path.write_text(html, encoding="utf-8")
    print(f"已產出動態影響拓撲圖：{out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
