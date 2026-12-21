# 資訊模型與單一來源準則

| 類型 | 權威位置 | ID |
|---|---|---|
| 人物 | story/characters | CHAR |
| 穩定地點 | story/locations | LOC |
| 重要事件 | story/events | EVT |
| 組織 | story/organizations | ORG |
| 關係 | story/relationships | REL |
| 故事弧 | story/arcs | ARC |
| 伏筆／線索 | story/threads | THR |
| 章節 | story/chapters | CH |
| 外部研究來源 | research/sources | SRC |

每個實體一個穩定 ID 和一份權威檔；ID 永不重用。驗證器同時登記 story 與 research/sources 中的穩定 ID，並檢查 story/、research/、planning/ 全部 Markdown（含索引）中的跨檔 ID 引用；docs/templates 的範例不納入實際引用檢查。人物基本資料只在 CHAR，關係動態只在 REL，固定地點只在 LOC，重要事件只在 EVT，伏筆狀態只在 THR，正式章節正文只在 CH。其他檔案只引用 ID／連結，不複製細節。

## 場景資料
- 固定且有重複意義的地點放 LOC。
- 單章場景順序、出場者、目標、衝突、節點、情緒變化和正文都保存在該章節唯一檔案，引用 LOC／CHAR／EVT／THR ID。
- 跨章重要場景結果另建 EVT；不為普通一次性描寫或小道具過度拆檔。

## AI 自動維護
AI 從對話、正文與回饋抽取人物、地點、場景、關係、事件、時間線、伏筆、組織、規則和研究需求；先查重，沿用或新增 ID，自動建檔和更新索引。使用者不需手動填模板。

## 確定程度
使用者明示／確認或已接受正文確立＝CONFIRMED；AI 補充但未被接受＝PROPOSED／DRAFT；未知＝OPEN；被推翻＝SUPERSEDED 並保留歷史。角色主觀認知與客觀 Canon 分開記錄。
