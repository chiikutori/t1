## 任務分類
- 任務 ID：
- 類型：內容／系統／混合
- 相關 CH／實體 ID：

## 變更摘要
-

## 分類
- [ ] 純系統：不改正文、Canon 或故事語義
- [ ] 內容：改動正文、劇情、人物、地點／場景、關係、事件、伏筆或敘事風格
- [ ] 混合：按內容類處理

## SSOT 與檢查
- [ ] 事實只寫在權威檔
- [ ] 其他文件以 ID／連結引用
- [ ] 未確認內容標 PROPOSED／OPEN
- [ ] 已更新受影響索引／時間線／進度
- [ ] 執行 python scripts/validate_novel.py
- [ ] 已檢查完整 diff
- [ ] CI 通過（系統類自主合併前必須通過）

## 審閱／合併
- 內容或混合類：展示 PR 編號、HEAD SHA、base SHA；使用者明確批准指定版本後，合併前重新核對兩個 SHA 和 CI。批准紀錄在合併後透過另一個系統 PR 建立，不得回寫本 PR 分支。
- 純系統類：AI 自查、測試通過且無高風險變更後可自主合併。

## README 儀表板同步
- [ ] 已執行 python scripts/generate_readme.py
- [ ] python scripts/generate_readme.py --check 通過
- [ ] README 為原始資料的自動衍生視圖，沒有手工維護第二份內容
