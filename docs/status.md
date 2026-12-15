# 專案狀態（status）

更新：2026-12-15。分支 `design-update`，預覽 https://design-update.hongda-website.pages.dev
規則見 `docs/workflow.md`，方案見 `docs/visual-redesign-spec.md`，盤點見 `docs/inventory.md`。
本檔每次回報時覆寫最新狀態，控制在一頁內；不寫價格、客戶資料或帳號資訊。

## 目前任務

視覺改版。階段 1、2、3、5、6 已完成，等待階段 4 情境圖（H-01 已上預覽；S-01 已生成存檔、S-02 已生成待下載審核、S-03～S-06 待額度（免費額度 12/17 凌晨 1:49 恢復）；水塔清洗真實前後對比照已上服務頁）。

## 已完成

- 盤點（docs/inventory.md）：78 商品、11 品牌、6 服務、14 文章。
- `.codex-attachments` 已停止公開並加入 .gitignore；之前提交的 5 張螢幕照片已逐檔檢查，確認無帳號、密碼、token、客戶資料或報價；Eric 已確認不改寫歷史、維持現狀，本項已處理。
- build.py `img_size()` 已支援 WebP 尺寸讀取。
- 縮圖腳本 `tools/make_thumbs.py` 已新增（640px catalog 縮圖）。
- 視覺改版方案（docs/visual-redesign-spec.md）審核通過，Eric 已決定 §11 六件事。
- 階段 1 Design Tokens：site.css 統一色彩、字級、按鈕、卡片、價格樣式。
- 階段 2 分類圖 C-01～C-06：官方照後製 WebP（assets/img/cat-*-v1.webp）。
- 階段 3 首頁版面：11 區塊新版面，Hero 與服務圖先佔位。
- 階段 5 內頁改版：商品、分類、品牌、服務、關於、知識文章。
- 階段 6 SEO 與效能檢查：126 頁全通過，無需改檔。
- 商品卡白色底塊、型號斷行、BRITA GR RO 1000G 換白底圖已修正並目視驗證。

## 待 Eric 決定／提供

- 情境圖等 Eric 確認額度恢復後再生成（目前為免費額度）；Muse 不需主動查額度，Eric 通知後依提示清單逐張生成。
- 真實照片（信任區塊、關於我們）在手機，待後補。
- 頁尾 QR 出現兩次（CTA 區與頁尾），是否拿掉一個。
- 合併 main 上線（階段 7）須 Eric 同意。

## 下一步

1. 階段 4：生成 H-01 Hero 圖（桌機 16:10、手機 4:5）、S-01～S-06 服務圖、A-01～A-06 文章封面，逐張審核後後製 WebP 換上。
2. 真實照片補上後放信任區塊與關於我們。
3. 階段 7：同步 main、列衝突、Eric 同意後合併上線。

## 注意

- 所有改動只在 design-update，不直接改 main、不自行合併。
- 每階段連同產生的 HTML 一起提交，並實際打開預覽目視確認後再回報。
- AI 情境圖只當示意，不可冒充施工實績；商品一律官方照。
- Codex／Claude 只改檔案不 commit，Muse 審核後統一提交。
