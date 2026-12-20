# 鴻達淨水網站交接狀態

更新：2026-12-20（同步 main 02ec388 全戶淨水/軟水服務拆兩頁回 design-update，同步至 main 71c1398（服務實拍圖）bump v2026.12.20-2044，merge 6029eb0 合併上站，退回基準 71c1398；build.py 避免 f-string 重用同引號以相容 Python 3.9；iSpring 雙道大胖商品上預覽，依負責人指示修正用詞、兩道皆 20英吋規格補正、商品圖由 Codex 重做去背白底（負責人退回前版）、介紹文加長，並套用 Gemini 第一批文案修正：價格備註改實際價格以 LINE 報價為準、摘要先講痛點、賣點精簡、地下水加勘查備註；缺的主機尺寸／口徑／水壓／保固等規格等負責人提供；新增兩支對應濾心商品（鴻維 PP 與 CTO）進濾心專區並與主機串連，濾心圖由 Codex 生成白底圖（CTO 依負責人更正為淺灰白網紋、白端蓋、無貼標品牌字；PP 用負責人提供實圖由 Codex 去背白底、保留 Filtteck 貼標、移除通路 logo 與藍背景），未合併 main；本文件一頁覆寫最新狀態，不寫價格數字／客戶資料／帳號資訊）

## 目前狀態
- 正式站 hongda-tw.com：v2026.12.19-2053，2026-12-19 標題斷行修正已合併上線（Claude 檢查通過、負責人同意合併）。design-update 09cfa28 合併進 main，merge commit d7ecded，合併前 main b4b1b9c（v2026.12.18-1938，首頁標題斷行修正，已同步進 design）為退回基準（有問題退回該版，不 force push）。Claude 上站前檢查無衝突、check 11/1/0；正式站驗證三商品頁 200、noindex/robots 維持。
- 預覽新增商品：iSpring 鴻維 20英吋雙道大胖水塔過濾器（5微米 PP＋CTO，灰瓶不鏽鋼架），全戶淨水前置分類，官方售價標示含標準安裝，照片為負責人實拍、Codex 重做去背白底版（邊緣乾淨無殘邊），兩道皆 20英吋（第一道鴻維 5微米 PP、第二道 CTO）。用詞依負責人指示：商品頁不出現「原廠」、不強調自有品牌、不提其他通路同款，「官方售價」只標示一處。負責人 2026-12-19 19:55 指示交接 Claude 處理上站（合併 design-update 進 main），本次已授權合併。
- 預覽站：https://design-update.hongda-website.pages.dev（push design-update 後自動部署，目視前等部署完成）。
- 維持 noindex（indexable=false）、robots 全擋。等負責人確認整站完成，才開索引＋GSC＋GA4，未經同意不開。
- tools/check_site.py：11 PASS／1 WARN／0 FAIL（WARN 為 123 張介紹長圖 >200KB，延後評估）。
- 價格含標準安裝、網站標「官方售價」（牌價，實際價格以 LINE 報價為準）；LINE 維持私人加好友、不開官方帳號（負責人決定，不要再推）。

## 本次合併內容（兩邊都保留、未覆蓋）
- Claude 那邊推上 main 的內容已保留：13 篇文章擴充、拿掉「在地」用詞（知識分類「台南用水」）、價格用詞修正、精選 JH-R3000 PLUS、finder 公寓共用水塔改管委會建議。
- 四方測試會議（聯絡轉換，2026-12-18）改善：首頁服務項目下詢問卡（副標負責人定版「先傳照片讓我們了解狀況，現場勘查報價確認才施工」）、施工實績牆前移至產品分類前、商品頁售價下 LINE／撥打電話並列＋營業時間與 LINE ID 顯示、「複製機型與詢問文字」＋一鍵開 LINE 背景複製（失敗不擋）、安裝確認與濾心表下詢問按鈕、頁首電話 900px 以上顯示完整號碼、手機底欄 14px 且商品頁底欄 LINE／電話六四分（首頁底欄維持三顆，負責人決定）、營業時間孤字換行已修。
- 會議共識第 7 項 GA4 流量統計等開放索引再做（負責人決定；看流量與熱門頁面，不做 LINE／電話點擊追蹤）。
- 既有完成：階段 1–6、14 篇文章專屬封面、logo／favicon、六服務頁介紹、OG 分享圖、美編精進、架構／SEO 整理、真實施工照與首頁實績牆 12 格（負責人逐格定版）、關於頁專業訓練與工具與備料。

