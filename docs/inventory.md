# 鴻達淨水官網 專案盤點（inventory）

- 盤點日期：2026-12-15
- 分支：`design-update`（盤點時工作區乾淨；版本號 `version.json` = `2026.12.15-0017`）
- 方法：用 Python 腳本直接讀 `data/*.json`、`git ls-files`、檔案系統和產生出來的 HTML 統計，不是用估的。數字都標明統計範圍，查不到或對不上的地方會另外註明。

---

## 1. 網站架構

### 1.1 data → build → HTML 流程

```
data/site.json ─────┐   公司、聯絡、11 個品牌、6 個分類、首頁精選 6 款、13 則 FAQ、indexable=false
data/products.json ─┤   78 個商品（含 26 個濾心）
data/services.json ─┤   6 項服務
data/articles.json ─┘   14 篇知識文章
        │
        ▼
tools/build.py（Python 3 標準庫，943 行）
  main():
    1. 刪掉 products/ services/ knowledge/ filters/ brands/
    2. build_home()       → index.html
    3. build_products()   → products/index.html、products/<分類 slug>/index.html（6 個）、products/<id>.html（78 個）
    4. build_services()   → services/index.html、services/<slug>.html（6 個）
    5. build_filters()    → filters/index.html（機器↔濾心對照）
    6. build_brands()     → brands/index.html、brands/<slug>.html（11 個）
    7. build_knowledge()  → knowledge/index.html、knowledge/<slug>.html（14 個）
    8. build_static()     → about.html、contact.html、faq.html、finder.html、404.html
    9. build_meta()       → sitemap.xml（125 個網址，不含 404）、robots.txt（目前是 Disallow: /）
  所有頁面都經過 page()：no-cache 三個 meta、noindex、OG、JSON-LD、header/footer、?v=版本號
        │
        ▼
共 126 個 HTML 檔（根目錄 6 + products 85 + services 7 + knowledge 15 + filters 1 + brands 12）

輔助：
  scripts/bump-version.sh → 寫 version.json → python3 tools/build.py → git add -A
  tools/make_mobile.py    → assets/catalog/detail/** 產生 assets/catalog/m/detail/**（寬 828px，用 macOS sips）
  assets/catalog/thumb/** → 縮圖，要另外產生（build 不會做）；build 有縮圖就用縮圖
```

### 1.2 目錄樹

```
HongDa-WebSite/
├── CLAUDE.md / AGENTS.md          # AI 工作規則（AGENTS.md 不要改）
├── CNAME (hongda-tw.com) / .nojekyll / .gitignore / version.json
├── data/                          # 唯一內容來源
│   ├── site.json  products.json  services.json  articles.json
├── tools/
│   ├── build.py                   # 產生器
│   └── make_mobile.py             # 介紹圖手機版
├── scripts/bump-version.sh
├── docs/
│   ├── workflow.md                # 工作分工
│   └── inventory.md               # 本文件
├── assets/
│   ├── css/site.css               # 手寫，564 行，38,865 bytes
│   ├── js/site.js                 # 手寫，185 行
│   ├── img/                       # logo.png、favicon.svg、line-qr.jpg、hero-*.jpg、lifestyle-*.svg
│   ├── catalog/
│   │   ├── c6e2d5999095.jpg       # BRITA 兩款共用主圖
│   │   ├── official/              # 官方商品主圖
│   │   ├── thumb/                 # 縮圖（路徑和原圖對應）
│   │   ├── detail/<商品 id>/NN.jpg # 商品介紹圖（53 個商品）
│   │   └── m/detail/<商品 id>/     # 介紹圖手機版
│   └── source/01-hero … 06-products/  # 素材資料夾，目前只有 .gitkeep
├── .codex-attachments/            # Codex 附件（見 4.6 的注意事項）
│
├── （以下由 build 產生，不要手改）
├── index.html about.html contact.html faq.html finder.html 404.html sitemap.xml robots.txt
├── products/  index.html、<id>.html ×78、ro/ ro-heater/ whole-house/ water-softener/ under-sink-heater/ cartridges/（各一個 index.html）
├── services/  index.html + 6 頁
├── knowledge/ index.html + 14 頁
├── filters/   index.html
└── brands/    index.html + 11 頁
```

