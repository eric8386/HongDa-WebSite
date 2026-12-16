# 鴻達淨水網站改版狀態

更新：2026-12-16

## 目前任務
視覺改版階段 4（情境圖與真實施工照）收尾，design-update 分支，預覽 https://design-update.hongda-website.pages.dev

## 已完成
- 盤點與改版方案；階段 1、2、3、5、6 完成並上預覽站
- 情境圖：首頁 Hero、六服務卡片／主圖（含真實施工前後照）、六服務頁介紹文案
- 14 篇文章封面（各一張、不重複）；logo、favicon 換新；無品牌標語橫幅四張
- 首頁精緻度提升；footer 只留 CTA 大 QR；OG 分享圖換上全站
- 主圖 fetchpriority=high；finder／404 補 CTA 區
- tools/check_site.py：0 FAIL、1 WARN（大型商品介紹長圖，列已知問題）
- 合併前審查修正完成：發布檔案核對一致、.gitignore 排除 assets/source；文案與測驗流程修正；LINE 以加好友為主；台南文章 H1 例外寫入 CLAUDE.md
- 美編精進 9 項完成（情境示意角標、服務總覽 H1、LINE 按鈕對比、手機選單/安全區/320px、電話圖示、篩選數量同步、服務/文章專屬分享圖、description 專屬化、文章卡 h3 與濾心單位）
- 商品介紹圖更正：DCS-180R、EVA-180R 的 03 圖換正確 180R 矮桶圖（官方主圖合成、標示 74 cm），DCS-370R1 的 03 圖補正型號標示（桌面+手機版）
- SEO/架構整理完成：footer 聯絡頁入口、sitemap 文章 lastmod（其他頁省略）、build 失敗保護與空區塊不輸出、結構化資料（無價商品不輸出 offers、有價補 availability/ListPrice、LocalBusiness 首頁+聯絡頁共用地址拆欄 areaServed 臺南市）、CLAUDE.md 文件同步；GSC/商家 repo 查不到驗證證據，上線後確認提交 sitemap
- 商品介紹圖更正：DCS-180R、EVA-180R 的 03 圖換正確 180R 矮桶圖（官方主圖合成、標示 74 cm），DCS-370R1 的 03 圖補正型號標示（桌面+手機版）
- 安裝與定期保養頁新增濾心更換實拍 4 張（日期浮水印去除、直式 3:4 與橫式 4:3 分組排列、濾心主體完整）

## 待決定／待提供
- assets/source 原圖已移出 git、不隨網站發布，本機保留；git 歷史仍有舊版
- 內部文件已去姓名化；移私有 repo 待合併後搬（待負責人建立並給權限）
- 法規宣稱可疑處：合併後處理
- 信任區／關於頁真實照片：待負責人提供
- 階段 7 合併 main 上線：須負責人同意（先同步 main、列出衝突）

## 約束
只改 design-update、不自行合併；連同 HTML 提交並實際預覽目視檢查；AI 圖僅示意、產品用官方照；情境圖由 Codex 生成、逐張審查，主視覺由負責人決定；清新淺色路線；不主動查 GPT 額度；省額度模式：小事 Muse 直接做、只派一個，雙邊審查只用於大事。
