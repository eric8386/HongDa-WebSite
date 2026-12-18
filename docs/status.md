# 鴻達淨水網站改版狀態

更新：2026-12-18

## 目前狀態
- 正式站 hongda-tw.com 已上線 v2026.12.18-1732（2026-12-18 合併 design-update 803a36f 進 main，merge commit ef8d91a，合併前 main 6574237 為退回基準）：Claude 正式版內容（文章擴充、拿掉在地用詞、價格用詞修正、精選 JH-R3000 PLUS、finder 管委會建議）＋四方會議聯絡轉換改善，詢問卡副標「先傳照片讓我們了解狀況，現場勘查報價確認才施工」（負責人定版）；預覽 https://design-update.hongda-website.pages.dev
- 維持 noindex（indexable=false）、robots 全擋，等負責人確認整站完成再開索引＋GSC 提交 sitemap
- 改版完成：階段 1–6、14 篇文章專屬封面、logo／favicon、六服務頁介紹、OG 分享圖、美編精進、架構／SEO 整理、真實施工照與首頁施工實績牆 12 格（負責人逐格定版）、關於頁專業訓練與工具與備料
- 價格含標準安裝、網站標「官方售價」（牌價，實際價格以 LINE 報價為準）；LINE 維持私人加好友、不開官方帳號（負責人決定）
- tools/check_site.py：11 PASS／1 WARN／0 FAIL（WARN 為介紹長圖超過 200KB，延後評估）

## 工具分工（詳見 docs/workflow.md）
- Muse 總指揮兼最終審查；Claude Code 架構／程式碼／SEO；Codex 生圖與版面；Antigravity（Gemini）2026-12-17 登入上線，負責設計討論與第三方意見，只在重要議題邀請
- 省額度模式：小事 Muse 直接做、派工只派一個、雙邊審查只用於大事
- Codex／Claude Code／Antigravity 只改檔案不 commit／push，Muse 審查後統一提交 design-update
- 派工權限模板（2026-12-18 拍板）：Codex 固定 `--sandbox workspace-write`＋`approval_policy=never`、子代理維持預設；Claude Code 不用 bypassPermissions、disallowedTools 禁 git commit／push、派工指示忽略 CLAUDE.md 提交步驟（CLAUDE.md 不改）、Agent teams 維持停用；GitHub 分支保護維持現狀
- 工具版本基準（2026-12-18）：Antigravity 1.5.32→1.6.0（自動更新）；Codex 0.177.4；Claude Code 2.1.346。之後版本更新在此記一行變化

## 待負責人決定／下一步
- 四方會議共識（聯絡轉換）第 1、2、3、4、5、6、8 項已實作上預覽（2026-12-18，v2026.12.18-1445）：詢問入口、商品頁 LINE／電話並列、LINE 背景複製機型文字、營業時間與 LINE ID 顯示、頁首電話 900px 門檻、手機底欄 14px 與商品頁六四分、實績牆前移；負責人決定首頁底欄維持三顆、商品頁營業時間孤字換行已修（營業時間／非時段可留 LINE／LINE ID 分段不斷詞），負責人已同意並於 2026-12-18 合併上正式站 v2026.12.18-1732
- 第 7 項 GA4 流量統計等開放索引再做（負責人決定；重點是流量與熱門頁面，非點擊追蹤）
- 推廣引流順序待選（負責人表示暫時不拍 Reels）：開索引＋GSC／Google 商家檔案／圖文貼文與在地社團／舊客連結，尚未選擇，未經同意不開索引、不建商家檔案
- 法規宣稱可疑處延後處理；內部文件移私有 repo 待負責人建 repo 並給權限
- 介紹長圖評估、分類比較表延後；證書合照旁人露臉是否介意上網站待確認
- Antigravity 內建 swarm 外掛與 skills：負責人決定先不關、維持現狀不逐項停用；派工時指示它不要使用 swarm 模式與 run-workflow（已寫入 workflow.md），用途／停用方式／影響已查證回報

## 約束
只改 design-update、不自行合併 main、不 force push、AGENTS.md 不改；合併／上線／刪檔／付費先問負責人；產品功效／認證／檢驗數據只用負責人提供資料；實拍不加日期戳與情境示意角標，AI 情境圖加角標。
