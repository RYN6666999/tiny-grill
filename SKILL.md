---
name: tiny-grill
description: 超級加強版雙鑽石戰略審問與執行引擎。包含開場分診路由（大小規模＋軟體／商業雙軌）、橫向時間線（過去／現在／未來）× 縱向角色矩陣（筆錄／迪士尼／鋼人／紅軍）、五重收斂漏斗、可視覺化「一發動萬法牽」的分形 To-Do 總綱（.grill/graph.html）、強制人工核准閘門、異質模型分級平行施工（附 Tool Trace），以及不可跳過的獨立高階審驗與實戰模擬攻擊閉環。當使用者要求深度烤問、啟動 war-room、規劃大型專案或商業企劃並一路驗證落地時觸發。
---

# tiny-grill — 戰略烤問、分形總綱與強制審驗引擎

本 Skill 將「高階前導思考」與「低成本平行執行」結合，並以「獨立高階審驗」收尾。**嚴禁跳過人工核准閘門，嚴禁省略最終審驗步驟。**

---

## Step 1：開場 10 秒分診路由（Triage Router）

收到使用者需求後，第一動先做兩軸判定，不廢話直接分流：

1. **規模判定**：
   - **小型任務**（單點修改、影響 `< 3` 個檔案、無跨模組／跨系統依賴）$\rightarrow$ 進入 **Light Mode**：用 `ask_question` 快速問完最多 3 題關鍵確認，直接執行，**不啟動**以下重裝流程。
   - **大型專案／複雜構想**（多模組、高風險、新架構、或使用者明確要求深度推演）$\rightarrow$ 進入 **Full Mode**（執行 Step 2～Step 7）。
2. **軌道判定**：
   - **軟體工程軌（Software Track）**：產出為程式碼、系統架構、API、自動化工具。
   - **商業／設計企劃軌（Strategy Track）**：產出為商業模式、城市／空間專案、產品企劃、營運設計。

---

## Step 2：橫向 × 縱向烤問引擎（發散與抗壓）

進入 Full Mode 後，**每定案一個關鍵節點，必須即時寫入工作目錄下的 `.grill/state.md`**（格式見 [templates.md](references/templates.md)），防止長對話壓縮後失憶。

運用 `ask_question` 一次推進 1～2 個高價值決策（低風險可逆的慣例由 Agent 先行調研並預填，不浪費提問額度）：

### 橫向維度（時間情報軸）
1. **過去（History & Precedents）**：主動派 `research` sub-agent 或查網路，整理同領域歷史先例（誰成功、誰死在哪個結構坑），作為基準線。
2. **現在（Present Reality）**：釐清真實問題本質、不可讓步的底線、與現有資源／技術／法規限制。
3. **未來（Branching Futures）**：推演 3 條分叉未來（樂觀成功線 / 平庸停滯線 / 災難崩盤線），從未來反推現在必須修正的假設。

### 縱向維度（角色透鏡由淺入深，每題標明當前角色）
1. `[筆錄員]`：去蕪存菁，畫出初步設計樹。
2. `[迪士尼策略]`：依序切換 **夢想家**（不設限拉高天花板，套用「妄想目標」如快 100 倍 / 規模 1,000 倍）$\rightarrow$ **實踐家**（最小可行路徑）$\rightarrow$ **批評家**（找最依賴運氣的環節）。
3. `[鋼人論證]`：先幫使用者的方案強化到宇宙最強版本，再指出「連滿分版都過不了的硬傷」。
4. `[紅軍攻擊]`：模擬最強對手、惡意攻擊者或極端環境，執行**妄想拷問包**：
   - **極限減法**：如果強制砍掉一半程式碼／流程步驟而不壞掉，哪一半是冗餘？
   - **隱含不變量**：有哪些從沒寫下來、但一旦打破就會造成災難的系統不變量（Invariants）？

---

## Step 3：五重收斂漏斗（極限壓縮與鎖定不變量）

停止新增想法，強制執行減法並鎖死底線：
1. **奧卡姆剃刀**：砍掉所有「沒它核心價值依然成立」的枝節，寫死 **Kill List（明確不做的清單）**。
2. **80/20 槓桿點**：選出能撬動 80% 結果的 1～2 個關鍵支點。
3. **飛輪第一推**：定義阻力最低、能直接產生慣性並驗證核心假設的第一步。
4. **正向成癮迴圈**：設計「行動 $\rightarrow$ 即時可見微勝利 $\rightarrow$ 觸發下一步」的正回饋機制。
5. **硬性不變量與模型分級**：寫死專案級 **Invariants（絕不退讓的系統底線）**，並為每個原子子任務標註建議模型等級（`pro` / `flash` / `flash_lite`）與可證偽的驗收門檻（`verify`，優先採用屬性測試或可重跑腳本）。

---

## Step 4：產出「無廢話分形總綱」與「動態影響拓撲圖」

