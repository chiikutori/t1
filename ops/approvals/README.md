# PR 合併批准紀錄

內容類／混合 PR 必須取得使用者對特定版本的明確批准。批准前，AI 向使用者展示 PR 編號、目前 HEAD SHA、base SHA、變更摘要及重要 Canon 差異。

## 合併前核對
1. 使用者明確批准指定 PR 的 HEAD SHA；批准時記錄當時 base SHA。
2. 合併前重新讀取 PR，確認 PR 仍開啟、head SHA 與 base SHA 均未改變。
3. 確認 CI 通過且沒有未處理的重大審閱意見。
4. 使用 expected_head_sha 合併；若任一核對不一致，停止並重新提交審閱。
5. 不把批准紀錄加到原 PR 分支，因為新增檔案會改變已批准的 HEAD。

## 合併後審計
每個已批准並合併的內容 PR 各建立一份 `PR-NNN.md`，在獨立的純系統 PR 中合併。紀錄：
- PR 編號與 URL
- 使用者批准的 HEAD SHA
- 當時 base SHA
- 使用者批准原文與日期（Asia/Tokyo）
- 最終 merge commit SHA
- 合併前最後核對結果

批准只適用於記錄的 PR／版本；任何故事內容、HEAD 或 base 變更都使原批准失效。單純「好」「繼續」「不錯」不是批准。此紀錄是審計證據，不會取代 GitHub 伺服器端 branch protection／required reviews；目前連線若不能設定保護規則，必須如實標示該限制。
