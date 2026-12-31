# 多小說工作區｜建立、切換、查詢與隔離

本系統採用 **一部小說＝一個獨立 GitHub repository**。模板倉庫 chiikutori/xiaoshuo1 保存通用空白骨架；chiikutori/t1 已由使用者指定轉為第一部正式小說工作區。

## 1. 倉庫分工

- **模板倉庫：chiikutori/xiaoshuo1**。只保存空白系統骨架、AI 規則、驗證器、README 生成器和操作文件；不寫故事、不列入小說列表。
- **第一部小說：chiikutori/t1**。角色為 NOVEL；書名、題材與故事核心尚未決定，日常創作只在此倉庫進行。
- **後續小說倉庫**：每部作品從模板建立獨立 repository，分別保存自己的 Canon、人物、章節、進度、分支、PR 和 CI。

每部小說的故事資料和工作狀態彼此獨立；不同倉庫可以各自使用 CHAR-001、CH-001 等 ID，不會互相衝突。

## 2. 建立後續小說

1. 打開模板 https://github.com/chiikutori/xiaoshuo1。
2. 點擊 **Use this template → Create a new repository**。
3. 為新小說取一個獨立 repository 名稱；建議選擇 **Private**。
4. 建立時只複製預設分支，不勾選 **Include all branches**，避免帶入模板倉庫的歷史工作分支。
5. 確認 ChatGPT 所連接的 GitHub App／帳戶有權限存取新倉庫。
6. 告訴 AI 新倉庫完整名稱和書名；書名未決定可省略。

AI 首次接手新倉庫時，必須將 profile 設為 NOVEL、更新倉庫欄位，重置該副本自己的工作狀態，確認 Canon 空白後再開始創作。日常創作不得寫回模板。

## 3. 隨時調出狀態與引導

| 指令 | 功能 |
|---|---|
| 小說列表 | 列出可存取且 profile 角色為 NOVEL 的小說倉庫，排除模板。 |
| 切換小說：owner/repo | 將目前對話的工作目標切換至指定小說。 |
| 小說狀態 | 即時讀取目前小說的最新狀態、章節／Canon 數量、任務、PR 和 CI。 |
| 小說狀態：owner/repo | 直接查詢指定小說。 |
| 開啟創作引導／調出小說引導 | 根據該小說最新資料重新判斷創作階段，提供一個建議下一步和最多兩個替代方向。 |
| 開啟創作引導：owner/repo | 對指定小說調出引導。 |
| 在小說：owner/repo，幫我續寫第三章 | 指定小說並執行創作任務。 |

## 4. 如何確保不同小說不串線

- 每次讀寫前確認完整的 owner/repo；該次所有分支、檔案、PR、CI 和快照操作都必須使用同一倉庫。
- 使用者明確指定倉庫時以指定值為準；新對話不假設上次使用哪一部小說。
- 若有多部小說且使用者沒有指定，先問這次要操作哪一部，再進行任何寫入。
- 只列出 ops/NOVEL_PROFILE.md 標記為 AI_NOVEL_WORKSPACE 且角色為 NOVEL 的倉庫。角色為 TEMPLATE 的倉庫永遠不列為小說。
- 不跨倉庫複製故事設定、人物、章節、ID 引用、任務或 PR。
- 小說內容 PR 仍需使用者審閱；純系統 PR 按各倉庫規則處理。

## 5. 模板出問題時，應該改哪裡？

### 模板本身的通用問題
先修正模板倉庫 chiikutori/xiaoshuo1，測試通過後合併。已建立的小說倉庫不會自動同步；需要回補時，在各小說倉庫另外建立獨立系統 PR。

### 單一小說自己的問題
人物設定、章節內容、時間線或伏筆只修改該部小說的 repository，不回寫模板。

## 6. 版本與平台限制

GitHub Template repository 建立的是當時版本的副本，不是即時同步關係。模板後續更新不會自動推送到已建立的小說倉庫。

目前 GitHub 連接器可以在已授權的 repository 內讀寫檔案、建立分支和 PR，但不能代替使用者建立 repository 或切換 GitHub App 的 repository access。必要的授權需在 GitHub 網站完成。

**目前工作目標：chiikutori/t1（NOVEL）。模板來源：chiikutori/xiaoshuo1（TEMPLATE）。**
