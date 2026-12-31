# 專案狀態

- **專案**：第一部小說工作區（尚未命名；每個 GitHub repository 只保存一部小說）
- **狀態**：正式小說工作區已初始化；尚未設定題材、故事核心或正文。
- **使用者分工**：只專注創作方向、內容與內容 PR 審閱。
- **AI 分工**：自動維護人物／場景／事件／關係／時間線／伏筆／研究、索引、進度，以及一般 GitHub 操作和系統 PR。
- **創作模式**：支援由大到小、邊寫邊決定，可混合。
- **題材／語言／風格**：尚未設定，不可自行假定。
- **PR 規則**：內容類需使用者審閱；純系統類由 AI 自檢和 CI 通過後自主合併。
- **自動續接**：新工作階段自動核對 main、分支、PR、CI、ACTIVE_WORK，恢復未完成任務。
- **初始化 PR #1**：已合併。
- **README 儀表板 PR #3**：已合併；首頁顯示章節目錄與狀態摘要。
- **系統健檢 PR #4**：已合併（merge commit 822b2c08c690c9a8e4b34808266a7300b2bb625a）；PR CI run #9、合併後 main push run #10 均成功。
- **README 全資料索引／跨文件驗證 PR #5**：已合併（merge commit 0094cd2457b77ef4fe5b08b17f22b69ab8629441）；PR CI run #12、合併後 main push run #13 均成功。
- **可選創作引導 PR #7**：已合併（merge commit abee6209b7895b6a44411a7419fa1de331d7f216）；PR CI run #18、合併後 main push run #19 均成功。
- **技術限制**：目前 GitHub 連線無法完成 branch protection／ruleset 設定，伺服器端保護仍未驗證；內容 PR 審核目前依賴 AI 工作規則與使用者明確批准，不可宣稱 GitHub 已強制執行。
- **main 狀態核對**：每個工作階段以 GitHub 即時 `main` HEAD 為準，不以此文件中的固定 SHA 作為事實來源。
- **多小說隔離**：一部小說一個獨立 repository；目前工作區識別見 ops/NOVEL_PROFILE.md。
- **隨時查詢**：使用者可隨時要求「小說狀態」或「開啟創作引導」，不必等新對話啟動。

- **隨時狀態／引導與多小說隔離 PR #9**：已合併（merge commit 1c409a23a0cf691b1e54f53d988d6f204348bdc3）；PR CI run #23 與合併後 main push run #24 均成功。
- **多小說方案**：一部小說一個獨立 repository；以 ops/NOVEL_PROFILE.md 的 NOVEL／TEMPLATE 標記識別。小說狀態、Canon、章節、引導、分支、PR 和 CI 都只在各自倉庫內。
- **模板倉庫**：chiikutori/xiaoshuo1（使用者已在 GitHub 設定為 Template repository）。未來新小說直接從此倉庫建立；不需要再建立第二個模板倉庫。

- **工作區角色**：NOVEL；書名、題材、語言與風格尚未設定，不得自行假定。
- **GitHub 倉庫**：chiikutori/t1
- **模板來源**：chiikutori/xiaoshuo1
- **初始化紀錄**：2027-01-01 使用者明確要求將 t1 轉為正式 NOVEL 工作區；未新增任何故事內容。