---

## 2. 首頁（index.html，51,184 bytes）

### 2.1 區塊順序（來自 `build_home()`，tools/build.py:361–470）

| # | section class | 標題 | 內容來源 | 主要 CSS class |
|---|---|---|---|---|
| 1 | `hero` | 從水塔到水龍頭，全家用水一次顧好 | `HERO_TILES`（build.py:342）：直輸 RO 用 brita-mypure-gr-1000 主圖、軟水用 `assets/img/hero-softener.jpg`、全戶用 `assets/img/hero-whole.jpg`；另外有 3 個清洗服務連結 | `hero-grid` `hero-copy` `hero-cta` `hero-points` `hero-tiles` `ht` `ht-img` `ht-txt` `ht-svc` |
| 2 | `sec sec-pains` | 你家也有這些用水問題嗎？ | build.py 寫死 4 個困擾 | `pains` `pain` |
| 3 | `sec sec-flow` | 水從水塔流到你的杯子… | 5 個節點（水塔→管路→全戶過濾→全戶軟水→廚房飲水），用 `<template>` 加 JS 切換 | `flow` `flow-track` `flow-node` `flow-detail` |
| 4 | `sec` | 安裝、清洗、保養一次到位 | services.json 全部 6 項（`service_card`） | `s-grid` |
| 5 | `sec sec-soft` | 依用途挑選淨水設備 | site.json 的 6 個分類，每類附商品數 | `cats` `cat-card` `cat-ic` `count` |
| 6 | `sec` | 常被詢問的推薦機型 | site.json `featured` 的 6 款（`product_card`） | `p-grid feat` |
| 7 | `sec sec-dark` | 從諮詢到完工，每一步都清楚 | 5 個流程步驟 | `process` `no` |
| 8 | `sec`#finder | 3 步驟，找出適合你家的淨水方案 | `QUIZ` 互動問卷（site.js） | `finder-wrap` `finder-copy` `quiz` |
| 9 | `sec sec-soft` | 把每一分錢花在真正需要的地方 | 4 個「為什麼選擇」，品牌名稱從 site.json 帶入 | `whys` `why` |
| — | （條件區塊） | 客戶怎麼說 | 只有 `cases`/`reviews`/`certifications` 有資料才會出現；**目前三個都是空陣列，所以不輸出** | — |
| 10 | `sec` | 選購前最常被問的問題 | site.json `faqs` 前 5 則，加 FAQPage JSON-LD | `narrow` `faq` |
| 11 | `cta-band` | 不確定該選哪一種？先加 LINE 問問看 | `cta_band()` | `cta-band` |

首頁 `<img>` 共 10 個：hero 3 張、精選商品 6 張（都用 `thumb/`）、footer 的 LINE QR 1 張。OG 圖用 brita-mypure-gr-600 的主圖。外部資源只有 Google Fonts（Noto Sans TC 400/500/700/900）。

### 2.2 CSS 使用情況（assets/css/site.css）

- 大小：564 行，38,865 bytes；`:root` 有 21 個 CSS 變數。
- `@media` 一共 11 個：斷點有 1280 / 1101(min) / 1100 / 960 / 640px，另外有 `prefers-reduced-motion`。
- CSS 裡沒有外部圖片 `url()`，只有 2 個內嵌 SVG data URI（波浪分隔線、下拉箭頭）。
- CSS 定義了 203 個 class 選擇器（用 regex 統計，是近似值）；首頁用到 108 個 class。
- 首頁有用但 CSS 沒寫規則的 class：`hero-copy`、`ht-ro`、`ht-softener`、`ht-whole`、`quiz-form`（大多是語意或給 JS 掛鉤用，不算錯）。
- CSS 有寫、126 個 HTML 都沒用到的 class：
  - 只在 JS 或 build.py 動態產生：`cur`、`notice`、`open`、`ph`、`ph-ic`、`q-actions`、`q-recs`、`q-sum`、`zero`（正常）。
  - JS 和 build.py 都找不到：**`match-tbl`**（可能是沒在用的樣式，可以考慮清掉）。

---

## 3. 商品、品牌、服務

### 3.1 商品統計（data/products.json，共 78 個）

