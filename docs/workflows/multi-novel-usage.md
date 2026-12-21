# 多小說工作區｜建立、切換、查詢與隔離

本系統採用 **一部小說＝一個獨立 GitHub repository**。你已將 `chiikutori/xiaoshuo1` 設定為 GitHub Template repository，因此它就是專用空白模板，不需要再建立第二個模板倉庫。

## 1. 倉庫分工

- **模板倉庫：`chiikutori/xiaoshuo1`**。只保存空白系統骨架、AI 規則、驗證器、README 生成器和操作文件；不寫故事、不列入小說列表。
- **小說倉庫：每次從模板建立的新 repository**。AI 日常只在這些 NOVEL 倉庫內進行創作、管理狀態、章節、人物、引導、分支、PR 和 CI。

每部小說的故事資料和工作狀態彼此獨立；不同倉庫可以各自使用 CHAR-001、CH-001 等 ID，不會互相衝突。

## 2. 建立第一部／下一部小說

1. 打開模板 [chiikutori/xiaoshuo1](https://github.com/chiikutori/xiaoshuo1)。
2. 點擊 **Use this template → Create a new repository**。
3. 為新小說取一個獨立 repository 名稱，例如 `novel-moonlit-station`；建議選擇 **Private**。
4. 建立時只複製預設分支，不勾選 `Include all branches`，避免帶入模板倉庫的歷史工作分支。
5. 確認 ChatGPT 所連接的 GitHub App／帳戶有權限存取新倉庫。如果 AI 看不到新倉庫，先在 GitHub App 的 repository access 設定中授權它。
6. 在 ChatGPT 告訴 AI：`新增小說：chiikutori/novel-moonlit-station；書名：月台上的晚風`。書名未決定可省略。

**日常創作時，AI 應該連接／操作新建的小說倉庫，而不是模板倉庫。** 如果同一個 ChatGPT GitHub 連接已經能存取新倉庫，不必重新連接整個 GitHub 帳戶；只要明確告訴 AI 新的 `owner/repo`。若連接器只授權了特定 repository，則需在 GitHub App 設定中新增該倉庫的存取權。

AI 首次接手新倉庫時，必須：
- 將 `ops/NOVEL_PROFILE.md` 的角色設為 `NOVEL`，倉庫欄位更新為新倉庫的完整 `owner/repo`，書名依使用者提供內容設定。
- 重設這個副本自己的 `ACTIVE_WORK.md`、`PROJECT_STATUS.md` 和 `SESSION_LOG.md`，不可把模板來源的維護紀錄當成小說待續任務。
- 確認故事 Canon、人物、章節皆為空白，再產生 README、執行驗證並完成初始化。
- 從此只在新小說倉庫內處理這部作品。不得把故事資料寫回模板。

## 3. 隨時調出狀態與引導

在任何對話階段都可以說：

| 指令 | 功能 |
|---|---|
| `小說列表` | 列出可存取且 profile 角色為 `NOVEL` 的小說倉庫，排除模板。 |
| `切換小說：owner/repo` | 將目前對話的工作目標切換至指定小說。 |
| `小說狀態` | 即時讀取目前小說的最新狀態、章節／Canon 數量、任務、PR 和 CI。 |
| `小說狀態：owner/repo` | 直接查詢指定小說。 |
| `開啟創作引導`／`調出小說引導` | 根據該小說最新資料重新判斷創作階段，提供一個建議下一步和最多兩個替代方向。 |
| `開啟創作引導：owner/repo` | 對指定小說調出引導。 |
| `在小說：owner/repo，幫我續寫第三章` | 指定小說並執行創作任務。 |

狀態與引導都會重新讀取目標倉庫的 main、ACTIVE_WORK、Canon、章節、開放 PR 和 CI，不只重複 README 的舊摘要。

## 4. 如何確保不同小說不串線

- 每次讀寫前確認完整的 `owner/repo`；該次所有分支、檔案、PR、CI 和快照操作都必須使用同一倉庫。
- 使用者明確指定倉庫時以指定值為準；新對話不假設上次使用哪一部小說。
- 若有多部小說且使用者沒有指定，先問這次要操作哪一部，再進行任何寫入。
- 只列出 `ops/NOVEL_PROFILE.md` 標記為 `AI_NOVEL_WORKSPACE` 且角色為 `NOVEL` 的倉庫。角色為 `TEMPLATE` 的倉庫永遠不列為小說。
- 不跨倉庫複製故事設定、人物、章節、ID 引用、任務或 PR。只有使用者明確要求跨作品參照時，才可在討論層面比較；不可自動合併 Canon。
- 小說內容 PR 仍需使用者審閱；純系統 PR 按各倉庫規則處理。

## 5. 模板出問題時，應該改哪裡？

### 模板本身的通用問題
例如空白章節結構有錯、README 生成器 bug、驗證器漏檢、AI 協作規則不清楚：
1. 先修正模板倉庫 `chiikutori/xiaoshuo1`，測試通過後合併。
2. **已經建立的小說倉庫不會因模板更新而自動改變。** 如果某部小說也需要這項修正，AI 必須在那部小說倉庫另外建立系統 PR，通過檢查後更新。
3. 以後新建的小說才會自動取得更新後的模板版本。

### 單一小說自己的問題
例如人物設定錯誤、章節內容錯誤、該作品的時間線或伏筆需要修正：只修改該部小說的 repository，不回寫模板。

### 需要兩邊一起修正的問題
如果某項通用系統 bug 已存在於多部小說，先修模板作為標準版本，再逐一把修正回補到受影響的小說倉庫。每個倉庫獨立測試、獨立 PR；絕不把 A 小說的 Canon 帶到 B 小說。

## 6. 版本與平台限制

GitHub Template repository 建立的是當時版本的副本，不是即時同步關係。模板後續更新不會自動推送到已建立的小說倉庫；要回補時由 AI 在各小說倉庫分別開系統 PR。

目前 GitHub 連接器可以在已授權的 repository 內讀寫檔案、建立分支和 PR，但不能代替使用者建立 repository 或修改 GitHub App 的 repository access。建立新小說倉庫和必要的授權需在 GitHub 網站完成。

**重要：`chiikutori/xiaoshuo1` 現在是 TEMPLATE，不是 NOVEL。** 不要在此倉庫寫小說；請從它建立新 repository，再讓 AI 在新倉庫開始工作。
