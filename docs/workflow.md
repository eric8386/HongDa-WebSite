# 鴻達淨水網站工作分工

本文件記錄朱世文於 2026-12-15 制定的工作規則，之後所有鴻達淨水網站工作照此分工。

## 角色

- **Muse**：總指揮兼最終審查。收到任務先拆成步驟、寫好驗收標準，再派工。
- **Claude Code**：負責架構、程式碼、SEO。先給方案，Muse 確認後才實作。
- **生圖**：Codex 在 CLI 模式不能生圖。圖片由 Muse 操作朱世文 Mac 上的 ChatGPT 桌面版生成，或由朱世文手動生成後放進 repo 的素材資料夾。Muse 負責寫清楚圖片需求：風格、尺寸、比例、用途。生成的圖由 Muse 逐張審查後才交給 Codex 處理。
- **Codex**：負責圖片後製和美編：轉檔成 WebP、壓縮到適合網頁的大小、裁切尺寸（含手機版 4:5）、補 alt 文字、CSS 版面美化。

## 審查與退回

- 每份產出都由 Muse 對照驗收標準檢查，不合格就附具體修改意見退回，最多退回 2 次。
- 第 2 次仍不合格就暫停，列出卡關原因和可選方案，由朱世文決定，不要自己再重試。
- Codex 改完版面後，請 Claude Code 檢查標題結構、alt 文字和載入速度，確認沒破壞 SEO。
- 重要方案請 Claude Code 和 Codex 各評審一次，由 Muse 整理分歧後交給朱世文決定。

## 內容紅線

- 產品功效、認證、檢驗數據只能用朱世文提供的資料，不要自己編。

## 需要先問朱世文的事

- 合併到 main、上線、刪除檔案、付費服務，都要先問朱世文。
- 禁止 force push，也不要刪除分支或 repo。
- 所有改動在 design-update 分支進行，不直接改 main、不自行合併；合併前先同步 main 最新內容，有衝突列出來讓朱世文決定。

## 回報格式

每次完成後回報：

1. 結果
2. 各工具做了什麼
3. 退回過哪些地方
4. 還有哪些不確定的點

## 產出存放

- 生成的圖片和文件都要提交到 repo，不要只留在 VM 裡。
- 這一點指的是 Muse，不是 Codex 和 Claude Code。Codex 和 Claude Code 照 AGENTS.md 只修改檔案、不 commit 或 push；由 Muse 審查通過後統一提交並推到 design-update。
- AGENTS.md 是原本工作流的規則，不要修改它。

## 素材資料夾與檔名

- 素材資料夾用 `assets/source/`，底下分 `01-hero`、`02-services`、`03-categories`、`04-about`、`05-articles`、`06-products`。
- 檔名用英文小寫加連字號，最後加版本號（例如 `hero-kitchen-install-v1.webp`）。
- 處理好的 WebP 放在網站現有的圖片資料夾，不要另外建新的。
- 原始檔和沒選上的版本放在朱世文 Mac 的 `HONGDA-WEBSITE-ASSETS`，不放進 repo。

## 狀態文件與代理總指揮

- `docs/status.md` 記錄目前任務、已完成項目、待 Eric 決定的事、下一步；Muse 每次回報時同步更新並推上 design-update。控制在一頁內，每次覆寫最新狀態，不寫價格、客戶資料或任何帳號資訊。
- Muse 無法使用時，由 Claude 依 `docs/workflow.md` 和 `docs/status.md` 代理總指揮：拆步驟、寫驗收標準、派工與審查，遵守本文件所有規則（含不直接改 main、合併／上線／刪檔／付費先問 Eric）。
