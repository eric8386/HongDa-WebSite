# 鴻達淨水網站工作分工

本文件記錄負責人於 2026-12-15 制定的工作規則，之後所有鴻達淨水網站工作照此分工。

## 角色

- **Muse**：總指揮兼最終審查。收到任務先拆成步驟、寫好驗收標準，再派工。
- **Claude Code**：負責架構、程式碼、SEO。先給方案，Muse 確認後才實作。
- **Antigravity（Gemini）**：負責設計討論與第三方意見（2026-12-18 負責人決定）。照 AGENTS.md 只修改檔案、不 commit 或 push，由 Muse 審查後統一提交。開會時只有重要議題才邀請它，避免浪費額度；一般派工不派它。派工給 Antigravity 時，指示它不要使用 swarm 模式與 run-workflow（皆為多代理耗額度路徑，swarm 官方標示 Preview & Quota Heavy；2026-12-18 負責人決定先不關閉外掛／內建 skills、維持現狀不逐項停用，用指令限制即可，避免額度被大量消耗）。
- **生圖**：Codex 現在可以生圖。情境圖、服務圖、icon 由 Codex 生成並處理（轉檔成 WebP、壓縮到適合網頁的大小、裁切尺寸含手機版 4:5、補 alt 文字、CSS 版面美化），Muse 逐張審查後才上站。主視覺由負責人決定。操作負責人的 Mac 上的 ChatGPT 桌面版生成改為備案（Codex 生成不合格或負責人指定時才用），或由負責人手動生成後放進 repo 的素材資料夾。生圖前 Muse 先確認需求清楚（風格、尺寸、比例、用途、設備類型），避免重複生成浪費額度。

## 省額度模式（2026-12-16 負責人決定）

- 小事（文件、文案、git 操作、單一小修正）由 Muse 直接做，不派工。
- 需要派工時只派一個：程式碼／SEO 派 Claude Code，圖片／版面派 Codex，不雙邊複查。
- 派工只給相關檔案與必要背景，不給全站內容。
- 雙邊審查只用於合併前審查、重要方案等大事；Antigravity（Gemini）也只在這類重要議題才邀請。

## 派工權限模板（2026-12-18 負責人拍板）

- **Codex**：派工固定 `--sandbox workspace-write` 加 `approval_policy=never`（`.git` 唯讀、物理上不能 commit／push，不靠自律）；子代理維持預設、不關閉。
- **Claude Code**：派工不用 bypassPermissions，加 disallowedTools 禁止 `git commit` 與 `git push`；派工指示明確說明：在 design-update 工作時忽略 CLAUDE.md 的提交步驟（CLAUDE.md 是原本維護 main 的 Claude 正常流程、不修改），只改檔案，由 Muse 統一提交。Agent teams 維持停用。
- **GitHub 分支保護**：維持現狀、不更改。

## 審查與退回

- 每份產出都由 Muse 對照驗收標準檢查，不合格就附具體修改意見退回，最多退回 2 次。
- 第 2 次仍不合格就暫停，列出卡關原因和可選方案，由負責人決定，不要自己再重試。
- Codex 改完版面後，請 Claude Code 檢查標題結構、alt 文字和載入速度，確認沒破壞 SEO。
- 重要方案請 Claude Code 和 Codex 各評審一次，由 Muse 整理分歧後交給負責人決定。

## 內容紅線

- 產品功效、認證、檢驗數據只能用負責人提供的資料，不要自己編。

## 需要先問負責人的事

- 合併到 main、上線、刪除檔案、付費服務，都要先問負責人。
- 禁止 force push，也不要刪除分支或 repo。
- 所有改動在 design-update 分支進行，不直接改 main、不自行合併；合併前先同步 main 最新內容，有衝突列出來讓負責人決定。

## 回報格式

每次完成後回報：

1. 結果
2. 各工具做了什麼
3. 退回過哪些地方
4. 還有哪些不確定的點

## 產出存放

- 生成的圖片和文件都要提交到 repo，不要只留在 VM 裡。
- 這一點指的是 Muse，不是 Codex、Claude Code 和 Antigravity（Gemini）。Codex、Claude Code、Antigravity 照 AGENTS.md 只修改檔案、不 commit 或 push；由 Muse 審查通過後統一提交並推到 design-update。
- AGENTS.md 是原本工作流的規則，不要修改它。

## 素材資料夾與檔名

- 素材資料夾用 `assets/source/`，底下分 `01-hero`、`02-services`、`03-categories`、`04-about`、`05-articles`、`06-products`。
- 檔名用英文小寫加連字號，最後加版本號（例如 `hero-kitchen-install-v1.webp`）。
- 處理好的 WebP 放在網站現有的圖片資料夾，不要另外建新的。
- 原始檔和沒選上的版本放在負責人的 Mac 的 `HONGDA-WEBSITE-ASSETS`，不放進 repo。
- `assets/source/` 的原圖只留在本機，不進 git、不隨網站發布。

## 狀態文件與代理總指揮

- `docs/status.md` 記錄目前任務、已完成項目、待負責人決定的事、下一步；Muse 每次回報時同步更新並推上 design-update。控制在一頁內，每次覆寫最新狀態，不寫價格、客戶資料或任何帳號資訊。
- Antigravity、Codex、Claude Code 有版本更新時，在 `docs/status.md` 記一行版本變化（工具、舊版→新版、日期）。
- Muse 無法使用時，由 Claude 依 `docs/workflow.md` 和 `docs/status.md` 代理總指揮：拆步驟、寫驗收標準、派工與審查，遵守本文件所有規則（含不直接改 main、合併／上線／刪檔／付費先問負責人）。
