# README 專案首頁與同步機制

README 是小說專案的主要入口，展示專案狀態、活躍任務、故事資料數量、已收錄章節簡介／狀態／正文連結及常用入口。

## 唯一原始來源
| 顯示內容 | 原始資料 |
|---|---|
| 章節 ID／標題／狀態 | 各章 Markdown 的 front matter |
| 章節簡介 | 各章唯一的「章節簡介」區塊 |
| 正文 | 各章唯一的「正文」區塊 |
| 當前任務 | ops/ACTIVE_WORK.md |
| 專案狀態 | ops/PROJECT_STATUS.md |
| 人物／地點／事件等統計 | 各類 Canon 資料夾中的權威檔案（含巢狀檔案） |
| 研究來源統計 | research/sources 中 SRC-### 權威檔案 |
| 故事資料索引 | 人物、地點、關係、組織、事件、故事弧、伏筆、研究來源的 front matter ID／name 或 title／status／來源檔連結 |
| 章節進度分布 | 各章 front matter 的 status 欄位 |

## 同步方式
scripts/generate_readme.py 以遞迴方式讀取權威資料夾（與驗證器一致），並重寫 README 中 NOVEL_DASHBOARD:START/END 之間的區塊。首頁另以可展開區塊列出各類 Canon／研究資料的 ID、名稱、狀態和權威檔連結，並顯示章節狀態分布；這些內容只從原始 front matter／章節正文區塊讀取。不要手工修改該區塊。
- 寫入更新：python scripts/generate_readme.py
- 僅檢查：python scripts/generate_readme.py --check
- GitHub Actions 在每個 PR 和 main push 時執行 check，防止 README 過期。
- AI 將生成後的 README 與原始章節／狀態文件放在同一 PR；合併後首頁同步更新。

## GitHub Markdown 的技術邊界
GitHub README 不能原生把另一個 Markdown 檔案的任意段落即時嵌入並動態顯示。因此採用自動生成的衍生視圖：原始簡介和狀態只維護一次，README 的表格由程式從原始文件重新生成，不能手工維護第二份。原始文件變動後，CI 會檢查是否已同步；不同步就不應合併。


## 可選創作引導
README 的「創作引導（可跳過）」由 scripts/generate_readme.py 根據 ACTIVE_WORK、故事核心是否已有有效概念，以及故事弧／人物／章節等權威資料數量產生。這只是狀態提示，不會建立任務或改動 Canon。完整流程見 docs/workflows/creative-development-guide.md。
