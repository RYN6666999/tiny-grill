# tiny-grill

> 超級加強版雙鑽石戰略審問與執行引擎（Agent Skill）。  
> **高階前導思考 × 分形總綱視覺化 × 異質模型平行施工 × 強制獨立高階審驗**。

## 核心特色

1. **開場 10 秒分診路由（Triage Router）**
   - 自動分流「小型任務（Light Mode 3 題快收）」與「大型專案（Full Mode）」。
   - 雙軌支援：**軟體工程軌** vs **商業／設計企劃軌**。
2. **橫向 × 縱向烤問矩陣（發散與抗壓）**
   - **橫向時間線**：過去（歷史先例與墓碑）× 現在（真實約束）× 未來（3 條分叉劇本）。
   - **縱向角色矩陣**：`[筆錄員]` $\rightarrow$ `[迪士尼策略]` $\rightarrow$ `[鋼人論證]` $\rightarrow$ `[紅軍攻擊]`。
   - 即時落盤 `.grill/state.md`，長對話壓縮也不失憶。
3. **五重收斂漏斗＋硬性不變量契約**
   - 奧卡姆剃刀（Kill List）$\rightarrow$ 80/20 槓桿點 $\rightarrow$ 飛輪第一推 $\rightarrow$ 正向成癮迴圈 $\rightarrow$ **專案級硬性不變量（Invariants）** 與模型分級標註（`pro` / `flash` / `flash_lite`）。
4. **無廢話分形總綱＋機讀驗證＋動態影響拓撲圖（`.grill/graph.html`）**
   - 內建零依賴 Python 工具鏈：`scripts/validate_plan.py`（強制檢查 Schema、DAG 無環、不變量與可證偽驗收條件）與 `scripts/render_graph.py`（編譯為互動式拓撲圖，並顯示硬性不變量）。
   - 點選任一大方塊，即時高亮「一發動、萬法牽」的上下游波及範圍（Blast Radius），右側展開超細子類目與驗收標準。
5. **強制人工核准閘門（Hard Proceed Gate）**
   - 產出總綱與拓撲圖後強制暫停，未經人類確認前絕不派總管燒 Token。
6. **分級平行施工＋強制 Tool Trace 機讀守門**
   - 總管依 DAG 拓撲與模型標籤平行派工，所有子 Agent 必須將真實指令與 stdout/exit code 寫入 `.grill/traces/<subtask-id>.log`，並由 `scripts/verify_traces.py` 機讀把關（擋掉口頭宣稱 PASS 的假 Trace）。
7. **強制最終章：獨立高階審驗官（Mandatory Verification Gate）**
   - 由全新乾淨上下文（Fresh Context）的頂級模型檢查模組接縫螺絲，針對每條 `invariants` 執行**屬性測試（Property-Based Testing）或找出最小反例**，並執行全譜系實戰模擬攻擊（資安 / 記憶體 / 併發或極端商業壓力），修過的 Bug 必轉成回歸／屬性測試。

## 目錄結構

```text
tiny-grill/
├── SKILL.md                  # 核心執行協議
├── README.md                 # 專案說明
├── scripts/
│   ├── validate_plan.py      # plan.json 結構、DAG 無環與不變量檢查器
│   ├── verify_traces.py      # Tool Trace 機讀驗證器（支援 --audit）
│   └── render_graph.py       # 零依賴動態影響拓撲圖產生器
├── references/
│   └── templates.md          # state.md / plan.json / trace / 審驗檢查表範本
└── tests/
    └── test_tiny_grill.py    # 自動化測試（含隨機 DAG 屬性測試）
```

## 測試執行

```bash
python3 -m unittest discover -s tests -v
```

## 安裝方式

將本 repo 放到你的 Agent Skills 目錄（例如 `~/.agents/skills/tiny-grill`）：

```bash
git clone https://github.com/RYN6666999/tiny-grill.git ~/.agents/skills/tiny-grill
```
