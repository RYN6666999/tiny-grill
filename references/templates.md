# tiny-grill 結構化範本與硬性契約

## 1. `.grill/state.md`（防失憶外部狀態檔）

在 Step 2 烤問期間，每定案一個關鍵節點就即時更新此檔：

```markdown
# Grill Session State
- **Track**: Software / Strategy
- **Core Goal**: <一句話核心目標>

## 橫向情報摘要
- **過去（歷史先例與墓碑）**: ...
- **現在（真實約束與籌碼）**: ...
- **未來（選定的目標劇本與預警指標）**: ...

## 縱向攻防定案紀錄
- [筆錄員] ...
- [迪士尼-夢想/實踐/批評] ...
- [鋼人強化版] ...
- [紅軍致命傷與護城河] ...

## 五重收斂結論
- **Kill List（明確不做）**: ...
- **80/20 關鍵槓桿點**: ...
- **飛輪第一推**: ...
- **正向成癮迴圈**: ...
- **專案級硬性不變量（Invariants）**:
  - INV-1: ...
```

---

## 2. `.grill/plan.json`（分形總綱結構規範）

供 `scripts/validate_plan.py`、`scripts/render_graph.py` 與總管 Agent 共用，禁止冗長散文：

```json
{
  "title": "專案名稱",
  "track": "Software",
  "first_push": "1.1 建立核心資料契約",
  "invariants": [
    "任何失敗重試都不得產生重複扣款或髒狀態",
    "所有外部輸入必須在邊界層完成驗證與型別收斂"
  ],
  "nodes": [
    {
      "id": "Node-1",
      "title": "核心資料契約與認證層",
      "deps": [],
      "subtasks": [
        {
          "id": "1.1",
          "title": "定義 Schema 與錯誤碼",
          "model": "pro",
          "spec": "輸入/輸出欄位鎖死為...",
          "verify": "單元測試覆蓋所有邊界輸入且 exit code = 0"
        },
        {
          "id": "1.2",
          "title": "實作基礎 CRUD 路由",
          "model": "flash",
          "spec": "依 1.1 Schema 實作...",
          "verify": "curl 與整合測試回傳 200/401"
        }
      ]
    },
    {
      "id": "Node-2",
      "title": "前端儀表板模組",
      "deps": ["Node-1"],
      "subtasks": [
        {
          "id": "2.1",
          "title": "串接認證與狀態管理",
          "model": "flash",
          "spec": "呼叫 Node-1 API...",
          "verify": "無 console error，狀態同步正確"
        }
      ]
    }
  ]
}
```

---

## 3. `.grill/traces/<subtask-id>.log`（強制 Tool Trace 契約）

每個執行 Sub-agent 結束前必須寫入此日誌，缺一項即由 `scripts/verify_traces.py` 退回重跑：

```text
=== NODE: <subtask-id> | MODEL: <pro|flash|flash_lite> | TIMESTAMP: <ISO8601> ===
[MODIFIED FILES]
- path/to/file.ts (L12-L48)

[EXECUTED COMMANDS & RAW OUTPUT]
$ <exact command>
<raw stdout / stderr>
EXIT_CODE: 0

[SELF-CHECK AGAINST ACCEPTANCE]
- <verify item 1>: PASS
```

---

## 4. Step 7 獨立審驗官檢查表（雙軌）

### A. 軟體工程軌（Software Track）
- **接縫螺絲**：模組 A 輸出與模組 B 輸入的型別、欄位、空值處理、時區、錯誤碼是否 100% 對齊？
- **不變量與屬性測試**：針對 `.grill/plan.json` 每一條 `invariants`，是否已執行屬性測試（隨機／邊界窮舉輸入）證明成立，或產出最小反例並完成修復？所有修過的 Bug 是否皆已轉成回歸／屬性測試？
- **資安模擬攻擊**：未授權存取（IDOR）、注入攻擊（SQLi/XSS/Command）、硬編碼金鑰、越權呼叫。
- **記憶體與併發攻擊**：Race Condition、重複請求幂等性（Idempotency）、資源未釋放／記憶體洩漏、邊界溢位。

### B. 商業／設計企劃軌（Strategy Track）
- **邏輯接縫**：各章節的市場規模、定價、人力預算、法規前提、時程是否前後自洽？
- **不變量與反例檢驗**：核心商業假設與護城河在「最壞反例」下是否依然成立？
- **極端情境模擬攻擊**：核心假設失效 50%、預算腰斬、強敵免費降維打擊、關鍵法規或供應鏈突變。