| 分類 key | 名稱 | slug | 數量 |
|---|---|---|---|
| ro | 直輸 RO 淨水器 | ro | 5 |
| combo | 淨熱一體機 | ro-heater | 6 |
| whole | 全戶淨水 | whole-house | 16（前置過濾 `pre` 7、全戶濾淨 `full` 9） |
| softener | 全戶軟水 | water-softener | 18 |
| drink | 廚下加熱器 | under-sink-heater | 7 |
| filter | 濾心耗材 | cartridges | 26 |
| **合計** | | | **78**（機器 52、濾心 26） |

- 有標價 64 個，顯示「洽詢」14 個（飛利浦 8、宮黛 3、潤新 2、CLACK JWS250 1）。
- 78 個商品都有 `image`，而且都有對應縮圖；不重複的主圖 77 張（`brita-mypure-gr-600` 和 `brita-mypure-gr-1000` 共用 `assets/catalog/c6e2d5999095.jpg`）。
- 有介紹圖庫（`assets/catalog/detail/<id>/`）的商品：53 個。
- 機器↔濾心連結：有 `filters` 的 17 個、有 `fits` 的 24 個、用 `filterInfo` 純文字的 15 個。

### 3.2 商品清單（id／名稱／品牌／建議售價）

**直輸 RO（ro，5）**

| id | 名稱 | 品牌 | 價格 |
|---|---|---|---|
| brita-mypure-gr-600 | BRITA mypure GR 600 直輸 RO | BRITA | 21000 |
| brita-mypure-gr-1000 | BRITA mypure GR 1000 直輸 RO | BRITA | 22250 |
| everpoll-ro-600g | EVERPOLL RO-600G 直出 RO 淨水器 | EVERPOLL | 14800 |
| everpoll-ro-900g | EVERPOLL RO-900G 直出 RO 淨水器 | EVERPOLL | 20800 |
| everpoll-ro-900g-pro | EVERPOLL RO-900G PRO 直出 RO 淨水器 | EVERPOLL | 23800 |

**淨熱一體機（combo，6）**

| id | 名稱 | 品牌 | 價格 |
|---|---|---|---|
| 3m-hpure-15g | 3M AQUA-PURE HPURE-15G 淨熱一體觸控式櫥下熱飲機 | 3M | 41900 |
| 3m-hpure-18p | 3M AQUA-PURE HPURE-18P 淨熱一體觸控式櫥下熱飲機 | 3M | 40000 |
| philips-aut7063r23 | 飛利浦 PHILIPS AUT7063R23 櫥下型 RO 瞬熱系統 | PHILIPS | 洽詢 |
| philips-aut7005 | 飛利浦 PHILIPS AUT7005 櫥下型 RO 瞬熱系統 | PHILIPS | 洽詢 |
| jgf-aq928 | 淨工坊 AQUAS AQ928 RO 淨熱一體機 | AQUAS | 45000 |
| jgf-s800 | 淨工坊 AQUAS S800 RO 淨熱一體機 | AQUAS | 45000 |

**全戶淨水（whole，16）**

