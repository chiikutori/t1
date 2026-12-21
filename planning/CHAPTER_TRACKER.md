# 章節進度入口

章節狀態的權威來源是每章正式文件的 front matter（例如 status: DRAFT）；章節簡介的權威來源是該章唯一的「章節簡介」區塊。

為避免第二份手動進度表，本文件不再複製章節清單。所有章節、簡介、狀態和正文入口，請直接查看 [專案首頁 README](../README.md)。

AI 修改任何章節檔案或狀態快照後，必須執行：
1. python scripts/generate_readme.py
2. python scripts/generate_readme.py --check

GitHub Actions 會在 PR 中檢查 README 是否與原始文件同步；不同步的 PR 不應通過驗證。
