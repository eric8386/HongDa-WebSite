# 鴻達淨水網站改版狀態

更新：2026-12-16

## 目前任務
視覺改版階段 4（情境圖與真實施工照）收尾，在 design-update 分支進行，預覽 https://design-update.hongda-website.pages.dev

## 已完成
- 盤點、視覺改版方案；階段 1、2、3、5、6 完成並上預覽站
- H-01 Hero 廚房情境圖上首頁（手機寬度目視通過，桌機寬版待確認）
- 六服務卡片／主圖齊全（4:3 全幅、無模糊填邊）：S-01 水塔 GPT 情境圖＋真實清洗前後照（日期已消除）；S-02 水管 GPT 編輯情境圖＋實際施工照片四張；S-03 太陽能 GPT 情境圖＋真實清洗前後照；S-04 無桶直輸 RO 安裝、S-05 全戶淨水／軟水、S-06 更換濾心 GPT 情境圖
- 六服務頁各加三段服務介紹（水管含雅銳 TRIC 工法；RO／全戶／保養 2026-12-16 補上，Codex 審查文案措辭後微調）
- 手機版服務卡片圖片改 4:3 比例不裁切；首頁 hero 主圖補 width/height（桌機 1280×800、手機 800×1000），文章封面尺寸一併補上
- 文章封面：14 篇各一張對應標題的 GPT 情境圖（不重複），Codex 後製 1200×675 WebP、Claude 接線 data/articles.json cover 欄位；第 1 篇（選購指南）已重做 v2：用網站實際商品圖（BRITA GR600、愛科 EP-168 PLUS、愛科 FH-301）由 GPT 合成廚房情境背景
- 名片藍色水滴 H logo 提取換上 header／footer；favicon 換新（favicon-32.png＋apple-touch-icon）
- 無品牌標語橫幅四張上站（首頁常見困擾、全戶淨水服務頁、軟水分類頁、水質知識頁）
- 首頁精緻度提升：產品分類區淡藍水波紋理底、互動選購漸層底、全站卡片柔和陰影與圖示磚漸層、各區塊英文小眉標＋細線、品牌膠囊淡底陰影、為什麼選擇區補全戶淨水橫幅（Claude 實作、Codex 審查修正橫幅裁切、Claude SEO 檢查通過）
- .codex-attachments 已檢查無敏感資料，維持歷史
- 移除 footer 小 QR 只留 CTA 大 QR；首頁快速入口六卡統一三列、說明完整顯示不截斷、標題與連結基線對齊（≤360px 單欄）
- OG 分享圖 og-image-v1.jpg（1200×630，logo 實圖＋hero 情境合成，Codex 製作）換上全站預設 og:image（商品頁保留商品圖），補 og:image 寬高/alt，文章 JSON-LD image 加封面；六服務頁主圖加 fetchpriority=high
- 商品詳情主圖（78 頁）與分類代表圖（6 頁）加 fetchpriority=high；finder／404 頁補深藍 CTA 區（大 QR，手機隱藏 QR；finder 不連回自己）；測驗結果標題 h3→h2
- 上線前全站檢查 tools/check_site.py（唯讀）：126 頁 11 PASS／1 WARN／0 FAIL（H1 唯一、標題不跳級、alt/寬高、內部連結、no-cache、noindex、canonical、sitemap 125 筆與 main 一致、JSON-LD 248 段）；WARN 為 123 張 lazy 商品介紹長圖 >200KB（8 張 >1MiB，Codex 評估強制壓縮傷文字清晰度，列已知問題，後續優先處理最大 8 張）

## 待決定／待提供
- 已完成合併前審查，等待決定（2026-12-16 第一場審查會議，紀錄在 .ai-forum/2026-12-16-review/，不進 git；確認前不修改程式碼、不刪除檔案）
- 信任區／關於頁真實照片（等朱世文提供）
- 階段 7 合併 main 上線（須朱世文同意，合併前同步 main、衝突列出）

## 約束
只改 design-update、不自行合併；產出連同 HTML 提交並實際打開預覽目視檢查；AI 圖僅示意、產品用官方照、有品牌圖不用；情境圖／服務圖／icon 由 Codex 生成並處理、Muse 逐張審查，主視覺由朱世文決定，Mac ChatGPT 為備案，生圖前確認需求清楚避免重複生成；網站走清新淺色路線；不主動查 GPT 額度。