| id | sub | 名稱 | 品牌 | 價格 |
|---|---|---|---|---|
| 3m-bfs3-40bk | pre | 3M BFS3-40BK 曜石黑前置反洗系統 | 3M | 19900 |
| 3m-fwd-f42wa | pre | 3M FWD-F42WA 全戶式前置反洗系統（自動） | 3M | 9900 |
| aquaclio-bcp-1f | pre | 克麗歐 AQUACLiO BCP-1F 全戶雜質過濾器 | AQUACLiO | 9000 |
| aquaclio-pfk04-xu06m | pre | 克麗歐 AQUACLiO PFK04-XU06M 前置反沖過濾器（手動） | AQUACLiO | 13700 |
| aquaclio-pfk04-mu06m | pre | 克麗歐 AQUACLiO PFK04-MU06M 前置反沖過濾器（手動／調壓） | AQUACLiO | 23700 |
| aquaclio-pfk04-mu10a | pre | 克麗歐 AQUACLiO PFK04-MU10A 自動前置反沖過濾器（自動／調壓） | AQUACLiO | 33700 |
| supurior-cpf-3-m | pre | 速沛優 SUPURIOR 前置反洗過濾器 CPF-3-M | SUPURIOR | 8800 |
| 3m-ss801 | full | 3M SS801 全戶式不鏽鋼淨水系統 | 3M | 26800 |
| 3m-ss802 | full | 3M SS802 全戶式不鏽鋼淨水系統 | 3M | 33800 |
| aquaclio-elf35-cn10g | full | AQUACLiO+ CARE 全戶降氯淨水系統 | AQUACLiO | 77000 |
| aquaclio-elf35-cn10f | full | AQUACLiO+ CARE 全戶抗菌雜質過濾系統 | AQUACLiO | 77000 |
| aquaclio-bcp-1g | full | 克麗歐 AQUACLiO BCP-1G 全戶除氯過濾器 | AQUACLiO | 11000 |
| everpoll-fh-200 | full | EVERPOLL 傳家寶全戶濾淨 200噸 FH-200 | EVERPOLL | 26800 |
| everpoll-fh-230 | full | EVERPOLL 傳家寶全戶濾淨 230噸 FH-230 | EVERPOLL | 27500 |
| everpoll-fh-301 | full | EVERPOLL 傳家寶全戶濾淨 300噸 FH-301 | EVERPOLL | 32000 |
| everpoll-fh-500n | full | EVERPOLL 全戶濾淨系統 500噸 FH-500N | EVERPOLL | 48000 |

**全戶軟水（softener，18）**

| id | 名稱 | 品牌 | 價格 |
|---|---|---|---|
| clack-cws18-2e10r | 克拉克 CLACK CWS18 智能軟水系統 | CLACK | 63000 |
| clack-cws35-2e10r | 克拉克 CLACK CWS35 智能軟水系統 | CLACK | 73500 |
| clack-jws250 | 克拉克 CLACK JWS250 智慧藍光軟水設備 | CLACK | 洽詢 |
| aquaclio-ems18-cn10r | 克麗歐 AQUACLiO 智慧高效軟水系統 EMS18 | AQUACLiO | 81000 |
| aquaclio-ems35-cn10r | 克麗歐 AQUACLiO 智慧高效軟水系統 EMS35 | AQUACLiO | 97000 |
| aquaclio-eva-180r | 克麗歐 AQUACLiO 尊爵型軟水系統 EVA-180R | AQUACLiO | 87000 |
| aquaclio-eva-350r | 克麗歐 AQUACLiO 尊爵型軟水系統 EVA-350R | AQUACLiO | 104000 |
| aquaclio-dcs-180r | 克麗歐 AQUACLiO 晶鑽型軟水系統 DCS-180R | AQUACLiO | 87000 |
| aquaclio-dcs-350r | 克麗歐 AQUACLiO 晶鑽型軟水系統 DCS-350R | AQUACLiO | 104000 |
| aquaclio-dcs-370r1 | 克麗歐 AQUACLiO 晶鑽型複合軟水系統 DCS-370R1 | AQUACLiO | 128000 |
| aquaclio-spx-330r | 克麗歐 AQUACLiO 分離型軟水系統 SPX-330R | AQUACLiO | 73500 |
| supurior-sr-1035 | SUPURIOR 速沛優 SR-1035 智能型軟水機 | SUPURIOR | 84500 |
| everpoll-jh-r2000 | EVERPOLL JH-R2000 全戶柔淨軟水機 18L | EVERPOLL | 58000 |
| everpoll-jh-r3000 | EVERPOLL JH-R3000 全戶柔淨軟水機 28L | EVERPOLL | 68000 |
| everpoll-jh-r2000-plus | EVERPOLL JH-R2000 PLUS 全戶柔淨軟水機 18L | EVERPOLL | 58000 |
| everpoll-jh-r3000-plus | EVERPOLL JH-R3000 PLUS 全戶柔淨軟水機 28L | EVERPOLL | 68000 |
| runxin-rl-r150s | 潤新 RUNXIN RL-R150S 全戶型自動軟水機 | RUNXIN | 洽詢 |
| runxin-rl-r150q | 潤新 RUNXIN RL-R150Q 全戶軟水機 | RUNXIN | 洽詢 |

**廚下加熱器（drink，7）**

