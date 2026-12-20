# 鴻達淨水工程企業社 官網（hongda-tw.com）

純靜態網站，放在 GitHub Pages（`CNAME` = hongda-tw.com，`.nojekyll`），沒有後台。所有更新都由 Claude 在這個資料夾裡完成。

## 回覆語言
- 所有對使用者的回覆、提問、摘要一律用**繁體中文**。

## 架構：資料 → 產生器 → 靜態 HTML
- `data/*.json` 是唯一的內容來源；`tools/build.py`（Python 3，只用標準庫）讀取後輸出全站 HTML。
- **不要手改產生出來的 HTML**：`index.html`、`about.html`、`contact.html`、`faq.html`、`finder.html`、`404.html`、`sitemap.xml`、`robots.txt`，以及 `products/`、`services/`、`knowledge/`、`filters/`、`brands/` 整個資料夾。build 時這些資料夾會先被整個刪掉再重建，手改的內容會消失。要改版面或文字模板，就改 `tools/build.py`。
- 手寫、會保留的檔案：`assets/css/site.css`、`assets/js/site.js`、圖片。favicon 實際使用 `assets/img/favicon-32.png`（icon）與 `favicon-180.png`（apple-touch-icon）；`favicon.svg` 只是保留檔，頁面沒有引用。
- build 會先在記憶體產生所有頁面，全部成功後才刪除並重寫輸出資料夾；`bump-version.sh` 用環境變數 `HD_VERSION` 把版本號傳給 build，build 成功後才寫入 `version.json`（失敗時網站檔案與版本號都維持原樣）。

### data/
- `site.json`：公司資料、`contact`（電話、地址、`addressParts` 結構化資料用的地址拆欄、`lineId`/`lineUrl`、`hours`）、`areas`（只用在結構化資料的 areaServed，不顯示在畫面上）、`cases`/`reviews`/`certifications`（只放真實資料；每筆可以是字串，或 `{title, text, source}`；空的時候首頁不輸出區塊）、`brands`（key/name/slug/site/desc）、`categories`（key/name/short/slug/desc/install/seoTitle/seoDesc，可有 `subs`）、`faqs`、`indexable` 開關等。
- `products.json`：所有商品，包含濾心。主要欄位：`id`（同時是頁面檔名 `/products/<id>.html`）、`brand`（對應 brands 的 key）、`cat`（`ro`/`combo`/`whole`/`softener`/`drink`/`filter`）、`sub`（例如全戶淨水的 `pre` 前置過濾、`full` 全戶濾淨）、`image`、`summary`、`points`、`specs`、`price`（沒有就顯示「洽詢」）、`priceNote`、`source`/`sourceText`（價格與規格出處）。
  - 機器與濾心互相連結：機器的 `filters` 列出濾心 id，濾心的 `fits` 列出適用機器 id。沒有對應濾心商品時，可以用 `filterInfo`（model/interval）只顯示文字。濾心的 `interval` 是建議更換週期。
- `services.json`：服務項目（slug、lead、pains、steps、pricing、faqKeys…；可選 `priceHead`/`priceIntro`、頁底行動區塊 `ctaTitle`/`ctaText`、LINE 預填訊息 `lineText`）。
- `articles.json`：知識文章（slug、title、desc、date、cat、blocks、related，可有 updated、sources），分類固定為 build.py 裡的 `ART_CATS`。blocks 支援 `p`、`h2`、`ul`、`table`（["table", 表頭, 列, 說明]）。

### 圖片
- 命名與位置：原始大圖放 `assets/source/`，只留在本機、不進 git（已寫在 `.gitignore`）；處理後網站要用的圖轉成 WebP 放 `assets/img/`，依用途加前綴並帶版本號，例如 `svc-<服務>-v1.webp`、`cat-<分類 slug>-v1.webp`、`cover-<文章 slug>-v1.webp`、`banner-*-v1.webp`、`art-*-v1.webp`、`hero-*-v1.webp`。換圖時改新的版本號（`-v2`），不要覆蓋舊檔。
- 商品主圖：`assets/catalog/`（官方圖放在 `official/`）。
- 縮圖：`assets/catalog/thumb/` 底下用相同路徑；有縮圖就用縮圖，沒有就用原圖。縮圖由 `python3 tools/make_thumbs.py` 產生（長邊 640px）；新增或更換主圖後要先執行它，build 不會自動做。
- `make_thumbs.py` 和 `make_mobile.py` 都用 macOS 的 `sips`，只能在 Mac 上執行。
- 手機用介紹圖：`assets/catalog/m/detail/`（寬 828px），由 `python3 tools/make_mobile.py` 產生；新增或更換介紹圖後要先執行它，build 才會加上 srcset。
- 商品詳情圖：`assets/catalog/detail/<商品 id>/01.jpg…`，build 會自動做成圖庫。
- 每頁專屬分享圖：`python3 tools/make_og.py`（需要 Pillow）會把服務主圖、文章封面轉成 `assets/img/og-svc-<slug>-v1.jpg`、`og-cover-<slug>-v1.jpg`（寬 1200）；更換服務圖或封面後要先執行，build 偵測到檔案才會使用，沒有就用預設 OG 圖。目前 7 個服務、14 篇文章的分享圖都已產生（服務可在 services.json 用 `og` 指定檔名，例如換圖後的 `og-svc-whole-house-v2.jpg`）；新增服務或文章後要再執行一次把分享圖補齊。