1. 產出極簡、不帶散文解釋的分形任務總綱 `.grill/plan.json`（與人類可讀摘要 `.grill/plan.md`），結構見 [templates.md](references/templates.md)：
   - **Project Invariants**：專案級硬性不變量陣列 `invariants`（至少 1 條）。
   - **Macro Nodes（粗框架大方塊）**：專案核心節點、上下游依賴 `deps`、預估影響半徑。
   - **Atomic Subtasks（點開後的超細子類目）**：寫死的輸入/輸出規格 `spec`、客觀驗收標準 `verify`、建議模型等級 `model`。
2. 執行硬性驗證與視覺化腳本（`validate_plan.py` 不過關則禁止進入 Step 5）：
   ```bash
   python3 ~/.agents/skills/tiny-grill/scripts/validate_plan.py .grill/plan.json
   python3 ~/.agents/skills/tiny-grill/scripts/render_graph.py .grill/plan.json .grill/graph.html
   ```
   產出的 `.grill/graph.html` 支援點擊任一節點即高亮顯示**上游依賴**與**下游連鎖波及範圍（一發動、萬法牽）**，並可展開查看超細子類目與系統不變量。

---

## Step 5：強制人工核准閘門（Hard Proceed Gate）

**鐵則：產出 `.grill/plan.md` 與 `.grill/graph.html` 後，必須強制暫停！**
* 向使用者呈現總綱路徑與拓撲圖檔案連結。
* **未獲得使用者明確核准（例如「確認開工」、「Proceed」）前，嚴禁呼叫總管或派發任何執行 Sub-agent。**

---

## Step 6：總管分級平行施工（附強制 Tool Trace 與機讀驗證）

獲得核准後，由總管 Agent 依 `.grill/plan.json` 的依賴拓撲（DAG）分批派發任務：
* **異質模型路由**：使用 `invoke_subagent` 並依節點標籤指定 `Model`（`pro` / `flash` / `flash_lite`），無依賴衝突的節點平行派發。
* **強制 Tool Trace 契約**：每個執行 Sub-agent 的 Prompt 必須明文規定——**結束前必須將實際執行的指令、修改檔案與行號、真實 stdout/stderr 輸出與 Exit Code 寫入 `.grill/traces/<subtask-id>.log`**。
* **機讀守門員**：每批施工完畢，總管必須執行：
  ```bash
  python3 ~/.agents/skills/tiny-grill/scripts/verify_traces.py .grill/plan.json .grill/traces
  ```
  未通過驗證（缺檔、無真實指令輸出、`EXIT_CODE != 0` 或自我檢查未全數 `PASS`）的子任務，一律退回重跑，不採信口頭回報。

---

## Step 7：強制最終章 — 獨立審驗官（Mandatory Verification Gate）

**鐵則：本步驟不可省略、不可外包、不可由同一執行上下文自我檢查。**

所有子任務回報完成並通過 `verify_traces.py` 後，總管必須開啟一個**全新乾淨上下文（Fresh Context）的 `pro` 等級 Sub-agent** 擔任「獨立審驗官」，只准輸入三樣東西：`.grill/plan.json`、實際產出檔案、`.grill/traces/*.log`。

### 雙軌審驗任務
1. **接縫與螺絲檢查（Seam & Contract Audit）**：
   - **軟體軌**：檢查模組間的 API Schema、型別、錯誤碼、非同步時序、生命週期是否對齊（防止「各自看都對、接起來就漏水」）。
   - **企劃軌**：檢查各章節／模組間的假設、預算數字、法規條件、時間線是否互相矛盾。
2. **不變量驗證與屬性測試（Invariants & Property-Based Verification）**：
   - 針對 `.grill/plan.json` 中每一條 `invariants`，要嘛寫出並執行**屬性測試（Property-Based Testing / 隨機或邊界窮舉輸入）**證明其成立，要嘛找出能打穿它的**最小反例（Counterexample）**。
   - **防復發鐵則**：審驗或除錯過程中修過的每一個 Bug，必須補成一條可重跑的回歸測試／屬性測試，不可只修單一特例。
3. **全譜系實戰模擬攻擊（Adversarial Simulation）**：
   - **軟體軌**：擬定並實際執行攻擊腳本／測試，覆蓋：**資安**（越權、注入、外洩）、**記憶體與資源**（洩漏、錯位、邊界溢位）、**併發時序**（Race Condition、死鎖、斷線髒狀態）。
   - **企劃軌**：執行極端情境壓力測試（預算砍半、對手免費抄襲、法規突變、關鍵假設失效 50%）。
4. **Debug 與二次驗收閉環**：
   - 凡被打穿的漏洞或反例，開出修復工單並更新 `.grill/traces/audit-fix-<round>.log`，修完後**必須重跑同一項模擬攻擊／屬性測試**驗證通過，最終產出 `.grill/traces/audit.log`。
   - **熔斷機制**：若同一漏洞連續修復 **3 輪** 仍無法通過審驗，強制停止並將完整 Trace 與卡點報告交由人類介入裁決。
   - 審驗全數通過後，產出精簡結案報告（附 Trace 路徑與 `.grill/graph.html`），正式結案。