| id | 名稱 | 品牌 | 價格 |
|---|---|---|---|
| gundai-gd600 | 宮黛 GD600 櫥下觸控式雙溫飲水機 | GUNDAI | 洽詢 |
| gundai-gd800 | 宮黛 GD800 櫥下觸控式冰溫熱三溫飲水機 | GUNDAI | 洽詢 |
| gundai-gd-cross | 宮黛 GD CROSS 櫥下智慧互動式雙溫飲水機 | GUNDAI | 洽詢 |
| everpoll-evb-298-e | 愛科 EVB-298-E 廚下型雙溫 UV 觸控飲水機 | EVERPOLL | 35000 |
| everpoll-ep-168-plus | 愛科 EP-168 PLUS 廚下型調溫無壓飲水機 | EVERPOLL | 32000 |
| everpoll-evb-398 | 愛科 EVB-398 智能廚下型三溫 UV 觸控飲水機 | EVERPOLL | 42000 |
| lvwa-yo-50 | 綠瓦 Rewatt YO-50 櫥下瞬熱飲水機 | REWATT | 36000 |

**濾心耗材（filter，26）**

| id | 名稱 | 品牌 | 價格 |
|---|---|---|---|
| everpoll-r-pp | EVERPOLL R-PP 全效複合式濾芯 | EVERPOLL | 1280 |
| everpoll-r-ro | EVERPOLL R-RO RO 逆滲透膜 | EVERPOLL | 3880 |
| everpoll-r-ac | EVERPOLL R-AC 高效活性碳過濾 | EVERPOLL | 1200 |
| everpoll-ro-900acf | EVERPOLL RO-900ACF 複合式濾芯 | EVERPOLL | 2500 |
| everpoll-ro-900ro | EVERPOLL RO-900RO RO 濾膜濾芯（2 入組） | EVERPOLL | 3880 |
| everpoll-fh-020 | EVERPOLL 傳家寶全戶濾淨FH-200專用濾芯 FH-020 | EVERPOLL | 4900 |
| everpoll-fh-023 | EVERPOLL 傳家寶全戶濾淨FH-230專用濾芯 FH-023 | EVERPOLL | 5000 |
| everpoll-fh-030 | EVERPOLL 傳家寶全戶濾淨FH-301專用濾芯 FH-030 | EVERPOLL | 6300 |
| everpoll-fh-050n | EVERPOLL 全戶濾淨系統FH-500N專用濾芯 FH-050N | EVERPOLL | 7500 |
| everpoll-fh-015 | EVERPOLL 傳家寶全戶濾淨FH-151專用濾芯 FH-015 | EVERPOLL | 5000 |
| everpoll-fh-050 | EVERPOLL 傳家寶全戶濾淨FH-500專用濾芯 FH-050 | EVERPOLL | 7500 |
| 3m-ap817 | 3M 全戶式活性碳濾芯 AP817（SS801 適用） | 3M | 2990 |
| 3m-ap817-2 | 3M 全戶式活性碳濾芯 AP817-2（SS802 適用） | 3M | 5480 |
| 3m-hpure-r600-car | 3M AQUA-PURE HPURE-R600-CAR 活性碳棒逆滲透複合式替換濾心 | 3M | 8200 |
| 3m-hpure-r800-car | 3M AQUA-PURE HPURE-R800-CAR 活性碳棒逆滲透複合式替換濾心 | 3M | 9200 |
| brita-gr600-4-in-1 | BRITA mypure GR 4in1 四重過濾濾芯 | BRITA | 2750 |
| brita-gr600-ro | BRITA mypure GR RO 濾芯 600G | BRITA | 5600 |
| brita-gr1000-ro | BRITA mypure GR RO 濾芯 1000G | BRITA | 8100 |
| jgf-mro928 | 淨工坊 AQUAS MRO928 五合一 RO 複合式濾芯 | AQUAS | 6800 |
| jgf-mro800 | 淨工坊 AQUAS MRO800 五合一 RO 複合式濾芯 | AQUAS | 7800 |
| philips-aut601cf | PHILIPS 飛利浦 3 合 1 前置複合濾芯 AUT601CF | PHILIPS | 洽詢 |
| philips-aut601r23 | PHILIPS 飛利浦 AQP 水通道蛋白 RO 濾芯 AUT601R23/96 | PHILIPS | 洽詢 |
| philips-aut604cb | PHILIPS 飛利浦 ALK 微鹼礦化濾芯 AUT604CB/96 | PHILIPS | 洽詢 |
| philips-aut821 | PHILIPS 飛利浦 CP 複合濾芯 AUT821/96 | PHILIPS | 洽詢 |
| philips-aut822 | PHILIPS 飛利浦 AQP RO 濾芯 AUT822/96 | PHILIPS | 洽詢 |
| philips-aut823 | PHILIPS 飛利浦 GAC 椰殼活性碳濾芯 AUT823/96 | PHILIPS | 洽詢 |