## main 同步原則（負責人定）
合併前先同步 main 到 design-update：價格／規格／價格用詞以 main 為準，版面／圖片／CSS 以 design-update 為準；非價格規格衝突列出由負責人決定；同步後列變動清單、預覽抽查、負責人確認前不合併 main。本次即照此執行（main 已前進時停下同步，未直接覆蓋）。

- 三新商品標題斷行修正已合併正式站（build.py title_phr 詞組保護：數字+單位、活性碳、第一道／第二道／大胖等不拆行；Claude 只讀檢查通過）。

## 待定事項（等負責人決定，不要自行啟動）
1. 開索引＋GSC＋GA4：等負責人確認整站完成。開索引前檢查清單在 workspace/proactivity/2026-12-18-hongda-launch/開索引前檢查清單.md，要點：sitemap 125 網址與 canonical 已就緒、indexable 改 true 自動拿掉 noindex 並改 robots Allow；check_site.py 第 7 項防誤公開硬守門，開索引那批要同步改成公開模式檢查（AGENTS.md／CLAUDE.md 的 noindex 條文不自行改）；GA4 評估 ID 與 Search Console 驗證需負責人自己的 Google 帳號，無法代辦，順序先埋 GA4＋放 GSC 驗證檔、再開索引合併、最後提交 sitemap。
2. 推廣方式待選：負責人暫時不拍 Reels；開索引＋GSC、Google 商家檔案、圖文貼文與台南在地社團、LINE 舊客與代理商連結，尚未選擇。未經同意不建商家檔案、不開始推廣。
3. 證書合照旁人露臉已上正式站，對方是否介意尚未確認（開索引後 Google 圖片也搜得到，建議公開前確認；不要自行下架）。
4. 延後清單：法規宣稱可疑處、內部文件移私有 repo（待負責人建 repo＋給權限）、介紹長圖評估、分類比較表。
5. 未實測：1101–1280px 中間寬度頁首擠壓、剪貼簿背景複製各 WebView 成功率。

## 派工治理與會議室
- 分工詳見 docs/workflow.md：Muse 統籌審查統一提交；Claude Code 架構／程式／SEO（先方案後實作）；Codex 生圖與版面；Antigravity（Gemini）設計討論與第三方意見、重要議題才邀請。三者只改檔案不 commit／push。
- 省額度：小事 Muse 直接做、派工只派一個、雙邊審查只用於大事。
- 圖片類全交 Codex 處理，Muse 不自己做圖、只審查（負責人 2026-12-19 重申）。
- 只有開會才同步 AI 會議室，一般派工不同步（負責人 2026-12-19 定）。
- 派工模板（2026-12-18 拍板）：Codex `--sandbox workspace-write`＋`approval_policy=never`、子代理預設；Claude Code 不用 bypassPermissions、disallowedTools 禁 git commit／push、design-update 工作忽略 CLAUDE.md 提交步驟（CLAUDE.md／AGENTS.md 不改）、Agent teams 停用；Antigravity 禁用 swarm 與 run-workflow（外掛維持現狀不關）；GitHub 分支保護維持現狀。
- AI 會議室五席顯示名稱（只是標籤，派工照負責人命令、不受名稱限制）：Muse 統籌・派工／Claude 程式・架構／Gemini 分析・評論／Codex 美編・複查／負責人 旁聽・拍板。開會發言、結論、分歧、待拍板同步寫入會議室。
- 工具版本基準（2026-12-18）：Antigravity 1.6.0、Codex 0.177.4、Claude Code 2.1.346；版本更新在此記一行。

## 約束
只改 design-update、不直接改 main、未經負責人同意不合併（本次上站已授權）、不 force push、不刪分支／repo；合併／上線／刪檔／付費先問負責人；產品功效／認證／檢驗數據只用負責人提供資料；實拍不加日期戳與情境示意角標、AI 情境圖加角標；回報前實際目視預覽（含手機寬度），沒驗到的明說。