### 檢查工具
- `python3 tools/check_site.py`（只用標準庫、唯讀）：build 之後跑，健檢全站產生的 HTML，包括 H1 數量、標題跳級、img alt/寬高、fetchpriority、內部連結與錨點、三個 no-cache meta、noindex、canonical/og:url、sitemap 與頁面一致、超過 200KB 的圖片、JSON-LD 能不能解析。有 FAIL 時 exit 1；加 `--limit 0` 會列出全部明細。

## 每次修改的固定流程
1. 改 `data/` 或 `tools/build.py`（或 css/js）。
2. 執行 `./scripts/bump-version.sh`：用新版本號重新產生全站，成功後寫入 `version.json`，再 `git add -A`。每次更新都必須換新版本號，右上角會顯示版本，舊頁面也會自動重新載入。
3. 在瀏覽器預覽檢查（`.claude/launch.json` 的 `site`，網址 http://localhost:8765）。
4. `git commit` 並 `git push` 到 origin main。用 SSH 帳號 eric8386，**沒有安裝 gh CLI**。

## 一定要遵守的規則
- **保持 noindex**：`data/site.json` 的 `indexable` 維持 `false`，等使用者明確說「全部完成、可以公開」才能改成 true（build 會一起處理 robots meta 和 robots.txt）。
- **不快取宣告**：每個頁面都要有 Cache-Control/Pragma/Expires 三個 no-cache meta（已寫在 `page()` 裡，新增頁面也要走 `page()`）。GitHub Pages 伺服器本身的快取不用處理，也不用跟使用者提。
- **不能捏造**：沒有證照、施工案例、客戶評價，就不要寫，也不要自己編。價格只放品牌官方通路（官網、官方商城或旗艦店）目前實際售價（有特價就用特價），並註明出處；經銷商價格不算；飛利浦在台灣沒有官方價格，機器和濾心都顯示「洽詢」。
- 聯絡資訊**不顯示傳真、不顯示服務地區**。按鈕的行動呼籲文字統一為「LINE 預約諮詢」（內文可說明「預約現場實地勘查」；不是「傳照片估價」）。例外（使用者決定保留）：商品頁「LINE 詢價／預約安裝」、品牌頁「LINE 詢問 品牌名」、分類頁沒有商品時的「LINE 詢問」。
- **H1 不強調「台南」**：在地字詞放 title、description 與內文。例外（使用者同意保留）：三篇以台南為主題的知識文章 H1 維持原樣——`tainan-water-hardness`（台南的自來水硬度高嗎？…）、`tainan-water-tank-cleaning`（台南水塔清洗：…）、`tainan-old-house-pipe-problems`（台南老透天的水管問題：…）。新文章不再比照，要例外須使用者另外同意。
- **價格說法（使用者決定）**：全站統一「**設備售價含標準安裝**；現場管路或施工條件特殊、需要加項時，現場實地勘查後先說明並另行報價，確認後才施工」。洽詢價格的設備則說「報價含標準安裝」＋同一句加項說明。**濾心**只標濾心本身的售價（不含安裝，到府更換請 LINE 諮詢）；**清洗服務**依現場狀況透明報價（可能是 LINE 先確認型號、容量、位置等資訊後報價再約到府，或到府實地勘查後報價，依各服務既有流程；確認後才施工）。價格數字一律照原廠公告、不改動；priceNote 只寫出處（例如「3M 官方旗艦店售價」），不寫含安裝。商品頁價格框下的說明由 build.py 的 `install_note()` 統一輸出（設備有價／設備洽詢／濾心），不需要也不使用 `installIncluded` 欄位。不要自行補「含稅」，也不要編造具體加項收費項目（例如加長管線、開孔的價格）。
- 還沒有 LINE 連結時，LINE 按鈕會自動改連到 `/contact.html`；在 `site.json` 填入 `lineId`/`lineUrl` 就會生效。
- 敏感資料不要放進這個資料夾的 git：這裡的檔案都會公開發布到網站上。