> 備註：`everpoll-fh-015`、`everpoll-fh-050` 的名稱寫適用 FH-151／FH-500，但這兩台機器不在 products.json 裡（只有 FH-500N）。這是資料現況，本文件沒有判斷對錯。

### 3.3 品牌（site.json `brands`，共 11 個）

| key | 名稱 | 頁面 | 商品數 |
|---|---|---|---|
| EVERPOLL | 愛科濾淨 EVERPOLL | /brands/everpoll.html | 25 |
| AQUACLiO | 克麗歐 AQUACLiO | /brands/aquaclio.html | 15 |
| 3M | 3M | /brands/3m.html | 10 |
| PHILIPS | 飛利浦 PHILIPS | /brands/philips.html | 8 |
| BRITA | BRITA 碧然德 | /brands/brita.html | 5 |
| AQUAS | 淨工坊 AQUAS | /brands/aquas.html | 4 |
| CLACK | 克拉克 CLACK | /brands/clack.html | 3 |
| GUNDAI | 宮黛 GUNG DAI | /brands/gundai.html | 3 |
| SUPURIOR | 速沛優 SUPURIOR | /brands/supurior.html | 2 |
| RUNXIN | 潤新 RUNXIN | /brands/runxin.html | 2 |
| REWATT | 綠瓦 Rewatt | /brands/rewatt.html | 1 |
| | | 合計 | 78 |

### 3.4 服務（data/services.json，共 6 項）

| slug | 名稱 | 頁面 | 特殊欄位 |
|---|---|---|---|
| tank-cleaning | 水塔清洗 | /services/tank-cleaning.html | — |
| pipe-cleaning | 自來水管路清洗 | /services/pipe-cleaning.html | — |
| solar-heater-cleaning | 太陽能熱水器清洗 | /services/solar-heater-cleaning.html | notice、priceHead、priceIntro、ctaTitle、ctaText、lineText |
| ro-install | 直輸 RO 安裝 | /services/ro-install.html | category |
| whole-house | 全戶淨水／軟水安裝 | /services/whole-house.html | category |
| maintenance | 安裝與定期保養 | /services/maintenance.html | category |

其他內容：知識文章 14 篇（選購指南 4、台南在地 3、水質知識 2、濾心與保養 2、故障排查 2、安裝與空間規劃 1）；FAQ 13 則；`cases`/`reviews`/`certifications` 都是空的。

---

## 4. 圖片

### 4.1 「734 張」怎麼算

整個 repo（不含 `.git`）實際掃到的圖片檔是 **743 張**，而且全部都已經進 git。下面的算法剛好得到 734：

| 範圍 | 數量 |
|---|---|
| repo 全部圖片（jpg/png/svg） | 743 |
| 扣掉 `.codex-attachments/` 的 5 張 → `assets/` 底下 | 738 |
| 再扣掉 4 個 SVG → `assets/` 底下點陣圖（jpg+png） | **734** |

**你給的 734 應該是指「`assets/` 底下的 JPG＋PNG」**，但這是我推算的，不確定原本怎麼統計。以下統計都用 743 張全部列出，方便比對。

### 4.2 格式統計（全部 743 張）

| 格式 | 數量 | 大小 |
|---|---|---|
| .jpg | 738 | 101.21 MB |
| .png | 1（assets/img/logo.png） | 0.06 MB |
| .svg | 4（favicon + 3 張 lifestyle） | 0.01 MB |
| .webp / .avif / .gif | 0 | — |
| **合計** | **743** | **101.28 MB** |

目前**完全沒有 WebP**。workflow.md 規定處理好的圖要轉成 WebP，所以之後 `img_size()`（build.py:242，只讀 JPEG/PNG 檔頭）要補上 WebP 的支援，不然 WebP 圖片不會輸出 width/height。

### 4.3 依資料夾統計

| 資料夾 | 數量 | 大小 | 用途 |
|---|---|---|---|
| assets/catalog/detail/ | 308 | 66.58 MB | 53 個商品的介紹圖庫（全部 .jpg） |
| assets/catalog/m/detail/ | 260 | 22.47 MB | 介紹圖手機版（寬 828px；原圖寬度 ≤ 900px 就不產生，所以比 308 少） |
| assets/catalog/official/ | 80 | 8.08 MB | 官方商品主圖 |
| assets/catalog/thumb/ | 81 | 2.72 MB | 縮圖 |
| assets/catalog/c6e2d5999095.jpg | 1 | 0.04 MB | BRITA 共用主圖 |
| assets/img/ | 8 | 約 0.17 MB | logo.png、favicon.svg、line-qr.jpg、hero-softener.jpg、hero-whole.jpg、lifestyle-install/kitchen/tea.svg |
| .codex-attachments/ | 5 | 1.21 MB | Codex 附件（不是網站圖片） |
| assets/source/ | 0 | — | 只有 6 個 .gitkeep |

`detail/` 佔總容量約 66%，是最需要壓縮或轉 WebP 的地方。

### 4.4 引用方式

| 方式 | 在哪裡 | 說明 |
|---|---|---|
| products.json `image` 欄位 | 78 筆（77 張不重複） | 76 張在 `official/`，2 筆指向 `catalog/c6e2d5999095.jpg` |
| build.py 寫死路徑 | 5 個檔案 | `assets/img/logo.png`、`favicon.svg`、`line-qr.jpg`、`hero-softener.jpg`、`hero-whole.jpg` |
| `img_html()` 自動換縮圖 | build.py:264 | 把 `assets/catalog/` 換成 `assets/catalog/thumb/`，縮圖存在就用縮圖；同時輸出 width/height、loading="lazy" |
| 掃資料夾自動做圖庫 | `gallery_html()` build.py:500 | 有 `assets/catalog/detail/<id>/` 就整個資料夾做成圖庫 |
| srcset 手機版 | build.py:510 | 對應的 `m/detail/` 檔案存在才加 `srcset="… 828w, … 原寬w"` |
| og:image | `page()` | 每頁 1 個，126 頁一共 126 個 |
| CSS / JS | — | 沒有引用圖檔（CSS 只有 2 個內嵌 SVG data URI） |
| data/site.json、services.json、articles.json | — | 沒有圖片路徑 |

產生出來的 HTML 統計：`<img>` 1,169 個、`srcset` 260 個、`loading="lazy"` 1,087 個、不重複的圖片路徑 727 個；引用的檔案全部都存在（沒有壞圖）。

### 4.5 沒有被引用的圖片：16 張

判斷方式：檔案路徑沒有出現在任何產生出來的 HTML、site.css、site.js 裡。

| 數量 | 檔案 | 說明 |
|---|---|---|
| 5 | `.codex-attachments/**/10000429{90,92,93,94,95}.jpg` | Codex 附件，不是網站圖片 |
| 4 | `assets/catalog/official/{0cb2aa42,2e198b8e,447c317b,b69d4b05}.jpg` | 沒有商品用到的舊主圖 |
| 4 | `assets/catalog/thumb/official/{同上 4 張}.jpg` | 上面 4 張的縮圖 |
| 3 | `assets/img/lifestyle-{install,kitchen,tea}.svg` | 目前沒有任何頁面使用 |

如果只算 `assets/` 底下，沒被引用的有 11 張（738 − 727 = 11，數字對得上）。**刪不刪要先問朱世文**（workflow.md 規定刪檔要先問）。

### 4.6 注意：`.codex-attachments/` 被 commit 進 git 了

AGENTS.md 寫「`.codex-attachments/` 不要加進 git」，但這 5 張 jpg 已經在 git 裡（commit 8c0844e），`.gitignore` 也沒有排除它。因為 bump-version.sh 會 `git add -A`，以後新的附件也會被加進去。另外這個資料夾會跟著網站公開發布。建議 Muse 決定要不要把它從 git 移除，並加進 `.gitignore`（本次盤點沒有做任何修改）。

---

## 5. 可以修改與必須保留的檔案

依據：CLAUDE.md、AGENTS.md、docs/workflow.md。

### 5.1 可以修改（手寫的原始檔）

| 檔案 | 用途 | 誰負責（workflow.md） |
|---|---|---|
| `data/site.json`、`products.json`、`services.json`、`articles.json` | 內容 | Claude Code／Codex |
| `tools/build.py` | 版面結構、文字模板、SEO（只能用標準庫） | Claude Code |
| `tools/make_mobile.py` | 手機版介紹圖工具 | Claude Code |
| `assets/css/site.css` | 樣式 | Codex（美編）／Claude Code |
| `assets/js/site.js` | 互動 | Claude Code |
| `assets/img/**`、`assets/catalog/**` | 圖片（處理好的 WebP 放在現有資料夾，不另外開新的） | Codex |
| `assets/source/0X-*/` | 素材，檔名用英文小寫加連字號加 `-vN` | Muse／朱世文 |
| `version.json` | 只能用 `./scripts/bump-version.sh` 更新 | — |
| `docs/*.md` | 文件（本次只改了 inventory.md） | — |

### 5.2 不能手改（build 產生，下次 build 會被覆蓋或整個刪掉重建）

- 根目錄：`index.html`、`about.html`、`contact.html`、`faq.html`、`finder.html`、`404.html`、`sitemap.xml`、`robots.txt`
- 整個資料夾：`products/`、`services/`、`knowledge/`、`filters/`、`brands/`（`main()` 會先 `shutil.rmtree` 再重建）

### 5.3 必須保留、不能隨便動

| 檔案／設定 | 原因 |
|---|---|
| `AGENTS.md` | workflow.md 明定不要修改 |
| `CLAUDE.md` | 專案規則 |
| `CNAME`、`.nojekyll` | GitHub Pages 網域和設定 |
| `scripts/bump-version.sh` | 版本號加重建的固定流程 |
| `data/site.json` 的 `indexable: false` | 朱世文明確說「可以公開」之前都要維持 |
| `page()` 裡的 Cache-Control／Pragma／Expires 三個 no-cache meta | 每頁都要有，新增頁面也要走 `page()` |
| `.gitignore`（`.DS_Store`、`.claude/`、`website-transfer.zip`） | 避免敏感或不相關的檔案進 git |
| 內容紅線 | 不能編造證照、案例、評價、價格、規格；飛利浦一律「洽詢」；不顯示傳真、服務地區、負責人姓名；H1 不強調「台南」；不要加回「水質檢測」；CTA 統一「LINE 預約諮詢」（商品頁、品牌頁、分類空狀態的例外文字照舊） |
| Git 規則 | Claude Code／Codex 不 commit、不 push；一律在 `design-update` 分支工作；合併到 main、上線、刪檔都要先問朱世文；禁止 force push |

---

## 6. 查不到或要再確認的地方

1. **「734 張」的統計範圍**：實際是 743 張，推算 734 = `assets/` 底下的 JPG＋PNG（見 4.1）。
2. **首頁 hero 的介紹文字有「台南在地淨水工程」**：H1 本身沒有寫台南，符合規則；不過 lead 段落、hero-points（「台南到府服務」）和 `<title>` 都有「台南」。AGENTS.md 只限制 H1，這裡記下來給 SEO 審查參考。
3. **`make_mobile.py` 只能在 macOS 跑**（用 `sips`），在 Linux VM 沒辦法產生手機版圖片。
4. **縮圖產生方式**：repo 裡找不到產生 `thumb/` 的腳本，CLAUDE.md 也只寫「要另外產生」。
5. **lifestyle-*.svg 原本的用途**：查不到哪個版本用過，沒有被引用。
6. CSS class 統計是用 regex 算的，複合選擇器、偽類可能會有一點誤差；但「首頁有用但 CSS 沒有規則」和「CSS 有但沒用到」這兩份清單有逐一比對 HTML、JS、build.py。
