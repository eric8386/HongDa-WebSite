#!/usr/bin/env python3
"""鴻達淨水 網站產生器：讀取 data/*.json，輸出靜態 HTML 頁面。

用法：python3 tools/build.py   （通常由 scripts/bump-version.sh 呼叫）
日常更新只需要修改 data/ 內的 JSON，再重新產生即可。
"""
import json, os, html, shutil, datetime, re
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f:
        return json.load(f)

SITE = load('site.json')
PRODUCTS = load('products.json')
SERVICES = load('services.json')
ARTICLES = load('articles.json')
# 版本號：scripts/bump-version.sh 以環境變數 HD_VERSION 傳入（build 成功後才寫入 version.json）；
# 單獨執行 build.py 時沿用 version.json 現有值。
V = os.environ.get('HD_VERSION', '').strip()
if not V:
    try:
        V = load('../version.json')['version']
    except Exception:
        V = 'dev'

PBY = {p['id']: p for p in PRODUCTS}
CATS = {c['key']: c for c in SITE['categories']}
def cat_url(k): return f'/products/{CATS[k]["slug"]}/'
def sub_of(p):
    return next((x for x in CATS[p['cat']].get('subs', []) if x['key'] == p.get('sub')), None)
def cat_label(p):
    sb = sub_of(p)
    return f'{CATS[p["cat"]]["short"]}・{sb["name"]}' if sb else CATS[p['cat']]['short']
BRANDS = {b['key']: b for b in SITE['brands']}
C = SITE['contact']
DOMAIN = SITE['domain'].rstrip('/')
OUT_PAGES = []  # for sitemap：(path, lastmod 或 None)
OUTPUT = {}     # 相對路徑 → 檔案內容；全部產生成功後才一次寫入磁碟（見 main）
OUT_DIRS = ('products', 'services', 'knowledge', 'filters', 'brands')
DEFAULT_OG = 'assets/img/og-image-v1.jpg'

def e(s):
    return html.escape(str(s if s is not None else ''), quote=True)

def title_phr(s):
    """商品標題詞組保護：數字+單位與關鍵詞不拆行（.phr inline-block）。"""
    esc = e(s)
    pat = r'(\d+(?:\.\d+)?\s*(?:英吋|微米|吋|公升|公斤|年)|壓縮活性碳|活性碳|雙道大胖|水塔過濾器|棉質濾心|第一道|第二道|大胖)'
    return re.sub(pat, r'<span class="phr">\1</span>', esc)

def a(path):
    """Versioned asset URL (no-cache by URL)."""
    return '/' + path.lstrip('/') + '?v=' + quote(V)

def tel(n):
    return ''.join(ch for ch in str(n) if ch.isdigit() or ch == '+')

def line_href():
    if C.get('lineUrl'):
        return C['lineUrl']
    if C.get('lineId'):
        # 個人 LINE ID 用 ~ID 加好友；官方帳號 ID（@開頭）直接接在 /R/ti/p/ 後
        lid = C['lineId']
        return 'https://line.me/R/ti/p/' + quote(lid if lid.startswith('@') else '~' + lid)
    return '/contact.html'

def tel_no():
    return C.get('mobile') or C.get('phone') or ''

def contact_meta(cls='cta-meta'):
    """CTA 旁的營業時間與 LINE ID（資料都來自 site.json contact，只此一處組字，避免多份文字不一致）。"""
    parts = []
    if C.get('hours'):
        parts.append(f'<span>營業時間：{e(C["hours"])}</span>')
        parts.append('<span>非時段可留 LINE</span>')
    if C.get('lineId'): parts.append(f'<span>LINE ID：{e(C["lineId"])}</span>')
    return f'<p class="{cls}">{"".join(parts)}</p>' if parts else ''

def ask_box(lead, note='', label='LINE 預約諮詢', copy='', meta=False):
    """內文詢問入口：綠色 LINE 按鈕＋輔助文案（＋選填小字）。copy＝點擊時背景嘗試複製的詢問文字（商品頁帶機型）。"""
    ca = f' data-copy-text="{e(copy)}"' if copy else ''
    small = f'<small class="ask-note">{e(note)}</small>' if note else ''
    return (f'<div class="ask-box"><a class="btn btn-line" href="{e(line_href())}" data-line{ca}>{ic("line")}<span>{e(label)}</span></a>'
            f'<div class="ask-copy"><p class="ask-lead">{e(lead)}</p>{small}{contact_meta("ask-meta") if meta else ""}</div></div>')

def price_html(p, big=False):
    if p.get('price'):
        note = f'<small>{e(p.get("priceNote") or "官方售價")}</small>' if big else ''
        return f'<span class="price"><em>官方售價</em> NT${p["price"]:,}{note}</span>'
    return '<span class="price ask"><em>價格</em> 請洽 LINE</span>'

def install_note(p):
    """商品頁價格框下方的安裝說明（使用者決定）：設備售價含標準安裝，現場加項另行報價；濾心只標本身價格。"""
    if p.get('cat') == 'filter':
        if p.get('price'):
            return '此為濾心本身的官方售價；需要到府更換，可加 LINE 諮詢。'
        return '價格請洽詢；需要到府更換，可加 LINE 諮詢。'
    extra = '現場管路或施工條件特殊、需要加項時，會在現場實地勘查後先說明並另行報價，確認後才施工。'
    if p.get('price') and p.get('brand') == 'iSpring':
        return '設備售價含標準安裝；' + extra
    if p.get('price'):
        return '設備售價含標準安裝（價格依原廠官方通路公告）；' + extra
    return '報價含標準安裝；' + extra

# ---------- icons ----------
ICONS = {
 'drop': '<path d="M12 2.7c3.6 4.3 6.5 8 6.5 11.3a6.5 6.5 0 0 1-13 0c0-3.3 2.9-7 6.5-11.3z"/>',
 'line': '<path d="M12 3C6.5 3 2 6.6 2 11c0 3.9 3.5 7.2 8.3 7.9.3.1.8.2.9.5.1.3.1.7 0 1l-.1.9c0 .3-.2 1 .9.5s6-3.5 8.2-6.1c1.5-1.7 2.3-3.4 2.3-5.2C22 6.6 17.5 3 12 3z"/>',
 'phone': '<path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.6 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.6 3.6a1 1 0 0 1-.25 1z"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
 'check': '<path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
 'tank': '<path d="M5 6c0-1.7 3.1-3 7-3s7 1.3 7 3v10c0 1.7-3.1 3-7 3s-7-1.3-7-3z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M5 6c0 1.7 3.1 3 7 3s7-1.3 7-3M12 19v3" fill="none" stroke="currentColor" stroke-width="1.8"/>',
 'pipe': '<path d="M3 8h9a3 3 0 0 1 3 3v10M3 13h6a1 1 0 0 1 1 1v7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M17 4.5c1.4 1.7 2.5 3 2.5 4.2a2.5 2.5 0 0 1-5 0c0-1.2 1.1-2.5 2.5-4.2z" fill="currentColor"/>',
 'test': '<path d="M9 3h6M10 3v6.5L5.2 18a2 2 0 0 0 1.8 3h10a2 2 0 0 0 1.8-3L14 9.5V3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M7.5 15h9" stroke="currentColor" stroke-width="1.8"/>',
 'ro': '<rect x="5" y="3" width="10" height="18" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M15 7h2.5a1.5 1.5 0 0 1 1.5 1.5V12" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M8 8h4M8 12h4M8 16h4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
 'house': '<path d="M3 11l9-7 9 7M5 9.5V20h14V9.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M12 11.5c1.3 1.6 2.3 2.8 2.3 4a2.3 2.3 0 0 1-4.6 0c0-1.2 1-2.4 2.3-4z" fill="currentColor"/>',
 'sun': '<circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 2.5v2.3M12 19.2v2.3M2.5 12h2.3M19.2 12h2.3M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
 'heat': '<path d="M12 21c-3.6 0-6.5-2.6-6.5-6.2 0-3.4 2.7-5.4 3.9-8.3.3 1.8 1.4 3 2.6 3.6-.2-2.6.9-5 3-6.6.1 3.2 3.5 5.6 3.5 10.6C18.5 18.2 15.6 21 12 21z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M12 18a2.4 2.4 0 0 1-2.4-2.4c0-1.6 1.4-2.4 2.4-4 1 1.6 2.4 2.4 2.4 4A2.4 2.4 0 0 1 12 18z" fill="currentColor"/>',
 'care': '<path d="M14.5 4.5a4 4 0 0 0-5.3 5.3L3.5 15.5a2 2 0 0 0 2.8 2.8l5.7-5.7a4 4 0 0 0 5.3-5.3l-2.5 2.5-2.4-.4-.4-2.4z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
 'menu': '<path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 'shield': '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M8.5 12l2.5 2.5 4.5-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
 'tag': '<path d="M3 12V4a1 1 0 0 1 1-1h8l9 9-9 9z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="7.5" cy="7.5" r="1.5" fill="currentColor"/>',
 'pin': '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/>',
 'list': '<path d="M9 6h11M9 12h11M9 18h11" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><path d="M4 6h.01M4 12h.01M4 18h.01" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>',
 'filter': '<rect x="7" y="3" width="10" height="18" rx="3" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M7 8h10M7 16h10" stroke="currentColor" stroke-width="1.8"/>',
}
def ic(name, cls='ic'):
    filled = name in ('drop', 'line', 'phone')
    fill = 'currentColor' if filled else 'none'
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="{fill}" aria-hidden="true">{ICONS[name]}</svg>'

def logo():
    return '<img class="logo-mark" src="/assets/img/logo-mark-v1.png" width="40" height="40" alt="">'

# ---------- layout ----------
NAV = [
    ('/services/', '服務項目'),
    ('/products/', '品牌商品'),
    ('/filters/', '濾心專區'),
    ('/knowledge/', '水質知識'),
    ('/about.html', '關於我們'),
    ('/faq.html', '常見問題'),
]

def header(active):
    cur = ' aria-current="page"'
    links = ''.join(
        f'<a href="{h}"{cur if active == h else ""}>{t}</a>' for h, t in NAV)
    return f'''<header class="site-header">
  <div class="wrap header-inner">
    <a class="logo" href="/" aria-label="{e(SITE["short"])} 首頁">{logo()}<span><b>{e(SITE["short"])}</b><small>{e(SITE["en"])}</small></span></a>
    <nav class="main-nav" id="main-nav" aria-label="主選單">{links}<a class="nav-finder" href="/finder.html">3 步驟找方案</a></nav>
    <div class="header-actions">
      {f'<a class="header-tel" href="tel:{tel(C["mobile"])}" aria-label="撥打電話 {e(C["mobile"])}">{ic("phone")}<span>{e(C["mobile"])}</span></a>' if C.get('mobile') else ''}
      <a class="btn btn-line btn-sm" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 預約諮詢</span></a>
      <button class="nav-toggle" type="button" aria-controls="main-nav" aria-expanded="false" aria-label="開啟選單">{ic("menu")}</button>
    </div>
  </div>
</header>'''

def footer(bar=None):
    """bar：商品頁傳 {'copy': 詢問文字}，手機底欄改為 LINE／電話兩格（約六成／四成），不放「找方案」。"""
    cats = ''.join(f'<li><a href="{cat_url(c["key"])}">{e(c["name"])}</a></li>' for c in SITE['categories'])
    svcs = ''.join(f'<li><a href="/services/{s["slug"]}.html">{e(s["name"])}</a></li>' for s in SERVICES)
    rows = []
    if C.get('mobile'): rows.append(f'<li>{ic("phone")}<span>手機：<a href="tel:{tel(C["mobile"])}">{e(C["mobile"])}</a></span></li>')
    if C.get('phone'): rows.append(f'<li>{ic("phone")}<span>電話：<a href="tel:{tel(C["phone"])}">{e(C["phone"])}</a></span></li>')
    if C.get('lineId'): rows.append(f'<li>{ic("line")}LINE ID：{e(C["lineId"])}</li>')
    if C.get('address'): rows.append(f'<li>{ic("pin")}{e(C["address"])}</li>')
    if C.get('hours'): rows.append(f'<li>{ic("list")}{e(C["hours"])}</li>')
    if C.get('taxId'): rows.append(f'<li>{ic("list")}統一編號：{e(C["taxId"])}</li>')
    # 全站聯絡頁入口（contact.html 原本只有無 LINE 連結時才被連到）；放在聯絡資訊欄末，不新增按鈕、不擠手機列
    rows.append(f'<li>{ic("arrow")}<a href="/contact.html">聯絡我們・預約實地勘查說明</a></li>')
    tno = C.get('mobile') or C.get('phone')
    mb_tel = (f'<a href="tel:{tel(tno)}">{ic("phone")}撥打電話</a>' if tno
              else f'<a href="/contact.html">{ic("list")}聯絡我們</a>')
    if bar is not None:
        ca = f' data-copy-text="{e(bar["copy"])}"' if bar.get('copy') else ''
        mobile_bar = (f'<nav class="mobile-bar is-pd" aria-label="快速聯絡">\n'
                      f'  <a class="mb-line" href="{e(line_href())}" data-line{ca}>{ic("line")}LINE 預約諮詢</a>\n'
                      f'  {mb_tel}\n</nav>')
    else:
        mobile_bar = (f'<nav class="mobile-bar" aria-label="快速聯絡">\n'
                      f'  <a class="mb-line" href="{e(line_href())}" data-line>{ic("line")}LINE 預約諮詢</a>\n'
                      f'  <a href="/finder.html">{ic("list")}找方案</a>\n'
                      f'  {mb_tel}\n</nav>')
    year = datetime.date.today().year
    return f'''<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="logo logo-light" href="/">{logo()}<span><b>{e(SITE["name"])}</b><small>{e(SITE["en"])}</small></span></a>
      <p class="slogan">{e(SITE.get("slogan",""))}</p><p>{e(SITE["description"])}</p>
      <a class="btn btn-line" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 預約諮詢</span></a>
    </div>
    <div><h2>服務項目</h2><ul>{svcs}</ul></div>
    <div><h2>產品分類</h2><ul>{cats}</ul></div>
    <div><h2>聯絡資訊</h2><ul class="contact-list">{"".join(rows)}</ul></div>
  </div>
  <div class="wrap footer-bottom"><span>© {year} {e(SITE["name"])}</span><span>產品規格依各品牌公開資料整理，實際以品牌公開資料為準。</span>
    <p class="footer-note">本站為{e(SITE["name"])}的商品展示與安裝服務網站，非各品牌官方網站；商品名稱與商標屬各品牌所有。</p></div>
</footer>
{mobile_bar}'''

def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'

BUSINESS_ID = DOMAIN + '/#business'
BUSINESS_PAGES = ('/', '/contact.html')  # 輸出完整 LocalBusiness 的頁面（同一份資料）

def area_served():
    return [{"@type": "City", "name": x} for x in SITE.get('areas', [])]

def business_ref():
    """其他節點（Service.provider、Offer.seller）引用同一個 LocalBusiness。"""
    return {"@type": "LocalBusiness", "@id": BUSINESS_ID, "name": SITE['name'], "url": DOMAIN + '/'}

def postal_address():
    """地址拆欄：site.json contact.addressParts（street/locality/region/country）；沒有拆欄資料時整串放 streetAddress。
    不編郵遞區號：addressParts 有 postalCode 才輸出。"""
    ap = C.get('addressParts') or {}
    if not (ap or C.get('address')): return None
    o = {"@type": "PostalAddress", "streetAddress": ap.get('street') or C.get('address')}
    for k, f in (('locality', 'addressLocality'), ('region', 'addressRegion'), ('postalCode', 'postalCode')):
        if ap.get(k): o[f] = ap[k]
    o['addressCountry'] = ap.get('country') or 'TW'
    return o

def business_ld():
    o = {"@context": "https://schema.org", "@type": "LocalBusiness", "@id": BUSINESS_ID, "name": SITE['name'],
         "url": DOMAIN + '/', "description": SITE['description'], "areaServed": area_served()}
    if C.get('mobile') or C.get('phone'): o['telephone'] = C.get('mobile') or C.get('phone')
    addr = postal_address()
    if addr: o['address'] = addr
    if SITE.get('slogan'): o['slogan'] = SITE['slogan']
    if C.get('taxId'): o['taxID'] = C['taxId']
    o['logo'] = DOMAIN + '/assets/img/logo.png'; o['image'] = DOMAIN + '/assets/img/logo.png'
    if C.get('openingHours'): o['openingHours'] = C['openingHours']
    return o

def crumbs_html(items):
    if not items: return ''
    lis = ''.join(f'<li><a href="{h}">{e(t)}</a></li>' if h else f'<li aria-current="page">{e(t)}</li>' for h, t in items)
    return f'<nav class="crumbs wrap" aria-label="麵包屑"><ol>{lis}</ol></nav>'

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": t, **({"item": DOMAIN + h} if h else {})}
        for i, (h, t) in enumerate(items)]}

SHORT_DESC = []  # description 太短的頁面（build 結束時列出提醒，不再自動補共用尾句）

def og_file(name):
    """每頁專屬分享圖 assets/img/<name>（由 tools/make_og.py 產生）；檔案不存在時回傳 None，改用預設 OG 圖。"""
    rel = f'assets/img/{name}'
    return rel if os.path.exists(os.path.join(ROOT, rel)) else None

def page(path, title, desc, body, active='', crumbs=None, ld=None, og_image=None, full_title=False, noindex=False, og_type='website', og_alt=None, lastmod=None, bar=None):
    """lastmod：只有確實知道內容更新日的頁面（知識文章）才傳入；其他頁 sitemap 省略 lastmod，不用 build 日期充數。"""
    t = title if full_title else f'{title}｜{SITE["short"]}・台南淨水工程'
    desc = desc.strip()
    if len(desc) < 60 and not noindex: SHORT_DESC.append((path, len(desc)))
    if not og_image: og_alt = None
    og_image = og_image or DEFAULT_OG
    lds = [business_ld()] if path in BUSINESS_PAGES else []
    if crumbs: lds.append(crumbs_ld([('/', '首頁')] + crumbs))
    if ld: lds += ld if isinstance(ld, list) else [ld]
    canonical = DOMAIN + path
    ogimg = DOMAIN + '/' + og_image.lstrip('/') if og_image else ''
    og_wh = img_size(og_image) if og_image else None
    og_extra = (f'\n  <meta property="og:image:width" content="{og_wh[0]}">\n  <meta property="og:image:height" content="{og_wh[1]}">' if og_wh else '')
    og_extra += f'\n  <meta property="og:image:alt" content="{e(og_alt or t)}">' if ogimg else ''
    # lineOa：只有官方帳號（@ID）才能用 oaMessage 預填訊息；個人 lineId 不可用來預填（會連到錯的帳號）
    site_js = json.dumps({"lineId": C.get('lineId', ''), "lineOa": C.get('lineOa', ''), "lineUrl": C.get('lineUrl', ''), "version": V}, ensure_ascii=False)
    doc = f'''<!doctype html>
<html lang="zh-Hant-TW">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
  <meta http-equiv="Pragma" content="no-cache">
  <meta http-equiv="Expires" content="0">
  <title>{e(t)}</title>
  {'<meta name="robots" content="noindex, nofollow">' if (noindex or not SITE.get('indexable')) else ''}
  <meta name="description" content="{e(desc)}">
  {'' if noindex else f'<link rel="canonical" href="{e(canonical)}">'}
  <meta property="og:type" content="{og_type}">
  <meta property="og:locale" content="zh_TW">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:site_name" content="{e(SITE["name"])}">
  <meta property="og:title" content="{e(t)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{e(canonical)}">
  {f'<meta property="og:image" content="{e(ogimg)}">{og_extra}' if ogimg else ''}
  <meta name="theme-color" content="#0a4fb4">
  <link rel="icon" href="{a("assets/img/favicon-32.png")}" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="{a("assets/img/favicon-180.png")}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700;900&display=swap" rel="stylesheet" media="print" onload="this.media='all'">
  <noscript><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700;900&display=swap" rel="stylesheet"></noscript>
  <link rel="stylesheet" href="{a("assets/css/site.css")}">
  <script>window.SITE={site_js};
  (function(){{var cur=window.SITE.version;fetch('/version.json?t='+Date.now(),{{cache:'no-store'}}).then(function(r){{return r.ok?r.json():null}}).then(function(d){{if(!d||!d.version||d.version===cur)return;var k='hd-reload-'+d.version;try{{if(sessionStorage.getItem(k))return;sessionStorage.setItem(k,'1')}}catch(x){{}}var u=new URL(location.href);u.searchParams.set('v',d.version);location.replace(u.toString())}}).catch(function(){{}})}})();</script>
  {"".join(jsonld(x) for x in lds)}
</head>
<body>
<a class="skip" href="#main">跳到主要內容</a>
<div class="site-version" title="網站版本">v{e(V)}</div>
{header(active)}
{crumbs_html([('/', '首頁')] + crumbs if crumbs else None)}
<main id="main">
{body}
</main>
{footer(bar)}
<script src="{a("assets/js/site.js")}" defer></script>
</body>
</html>
'''
    out = path.lstrip('/')
    if path.endswith('/'): out += 'index.html'
    if out in OUTPUT: raise ValueError(f'頁面路徑重複：{path}')
    OUTPUT[out] = doc
    if path != '/404.html':
        OUT_PAGES.append((path, lastmod))

# ---------- components ----------
_SIZES = {}
def img_size(rel):
    """(width, height) of a local JPEG/PNG/WebP, read from the file header."""
    if rel in _SIZES: return _SIZES[rel]
    wh = None
    try:
        with open(os.path.join(ROOT, rel.lstrip('/')), 'rb') as f:
            d = f.read(2)
            if d == b'RI':
                f.seek(0); h = f.read(30)
                if h[8:12] == b'WEBP':
                    kind = h[12:16]
                    if kind == b'VP8 ':
                        wh = (int.from_bytes(h[26:28], 'little') & 0x3FFF, int.from_bytes(h[28:30], 'little') & 0x3FFF)
                    elif kind == b'VP8L':
                        b = h[21:25]
                        wh = (1 + (b[0] | (b[1] & 0x3F) << 8), 1 + ((b[1] >> 6) | b[2] << 2 | (b[3] & 0x0F) << 10))
                    elif kind == b'VP8X':
                        wh = (1 + int.from_bytes(h[24:27], 'little'), 1 + int.from_bytes(h[27:30], 'little'))
            elif d == b'\xff\xd8':
                while True:
                    m = f.read(2)
                    if len(m) < 2 or m[0] != 0xFF: break
                    ln = int.from_bytes(f.read(2), 'big')
                    if m[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        f.read(1); h = int.from_bytes(f.read(2), 'big'); w = int.from_bytes(f.read(2), 'big'); wh = (w, h); break
                    f.seek(ln - 2, 1)
            elif d == b'\x89P':
                f.seek(16); wh = (int.from_bytes(f.read(4), 'big'), int.from_bytes(f.read(4), 'big'))
    except OSError:
        pass
    _SIZES[rel] = wh
    return wh

def img_html(src, alt, cls='', lazy=True, priority=False):
    if not src:
        return f'<div class="ph {cls}" role="img" aria-label="{e(alt)}">{ic("filter", "ph-ic")}<span>圖片準備中</span></div>'
    thumb = src.replace('assets/catalog/', 'assets/catalog/thumb/', 1)
    use = thumb if os.path.exists(os.path.join(ROOT, thumb.lstrip('/'))) else src
    lz = ' loading="lazy"' if lazy else ''
    fp = ' fetchpriority="high"' if priority else ''
    wh = img_size(use)
    dim = f' width="{wh[0]}" height="{wh[1]}"' if wh else ''
    return f'<img class="{cls}" src="{a(use)}" alt="{e(alt)}"{dim}{lz}{fp} decoding="async">'

def banner_html(src, alt, cls='', ai=False):
    """寬版圓角情境橫幅（lazy），樣式見 site.css .banner；cls 可加 is-wide 等修飾類別；ai=True 加情境示意角標"""
    extra = f' {cls}' if cls else ''
    tag = '<span class="ai-tag" aria-hidden="true">情境示意</span>' if ai else ''
    return f'<figure class="banner{extra}">{img_html(src, alt, "banner-img")}{tag}</figure>'

def eyebrow(zh, en=''):
    """區塊小標：中文 + 選填英文（data-en，由 CSS ::before 顯示）；zh 需已跳脫"""
    de = f' data-en="{e(en)}"' if en else ''
    return f'<span class="eyebrow"{de}>{zh}</span>'

def product_card(p):
    c = CATS[p['cat']]
    return f'''<article class="p-card" data-cat="{p["cat"]}" data-brand="{p["brand"]}">
  <a href="/products/{p["id"]}.html" class="p-link">
    <div class="p-photo">{img_html(p["image"], p["name"] + " 產品照片")}</div>
    <div class="p-body">
      <span class="p-cat">{e(cat_label(p))}</span>
      <div class="p-meta"><span>{e(BRANDS[p["brand"]]["name"])}</span><span>{e(p["model"])}</span></div>
      <h3>{e(p["name"]).replace("-", chr(0x2011)).replace("直出", "直" + chr(0x2060) + "出")}</h3>
      <p>{e(p["summary"])}</p>
      <div class="p-foot">{price_html(p)}<span class="more">{ic("arrow")}</span></div>
    </div>
  </a>
</article>'''

def ai_tag(s, hidden=False):
    """服務主圖／卡片圖是 AI 生成或編輯的情境圖，一律加「情境示意」角標。
    只用在 image/heroImage；beforeAfter 與 photos（真實施工照片）不經過這裡、不會加標。
    若日後換成真實照片，可在 services.json 該服務加 "imageReal": true 取消角標。"""
    if s.get('imageReal'): return ''
    ah = ' aria-hidden="true"' if hidden else ''
    return f'<span class="ai-tag"{ah}>情境示意</span>'

def service_card(s, ph=False):
    # 選填 image（3:2 情境示意圖，docs/visual-redesign-spec.md §8）；沒有圖時維持圖示卡，markup 不變。
    # ph=True（首頁用）：還沒有圖時放純裝飾的 3:2 佔位區（aria-hidden，不放任何照片）
    if s.get('image'):
        media = f'<span class="s-media">{img_html(s["image"], s.get("imageAlt") or "")}{ai_tag(s, hidden=True)}</span>'
    elif ph:
        media = f'<span class="s-media is-ph" aria-hidden="true">{ic(s["icon"])}</span>'
    else:
        media = ''
    return f'''<a class="s-card{" has-img" if media else ""}" href="/services/{s["slug"]}.html">{media}
  <span class="s-ic">{ic(s["icon"])}</span>
  <h3>{e(s["name"])}</h3>
  <p>{e(s["lead"])}</p>
  <span class="s-more">了解流程與預約勘查 {ic("arrow")}</span>
</a>'''

def cta_band(title='不確定該選哪一種？先加 LINE 問問看', text='加 LINE 預約現場實地勘查，師傅到府確認管路、空間與水質後，再給你合適的方案與報價。', finder=True):
    # 頁尾 CTA 三欄：標題說明｜3 個小步驟｜QR＋LINE 按鈕＋電話（spec §4.11；手機隱藏 QR）
    qr = (f'<figure class="cta-qr"><img src="/assets/img/line-qr.jpg" width="160" height="160" loading="lazy" alt="{e(SITE["short"])} LINE 好友 QR Code">'
          '<figcaption>手機 LINE 掃描<br>加好友諮詢</figcaption></figure>') if (C.get('lineUrl') or C.get('lineId')) else ''
    tno = C.get('mobile') or C.get('phone')
    phone = f'<a class="cta-tel" href="tel:{tel(tno)}">{ic("phone")}<span>{e(tno)}</span></a>' if tno else ''
    # finder=False：finder 頁本身不再顯示「3 步驟找方案」連結
    finder_link = f'<a class="cta-finder" href="/finder.html">3 步驟找方案 {ic("arrow")}</a>' if finder else ''
    steps = ''.join(f'<li><span class="cs-ic">{ic(i)}</span><span>{t}</span></li>' for i, t in (('line', '加 LINE'), ('list', '傳需求'), ('house', '預約勘查')))
    return f'''<section class="cta-band"><div class="wrap cta-inner">
  <div class="cta-copy"><h2>{e(title)}</h2><p>{e(text)}</p></div>
  <ol class="cta-steps">{steps}</ol>
  <div class="cta-act">{qr}<div class="cta-actions"><a class="btn btn-line btn-lg" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 預約諮詢</span></a>
  {phone}{contact_meta()}{finder_link}</div></div>
</div></section>'''

def faq_html(items):
    return '<div class="faq-list">' + ''.join(
        f'<details class="faq"><summary>{e(f["q"])}</summary><div><p>{e(f["a"])}</p>'
        + (f'<p class="src">資料來源：<a href="{e(f["source"])}" target="_blank" rel="noopener">台灣自來水公司</a></p>' if f.get('source') else '')
        + '</div></details>' for f in items) + '</div>'

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f['q'], "acceptedAnswer": {"@type": "Answer", "text": f['a']}} for f in items]}

QUIZ = '''<div class="quiz" data-quiz>
  <ol class="quiz-steps" aria-hidden="true"><li class="on">住宅型態</li><li>最在意</li><li>預算</li></ol>
  <form class="quiz-form" novalidate>
    <fieldset class="q-step on" data-step="1"><legend>1. 您住在哪一種房子？</legend>
      <div class="q-opts">
        <label><input type="radio" name="home" value="apt"><span><b>公寓／大樓</b><small>單戶、共用水塔</small></span></label>
        <label><input type="radio" name="home" value="house"><span><b>透天／獨棟</b><small>自家水塔、多樓層</small></span></label>
      </div></fieldset>
    <fieldset class="q-step" data-step="2"><legend>2. 您最在意哪一件事？</legend>
      <div class="q-opts">
        <label><input type="radio" name="need" value="drink"><span><b>想直接生飲</b><small>廚房喝水、煮飯泡茶</small></span></label>
        <label><input type="radio" name="need" value="scale"><span><b>水垢、洗澡用水</b><small>熱水器、衛浴水垢</small></span></label>
        <label><input type="radio" name="need" value="tank"><span><b>水塔、水管髒污</b><small>黃水、沉積物、異味</small></span></label>
        <label><input type="radio" name="need" value="all"><span><b>全屋一次規劃</b><small>喝的、用的都要顧</small></span></label>
      </div></fieldset>
    <fieldset class="q-step" data-step="3"><legend>3. 預算大概是？</legend>
      <div class="q-opts">
        <label><input type="radio" name="budget" value="low"><span><b>2 萬以內</b></span></label>
        <label><input type="radio" name="budget" value="mid"><span><b>2～6 萬</b></span></label>
        <label><input type="radio" name="budget" value="high"><span><b>6 萬以上</b></span></label>
        <label><input type="radio" name="budget" value="unsure"><span><b>還不確定</b></span></label>
      </div></fieldset>
    <div class="q-nav"><button type="button" class="btn btn-ghost" data-prev hidden>上一步</button><button type="button" class="btn btn-primary" data-next hidden>下一步</button><span class="q-hint">點選答案即可進入下一步</span></div>
  </form>
  <div class="q-result" hidden aria-live="polite"></div>
</div>'''

# ---------- pages ----------
HERO_TILES = [
    ('ro', 'brita-mypure-gr-1000', '喝的水', '廚房生飲，過濾精度最高'),
    ('softener', 'aquaclio-eva-350r', '防水垢', '降低硬度，減少熱水器與衛浴水垢', 'assets/img/hero-softener.jpg'),
    ('whole', 'everpoll-fh-301', '全屋過濾', '總進水端攔截泥沙、鐵鏽與餘氯', 'assets/img/hero-whole.jpg'),
]

HERO_SVC = [('tank-cleaning', '水塔清洗', '定期清洗，減少沉積物'),
            ('pipe-cleaning', '管路清洗', '清除管壁鏽垢與沉積'),
            ('solar-heater-cleaning', '太陽能清洗', '清洗集熱板與儲水桶')]

def hero_entries():
    """Hero 圖下方的入口列：3 個分類＋3 個清洗服務（保留原 HERO_TILES 與清洗服務的 6 個連結）。"""
    out = ''
    for cat, pid, tag, desc, *img in HERO_TILES:
        p = PBY.get(pid) or next((x for x in PRODUCTS if x['cat'] == cat), None)
        if not p:
            continue
        c = CATS[cat]
        n = sum(1 for x in PRODUCTS if x['cat'] == cat)
        src = c.get('image') or (img[0] if img else p['image'])
        out += (f'<a class="he he-cat" href="{cat_url(cat)}"><span class="he-img">{img_html(src, "", lazy=False)}</span>'
                f'<span class="he-txt"><b>{e(c["short"])}</b><small>{e(desc)}</small><span class="he-more">看 {n} 款 {ic("arrow")}</span></span></a>')
    svc_by_slug = {s['slug']: s for s in SERVICES}
    for slug, t, d in HERO_SVC:
        s = svc_by_slug.get(slug) or {}
        src = s.get('image')
        thumb = (f'<span class="he-img he-img-cover">{img_html(src, s.get("name") or t, lazy=False)}</span>'
                 if src else f'<span class="he-ic">{ic("house")}</span>')
        out += (f'<a class="he he-svc" href="/services/{slug}.html">{thumb}'
                f'<span class="he-txt"><b>{t}</b><small>{d}</small><span class="he-more">了解流程 {ic("arrow")}</span></span></a>')
    return out

def hero_visual():
    """Hero 右側大圖。data/site.json 有 heroImage 才輸出圖片（手機可另給 heroImageMobile 4:3）；
    還沒有情境圖時用純裝飾的用水路徑圖示佔位（aria-hidden，不放任何照片）。"""
    src = SITE.get('heroImage')
    if src:
        wh = img_size(src)
        dim = f' width="{wh[0]}" height="{wh[1]}"' if wh else ''
        mob = SITE.get('heroImageMobile')
        mwh = img_size(mob) if mob else None
        mdim = f' width="{mwh[0]}" height="{mwh[1]}"' if mwh else ''
        source = f'<source media="(max-width: 640px)" srcset="{a(mob)}"{mdim}>' if mob else ''
        return (f'<div class="hero-visual"><picture>{source}<img src="{a(src)}" alt="{e(SITE.get("heroAlt") or "")}"{dim} fetchpriority="high" decoding="async"></picture></div>')
    steps = [('tank', '水塔'), ('pipe', '管路'), ('house', '全戶過濾'), ('shield', '全戶軟水'), ('ro', '廚房飲水')]
    chain = ''.join(f'<li><span>{ic(i)}</span><b>{t}</b></li>' for i, t in steps)
    return f'<div class="hero-visual is-ph" aria-hidden="true"><ol class="hv-chain">{chain}</ol></div>'

PROCESS = [('LINE 預約諮詢', '告訴我們區域與需求，約好到府時間'), ('現場實地勘查', '到府確認管路、空間、電源與水質'),
           ('方案與報價', '依現場狀況建議方案，報價後再施工'), ('完工說明', '說明使用與保養方式'), ('到期提醒', 'LINE 提醒濾心更換與水塔清洗')]

def process_items():
    """服務流程 5 步驟（首頁與關於我們共用，spec §4.7）。"""
    return ''.join(f'<li><span class="no">{i+1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>' for i, (t, d) in enumerate(PROCESS))

TRUST_GROUPS = [('cases', '施工實績'), ('reviews', '客戶評價'), ('certifications', '證照與認證')]

def trust_item(x):
    """單筆實績／評價／證照：字串，或 {title|name, text|desc, source?}；沒有任何文字就回傳空字串（不輸出空卡）。"""
    if isinstance(x, str):
        t, d, src = '', x.strip(), ''
    elif isinstance(x, dict):
        t = str(x.get('title') or x.get('name') or '').strip()
        d = str(x.get('text') or x.get('desc') or '').strip()
        src = str(x.get('source') or '').strip()
    else:
        return ''
    if not (t or d): return ''
    link = f' <a href="{e(src)}" target="_blank" rel="noopener">來源</a>' if src.startswith(('http://', 'https://')) else ''
    return f'<li>{f"<b>{e(t)}</b>" if t else ""}{f"<p>{e(d)}</p>" if d else ""}{link}</li>'

def trust_section():
    """首頁實績與評價：只放 site.json 真實提供的 cases/reviews/certifications（不可捏造）。
    陣列為空、欄位不存在或項目沒有文字時，不輸出該組；三組都沒有內容就整段不輸出（不留空標題）。"""
    groups = ''
    for key, label in TRUST_GROUPS:
        lis = ''.join(trust_item(x) for x in (SITE.get(key) or []))
        if lis: groups += f'<div class="trust-group"><h3>{label}</h3><ul>{lis}</ul></div>'
    if not groups: return ''
    return f'<section class="sec"><div class="wrap"><div class="sec-head">{eyebrow("實績與評價", "REVIEWS")}<h2>實績與客戶回饋</h2></div>{groups}</div></section>'

def build_home():
    feat = [PBY[i] for i in SITE['featured'] if i in PBY]
    def cat_media(c):
        # 選填 image（4:3 分類代表商品圖，spec §8）；沒有圖就維持原本的圖示
        if c.get('image'):
            return f'<span class="cat-img">{img_html(c["image"], c["name"] + " 代表商品")}</span>'
        return f'<span class="cat-ic">{ic({"ro":"ro","combo":"drop","drink":"heat","whole":"house","softener":"shield","filter":"filter"}[c["key"]])}</span>'
    cats = ''.join(f'''<a class="cat-card{" has-img" if c.get("image") else ""}" href="{cat_url(c["key"])}">{cat_media(c)}
      <div class="cat-body"><h3>{e(c["name"])}</h3><p>{e(c["desc"])}</p><span class="count">{sum(1 for p in PRODUCTS if p["cat"]==c["key"])} {"項" if c["key"] == "filter" else "款"}</span></div></a>''' for c in SITE['categories'])
    path_nodes = [
        ('tank', '水塔', '全家用水的第一站。至少每半年清洗一次，避免沉積物流進管路。', '/services/tank-cleaning.html', '水塔清洗'),
        ('pipe', '管路', '管壁的鏽垢與生物膜會讓水色混濁、出水變小。', '/services/pipe-cleaning.html', '管路清洗'),
        ('house', '全戶過濾', '總進水端攔截泥沙、鐵鏽與餘氯，保護全屋設備。', cat_url('whole'), '全戶淨水'),
        ('shield', '全戶軟水', '降低鈣鎂硬度，減少熱水器與衛浴水垢。', cat_url('softener'), '全戶軟水'),
        ('ro', '廚房飲水', '直輸 RO 處理喝的水，再搭配廚下加熱器，熱水即開即用。', cat_url('ro'), '直輸 RO'),
    ]
    nodes = ''.join(f'''<li><button type="button" class="flow-node{" on" if i==0 else ""}" data-flow="{i}" aria-pressed="{"true" if i==0 else "false"}"><span class="fn-ic">{ic(n[0])}</span><b>{e(n[1])}</b></button>
      <template>{ic(n[0], "ic big")}<div><h3>{e(n[1])}</h3><p>{e(n[2])}</p><a href="{n[3]}">看{e(n[4])} {ic("arrow")}</a></div></template></li>''' for i, n in enumerate(path_nodes))
    pains = [
        ('shield', '水垢清不完', '熱水器、蓮蓬頭、玻璃門一層白垢', '/services/whole-house.html'),
        ('drop', '水有味道', '漂白水味、霉味，喝起來不放心', cat_url('ro')),
        ('tank', '水塔多年沒洗', '偶爾出現黃水或細小沉積物', '/services/tank-cleaning.html'),
        ('list', '不知道怎麼選', 'RO、加熱器、全戶、軟水一堆名詞', '/finder.html'),
    ]
    pains_html = ''.join(f'<a class="pain" href="{h}">{ic(i)}<div><h3>{e(t)}</h3><p>{e(d)}</p></div>{ic("arrow", "ic go")}</a>' for i, t, d, h in pains)
    why = [
        ('tag', '官方售價公開', '設備售價含標準安裝（價格依原廠官方通路公告）；清洗服務與現場加項依現場狀況透明報價，確認後才施工。'),
        ('list', '多品牌比較', '、'.join(b['name'].split(' ')[0] for b in SITE['brands']) + '，依需求挑選，不綁單一品牌。'),
        ('check', '施工流程公開', '每項服務都列出完整步驟，施工前先說清楚做什麼、要多久。'),
        ('care', '到期主動提醒', '濾心更換、水塔清洗時間到了，用 LINE 提醒你，不用自己記。'),
    ]
    why_html = ''.join(f'<div class="why">{ic(i)}<h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, t, d in why)
    # 信任區塊左欄照片：只用真實照片（site.json aboutImage），沒有就不放圖（spec §4.9、§7.1）
    about_img = ''  # 信任區改放下方蓄水池清洗實拍組，aboutImage 只用於關於頁，避免同圖重複
    brand_names = ''.join(f'<a href="/brands/{b["slug"]}.html">{e(b["name"])}</a>' for b in SITE['brands'] if brand_items(b))
    finder_steps = ''.join(f'<li><span>{ic(i)}</span>{t}</li>' for i, t in (('house', '住宅型態'), ('drop', '最在意'), ('tag', '預算')))
    proc_html = process_items()
    trust = trust_section()
    # 施工實績牆（負責人提供的實際安裝照）：由「為什麼選擇」區塊底部前移為獨立區塊，緊接服務項目與詢問按鈕之後
    WALL = [
        ('廚下淨水', 'wall-kitchen-ro-tank-v1.webp', '廚下淨水安裝實景，RO 主機、儲水桶、加熱器與檯面雙龍頭完整入鏡'),
        ('全戶軟水', 'wall-aquaclio-clack-black-v1.webp', '黑色全戶軟水機安裝實景'),
        ('全戶軟水', 'wall-aquaclio-white-bigblue-v1.webp', '白色全戶軟水機與藍色大胖全戶過濾安裝實景'),
        ('廚下淨熱', 'wall-aq928-v1.webp', '廚下淨熱一體機安裝實景，主機與龍頭完整入鏡'),
        ('廚下淨水', 'wall-kitchen-brita-rewatt-v1.webp', '廚下淨水雙機安裝實景，主機與檯面龍頭完整入鏡'),
        ('廚下淨水', 'wall-kitchen-ro-v1.webp', '廚下淨水設備安裝實景'),
        ('不鏽鋼全戶', 'wall-stainless-roof-v1.webp', '不鏽鋼全戶過濾安裝實景'),
        ('加壓供水', 'wall-booster-pump-v1.webp', '加壓馬達與供水設備安裝實景'),
        ('全戶軟水', 'wall-softener-yard-v1.webp', '全戶軟水安裝實景'),
        ('全戶過濾', 'wall-bigblue-sunset-v1.webp', '屋頂大胖全戶過濾與加壓馬達安裝實景'),
        ('前置過濾', 'wall-prefilter-gauge-v1.webp', '黑色前置過濾器、壓力表與配管安裝實景'),
        ('全戶軟水', 'wall-softener-brick-v1.webp', '全戶軟水機安裝實景'),
    ]
    wall_html = '<div class="wall">' + ''.join(
        f'<div class="ba-item"><span class="ba-tag">{e(t)}</span>{img_html("assets/img/" + f, alt)}</div>' for t, f, alt in WALL) + '</div>'
    body = f'''
<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <span class="eyebrow">{e(SITE.get("tagline") or "台南淨水工程")}</span>
      <h1>從水塔到水龍頭，<br><span class="hl">全家用水一次顧好</span></h1>
      <p class="lead">台南淨水工程：直輸 RO、全戶淨水與軟水安裝，水塔清洗、自來水管路清洗與定期保養。先了解你家的水，再推薦真正需要的方案。</p>
      <div class="hero-cta">
        <a class="btn btn-line btn-lg" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 預約諮詢</span></a>
        <a class="btn btn-ghost btn-lg" href="#finder">3 步驟找出適合方案 {ic("arrow")}</a>
      </div>
      <ul class="hero-points"><li>{ic("check")}官方售價公開</li><li>{ic("check")}{len(SITE["brands"])} 大品牌比較</li><li>{ic("check")}專業設計安裝</li></ul>
    </div>
    {hero_visual()}
    <nav class="hero-entry" aria-label="快速入口">{hero_entries()}</nav>
  </div>
</section>

<section class="sec sec-pains"><div class="wrap">
  <div class="sec-head">{eyebrow("常見困擾", "CONCERNS")}<h2>你家也有這些用水問題嗎？</h2></div>
  {banner_html('assets/img/banner-water-problems-v1.webp', '居家用水常見問題示意')}
  <div class="pains">{pains_html}</div>
</div></section>

<section class="sec sec-flow"><div class="wrap">
  <div class="sec-head">{eyebrow("全屋用水路徑", "WATER PATH")}<h2><span class="phr">水從水塔</span><span class="phr">流到你的杯子，</span><span class="phr">每一段都需要照顧</span></h2><p>點選每個階段，看看可以怎麼改善。</p></div>
  <div class="flow" data-flow-root>
    <ol class="flow-track">{nodes}</ol>
    <div class="flow-detail" aria-live="polite"></div>
  </div>
</div></section>

<section class="sec home-services"><div class="wrap">
  <div class="sec-head row"><div>{eyebrow("服務項目", "SERVICES")}<h2>安裝、清洗、保養一次到位</h2></div><a class="link" href="/services/">所有服務 {ic("arrow")}</a></div>
  <div class="s-grid">{"".join(service_card(s, ph=True) for s in SERVICES)}</div>
  {ask_box('拍下家中設備，傳照片先問問', '先傳照片讓我們了解狀況，現場勘查報價確認才施工', meta=True)}
</div></section>

<section class="sec home-wall"><div class="wrap">
  <div class="sec-head">{eyebrow("施工實績", "PROJECTS")}<h2>施工實績牆</h2><p>鴻達實際安裝與清洗成品，管路整齊、完工如圖。</p></div>
  {wall_html}
</div></section>

<section class="sec sec-tint"><div class="wrap">
  <div class="sec-head row"><div>{eyebrow("產品分類", "CATEGORIES")}<h2>依用途挑選淨水設備</h2></div><a class="link" href="/products/">看全部品牌商品 {ic("arrow")}</a></div>
  <div class="cats">{cats}</div>
</div></section>

<section class="sec home-featured"><div class="wrap">
  <div class="sec-head row"><div>{eyebrow("熱門機型", "PRODUCTS")}<h2>常被詢問的推薦機型</h2></div><a class="link" href="/products/">更多機型 {ic("arrow")}</a></div>
  <div class="p-grid feat">{"".join(product_card(p) for p in feat)}</div>
</div></section>

<section class="sec sec-dark"><div class="wrap">
  <div class="sec-head">{eyebrow("服務流程", "PROCESS")}<h2>從諮詢到完工，每一步都清楚</h2></div>
  <ol class="process timeline">{proc_html}</ol>
  <div class="process-cta"><a class="btn btn-line btn-lg" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 預約諮詢</span></a></div>
</div></section>

<section class="sec sec-finder" id="finder"><div class="wrap finder-wrap">
  <div class="finder-copy">{eyebrow("互動選購", "FINDER")}<h2>3 步驟，找出適合你家的淨水方案</h2><p>回答三個問題，立即看到建議組合；想進一步評估，加入 LINE 好友告訴我們測驗需求，我們幫你預約諮詢。</p>
    <ol class="finder-steps">{finder_steps}</ol></div>
  {QUIZ}
</div></section>

<section class="sec sec-warm"><div class="wrap">
  <div class="sec-head">{eyebrow("為什麼選擇" + e(SITE["short"]), "WHY US")}<h2>把每一分錢花在真正需要的地方</h2></div>
  {banner_html('assets/img/banner-whole-house-v1.webp', '全戶淨水與軟水情境示意', 'is-wide')}
  <div class="trust-grid">
    <div class="trust-about">{about_img}
      <h3>關於{e(SITE["short"])}</h3><p class="trust-slogan">{e(SITE.get("slogan", ""))}</p><p>{e(SITE["description"])}</p>
      <a class="link" href="/about.html">認識我們 {ic("arrow")}</a>
    </div>
    <div class="whys">{why_html}</div>
  </div>
  <div class="trust-brands"><h3>銷售品牌</h3><div class="brand-links">{brand_names}</div></div>
</div></section>
{trust}
<section class="sec home-faq"><div class="wrap narrow">
  <div class="sec-head">{eyebrow("常見問題", "FAQ")}<h2>選購前最常被問的問題</h2></div>
  {faq_html(SITE["faqs"][:5])}
  <p class="center"><a class="link" href="/faq.html">看全部常見問題 {ic("arrow")}</a></p>
</div></section>
{cta_band()}'''
    page('/', f'{SITE["short"]}｜台南淨水器安裝・水塔清洗・水管清洗・軟水設備', SITE['description'], body, active='/',
         ld=[faq_ld(SITE['faqs'][:5])], full_title=True)

def build_products():
    tabs = '<button type="button" class="ctab on" data-f="cat" data-v="">全部<small></small></button>' + ''.join(
        f'<button type="button" class="ctab" data-f="cat" data-v="{c["key"]}" data-name="{e(c["name"])}" data-desc="{e(c["desc"])}" data-url="{cat_url(c["key"])}">{e(c["short"])}<small></small></button>'
        for c in SITE['categories'])
    opts = '<option value="">全部品牌</option>' + ''.join(
        f'<option value="{b["key"]}" data-name="{e(b["name"])}" data-url="/brands/{b["slug"]}.html">{e(b["name"])}</option>' for b in SITE['brands'] if brand_items(b))
    order = {c['key']: i for i, c in enumerate(SITE['categories'])}
    items = sorted(PRODUCTS, key=lambda p: order[p['cat']])
    body = f'''<section class="page-hero"><div class="wrap">
  <span class="eyebrow">品牌商品</span><h1>淨水設備與濾心耗材</h1>
  <p>依用途或品牌篩選。產品頁有完整規格、安裝條件與對應濾心，詢價請加 LINE。</p>
</div></section>
<section class="sec-banner"><div class="wrap">{banner_html('assets/img/banner-products-home-v1.webp', '明亮居家廚房用水情境示意', ai=True)}</div></section>
<section class="sec sec-tight"><div class="wrap" data-catalog>
  <div class="catalog-bar">
    <div class="cat-tabs" role="group" aria-label="依用途篩選">{tabs}</div>
    <div class="toolbar"><p class="result-count" aria-live="polite"></p>
      <label class="brand-sel"><span>品牌</span><select data-f="brand" aria-label="依品牌篩選">{opts}</select></label></div>
  </div>
  <div class="cat-info" hidden><div><b data-ci-title></b><p data-ci-desc></p></div><div class="ci-links"><a class="link" data-ci-cat hidden></a><a class="link" data-ci-brand hidden></a></div></div>
  <h2 class="sr-only">商品列表</h2><div class="p-grid">{"".join(product_card(p) for p in items)}</div>
  <div class="empty" hidden><p>這個分類的產品整理中，歡迎加 LINE 詢問。</p><a class="btn btn-line" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 詢問</span></a></div>
</div></section>
{cta_band()}'''
    n_dev = sum(1 for p in PRODUCTS if p['cat'] != 'filter')
    n_fl = len(PRODUCTS) - n_dev
    page('/products/', '淨水設備型錄：直輸 RO、淨熱一體機、全戶淨水、全戶軟水、廚下加熱器',
         f'淨水設備型錄共 {n_dev} 款設備與 {n_fl} 項濾心耗材：直輸 RO、淨熱一體機、廚下加熱器、全戶淨水、全戶軟水，可依用途或品牌篩選，產品頁有規格、安裝條件與官方售價。',
         body, active='/products/', crumbs=[(None, '品牌商品')])
    for c in SITE['categories']:
        build_category(c)
    for p in PRODUCTS:
        build_product(p)

def gallery_html(p):
    g = [x for x in (p.get('gallery') or []) if os.path.exists(os.path.join(ROOT, x['src']))]
    if not g:
        d = os.path.join(ROOT, 'assets', 'catalog', 'detail', p['id'])
        if os.path.isdir(d):
            files = sorted(f for f in os.listdir(d) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')))
            g = [{'src': f'assets/catalog/detail/{p["id"]}/{f}', 'alt': f'{p["name"]} 產品介紹圖 {i+1}'} for i, f in enumerate(files)]
    p['_gallery'] = g
    if not g:
        return ''
    def srcset(src):
        m = os.path.splitext(src.replace('assets/catalog/detail/', 'assets/catalog/m/detail/', 1))[0] + '.jpg'
        sz = img_size(src)
        if m == src or not sz or not os.path.exists(os.path.join(ROOT, m)):
            return ''
        return f' srcset="{a(m)} 828w, {a(src)} {sz[0]}w" sizes="(max-width: 900px) calc(100vw - 32px), 860px"'
    imgs = ''.join(f'<img src="{a(x["src"])}"{srcset(x["src"])} alt="{e(x.get("alt") or p["name"])}"' + (f' width="{img_size(x["src"])[0]}" height="{img_size(x["src"])[1]}"' if img_size(x["src"]) else '') + ' loading="lazy" decoding="async">' for x in g)
    sys_note = '<p class="note center">以下介紹圖為 mypure GR 整機過濾流程示意，圖中標示為整機雙濾芯配置。</p>' if p['id'] in ('brita-gr600-4-in-1', 'brita-gr600-ro') else ''
    return f'''<section class="pd-gallery" id="intro"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">產品介紹</span><h2>{e(p["name"])}</h2></div>
  {sys_note}
  <div class="gallery-stack">{imgs}</div>
  <p class="note center">產品介紹圖片來源：{e(BRANDS[p["brand"]]["name"])} 原廠資料。</p>
</div></section>'''

def build_product(p):
    gal = gallery_html(p)
    c = CATS[p['cat']]
    b = BRANDS[p['brand']]
    specs = ''.join(f'<tr><th>{e(k)}</th><td>{e(v)}</td></tr>' for k, v in p['specs'])
    points = ''.join(f'<li>{ic("check")}{e(x)}</li>' for x in p['points'])
    install = ''.join(f'<li>{e(x)}</li>' for x in c['install'])
    # 私人 LINE 加好友連結無法預填訊息：點 LINE 按鈕時背景嘗試複製這段文字（site.js），另有「複製機型與詢問文字」按鈕
    copy_txt = f'想詢問：{p["name"]}（型號 {p["model"]}）／需求：'
    ask_label = 'LINE 詢價／預約安裝'
    ask_fl = ask_box('濾心型號、更換時間或年度耗材費用不確定？傳機型問我們。', label=ask_label, copy=copy_txt)
    rel_block = ''
    if p.get('filterInfo'):
        rows = ''.join(f'<tr><td>{e(f["model"])}</td><td>{e(f["interval"])}</td></tr>' for f in p['filterInfo'])
        rel_block = f'''<section class="pd-sec"><h2>{ic("filter")}濾心與更換週期</h2>
  <div class="table-wrap"><table class="tbl"><thead><tr><th>濾心／說明</th><th>建議更換</th></tr></thead><tbody>{rows}</tbody></table></div>
  <p class="note">{'更換週期依水質與用水量評估' if p.get('brand') == 'iSpring' else '更換週期依原廠說明，實際會受水質與用水量影響'}。年度耗材費用可加 LINE 詢問。</p>{ask_fl}</section>'''
    elif p['filters']:
        fl = [PBY[i] for i in p['filters'] if i in PBY]
        rows = ''.join(f'<tr><td><a href="/products/{f["id"]}.html">{e(f["name"])}</a></td><td>{e(f["model"])}</td><td>{e(f.get("interval") or "依原廠指示與用水量")}</td></tr>' for f in fl)
        rel_block = f'''<section class="pd-sec"><h2>{ic("filter")}對應濾心與更換週期</h2>
  <div class="table-wrap"><table class="tbl"><thead><tr><th>濾心</th><th>型號</th><th>建議更換</th></tr></thead><tbody>{rows}</tbody></table></div>
  <p class="note">濾心費用與實際更換時間會依水質與用水量不同，購買前可加 LINE 詢問年度耗材費用。</p>{ask_fl}</section>'''
    elif p['fits']:
        ml = [PBY[i] for i in p['fits'] if i in PBY]
        iv = f'<p class="note">建議更換：{e(p.get("interval") or "依原廠指示")}。實際會受水質與用水量影響。</p>'
        rel_block = f'''<section class="pd-sec"><h2>{ic("ro")}適用機型</h2><ul class="fit-list">''' + ''.join(
            f'<li><a href="/products/{m["id"]}.html">{e(m["name"])}</a></li>' for m in ml) + '</ul>' + iv + ask_box(
            '不確定這支濾心適不適合你家機型？拍下機身型號標籤傳 LINE 確認。', label=ask_label, copy=copy_txt) + '</section>'
    same = [x for x in PRODUCTS if x['cat'] == p['cat'] and x['id'] != p['id']][:4]
    series_block = ''
    if p.get('series'):
        sib = [x for x in PRODUCTS if x.get('series') == p['series']]
        def spec(x, k): return next((v for kk, v in x['specs'] if kk == k), '—').replace('（依品名）', '')
        srows = ''.join(f'<tr{" class=cur" if x["id"] == p["id"] else ""}><td>' + (e(x["model"]) if x["id"] == p["id"] else f'<a href="/products/{x["id"]}.html">{e(x["model"])}</a>')
                        + f'</td><td>{e(spec(x, "樹脂量"))}</td><td>{("NT$" + format(x["price"], ",")) if x.get("price") else "洽詢"}</td></tr>' for x in sib)
        series_block = (f'<section class="pd-sec"><h2>{ic("list")}同系列比較</h2><p>{e(p.get("seriesNote", ""))}</p>'
                        f'<div class="table-wrap"><table class="tbl series-tbl"><thead><tr><th>型號</th><th>樹脂量</th><th>官方售價</th></tr></thead><tbody>{srows}</tbody></table></div></section>')
        same = [x for x in same if x.get('series') != p['series']] or same
    src = f'<p class="note">資料來源：<a href="{e(p["source"])}" target="_blank" rel="noopener">{e(p["sourceText"])}</a>。規格依公開資料整理，實際以原廠與現場評估為準。</p>' if p.get('source') else ''
    svc = next((s for s in SERVICES if s.get('category') == p['cat']), None)
    if p['cat'] == 'whole': svc = next(s for s in SERVICES if s['slug'] == 'whole-house')
    if p['cat'] == 'drink': svc = next(s for s in SERVICES if s['slug'] == 'maintenance')
    if p['cat'] == 'combo': svc = next(s for s in SERVICES if s['slug'] == 'ro-install')
    line_txt = f'您好，我想詢問 {p["name"]}（{p["model"]}）的價格與安裝。'
    tno = tel_no()
    tel_btn = (f'<a class="btn btn-tel btn-lg" href="tel:{tel(tno)}" aria-label="撥打電話 {e(tno)}">{ic("phone")}<span>撥打電話</span></a>' if tno else '')
    svc_link = f'<a class="link pd-svc" href="/services/{svc["slug"]}.html">看安裝服務流程 {ic("arrow")}</a>' if svc else ''
    install_ask = ask_box('安裝條件不確定？拍下預計安裝的位置傳 LINE，先幫你看。', label=ask_label, copy=copy_txt)
    body = f'''<section class="pd wrap">
  <div class="pd-media">{img_html(p["image"], p["name"] + " 產品照片", "pd-img", lazy=False, priority=True)}</div>
  <div class="pd-info">
    <div class="pd-tags"><a class="chip" href="{cat_url(c["key"])}">{e(c["short"])}</a>{f'<a class="chip" href="{cat_url(c["key"])}#sub-{sub_of(p)["key"]}">{e(sub_of(p)["name"])}</a>' if sub_of(p) else ""}<a class="chip chip-soft" href="/brands/{b["slug"]}.html">{e(b["name"])}</a>{f'<span class="chip chip-soft">{e(p["label"])}</span>' if p.get("label") else ""}</div>
    <h1>{title_phr(p["name"])}</h1>
    <p class="pd-model">型號 {e(p["model"])}</p>
    <p class="pd-sum">{e(p["summary"])}</p>
    <div class="pd-price{"" if p.get("price") else " is-ask"}">{price_html(p, big=True)}<p>{e(install_note(p))}</p></div>
    <div class="pd-cta"><a class="btn btn-line btn-lg" href="{e(line_href())}" data-line data-line-text="{e(line_txt)}" data-copy-text="{e(copy_txt)}">{ic("line")}<span>LINE 詢價／預約安裝</span></a>
    {tel_btn}</div>
    <button type="button" class="btn-copy" data-copy-btn data-copy-text="{e(copy_txt)}" hidden>{ic("list")}<span>複製機型與詢問文字</span></button>
    {contact_meta("pd-meta")}
    {svc_link}
    <ul class="pd-points">{points}</ul>
    {'<a class="link pd-more" href="#intro">看完整產品介紹 ' + ic("arrow") + '</a>' if p.get('_gallery') else ''}
  </div>
</section>
{gal}
<div class="wrap pd-body">
  <section class="pd-sec"><h2>{ic("list")}產品規格</h2><div class="table-wrap"><table class="tbl spec"><tbody>{specs}</tbody></table></div>{src}</section>
  <section class="pd-sec"><h2>{ic("house")}安裝前要確認</h2><ul class="install">{install}</ul><p class="note">以上為{e(c["short"])}的一般安裝條件，實際以現場評估為準。</p>{install_ask}</section>
  {series_block}
  {rel_block}
</div>
{f'<section class="sec sec-soft"><div class="wrap"><div class="sec-head"><h2>同類型產品</h2></div><div class="p-grid">' + "".join(product_card(x) for x in same) + '</div></div></section>' if same else ''}
{cta_band('這支濾心適合你的機型嗎？', '拍下機身型號標籤傳到 LINE，我們幫你確認適用機型、更換週期與費用，再約到府更換。') if p['cat'] == 'filter' else cta_band('想知道這台適不適合你家？', '加 LINE 預約現場實地勘查，到府幫你確認空間、電源與管路條件。')}'''
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p['name'], "sku": p['model'], "mpn": p['model'],
          "brand": {"@type": "Brand", "name": b['name']}, "description": p['summary'], "category": c['name']}
    if p['image']: ld['image'] = DOMAIN + '/' + p['image']
    # 有官方通路售價才輸出 offers；無價商品（洽詢）只保留 Product 基本欄位，不編價格／評價。
    # 價格是品牌官方通路售價（設備含標準安裝），用 priceSpecification.priceType=ListPrice 標示，description 寫明出處與安裝說明。
    if p.get('price'):
        ld['offers'] = {"@type": "Offer", "price": p['price'], "priceCurrency": "TWD",
                        "priceSpecification": {"@type": "UnitPriceSpecification", "price": p['price'], "priceCurrency": "TWD",
                                               "priceType": "https://schema.org/ListPrice"},
                        "description": f'{p.get("priceNote") or "品牌官方通路售價"}。{install_note(p)}',
                        "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                        "url": DOMAIN + f'/products/{p["id"]}.html', "seller": business_ref()}
    base_model = p['model'].split('（')[0].split('/')[0].strip()
    ptitle = p['name'] if base_model.upper() in p['name'].upper() else f'{p["name"]}（{p["model"]}）'
    pdesc = f'{p["name"]}：{p["summary"]}'
    if len(pdesc) < 70: pdesc += ' 台南安裝、規格與官方售價。'
    if len(pdesc) < 60 and p.get('points'): pdesc += ' ' + p['points'][0].rstrip('。') + '。'
    page(f'/products/{p["id"]}.html', f'{ptitle}｜{SITE["short"]}', pdesc,
         body, active='/products/', crumbs=[('/products/', '品牌商品'), (cat_url(c['key']), c['short']), (None, p['model'])],
         ld=ld, og_image=p['image'] or None, og_type='product', full_title=True, bar={'copy': copy_txt})

def build_category(c):
    items = [p for p in PRODUCTS if p['cat'] == c['key']]
    if not items: return
    path = cat_url(c['key'])
    brands = [b for b in SITE['brands'] if any(p['brand'] == b['key'] for p in items)]
    prices = [p['price'] for p in items if p.get('price')]
    rng = f'NT${min(prices):,}～NT${max(prices):,}' if prices else '請洽 LINE'
    chips = '<button type="button" class="fchip on" data-f="brand" data-v="">全部品牌</button>' + ''.join(
        f'<button type="button" class="fchip" data-f="brand" data-v="{b["key"]}">{e(b["name"])}</button>' for b in brands)
    install = ''.join(f'<li>{e(x)}</li>' for x in c['install'])
    is_fl = c['key'] == 'filter'
    unit = '項' if is_fl else '款'
    if c.get('subs'):
        grid = ''
        for sb in c['subs']:
            g = [p for p in items if p.get('sub') == sb['key']]
            if g:
                # data-sub-count：分類頁依品牌篩選時，site.js 會同步更新數量並隱藏沒有商品的分組
                grid += (f'<section class="sub-sec" id="sub-{sb["key"]}"><div class="sub-head"><h2>{e(sb["name"])}<small data-sub-count data-unit="{unit}">{len(g)} {unit}</small></h2><p>{e(sb["desc"])}</p></div>'
                         f'<div class="p-grid">{"".join(product_card(p) for p in g)}</div></section>')
        sub_jump = '<div class="frow sub-jump">' + ''.join(f'<a class="fchip" href="#sub-{sb["key"]}">{e(sb["name"])}</a>' for sb in c['subs']) + '</div>'
    else:
        grid = f'<h2 class="sr-only">{e(c["name"])}商品列表</h2><div class="p-grid">{"".join(product_card(p) for p in items)}</div>'
        sub_jump = ''
    arts = [x for x in ARTICLES if f'/products/?cat={c["key"]}' in x.get('related', [])]
    if c['key'] == 'filter':
        arts = [x for x in ARTICLES if '/filters/' in x.get('related', [])]
    arts_html = ''.join(f'<li><a href="/knowledge/{x["slug"]}.html">{e(x["title"])}</a></li>' for x in arts[:5])
    svc = next((s for s in SERVICES if s.get('category') == c['key']), None)
    if c['key'] in ('whole', 'softener'): svc = next((s for s in SERVICES if s['slug'] == 'whole-house'), svc)
    if c['key'] in ('drink', 'filter', 'combo'): svc = next((s for s in SERVICES if s['slug'] == ('ro-install' if c['key'] == 'combo' else 'maintenance')), svc)
    fl_link = f'<a class="btn btn-ghost" href="/filters/#f-{c["key"]}">看{e(c["short"])}濾心</a>' if any(machine_filters(m) for m in items) else ''
    if c['key'] == 'filter': fl_link = '<a class="btn btn-ghost" href="/filters/">依機型查濾心</a>'
    others = ''.join(f'<a href="{cat_url(o["key"])}">{e(o["name"])}</a>' for o in SITE['categories'] if o['key'] != c['key'] and any(p['cat'] == o['key'] for p in PRODUCTS))
    ask = f'您好，我想詢問{c["name"]}的機型與安裝。'
    side = (f'<aside class="cat-side"><div class="pd-sec"><h2>{ic("house")}安裝前要確認</h2><ul class="install">{install}</ul>'
            f'<p class="note">實際以現場勘查為準。</p></div>'
            + (f'<div class="pd-sec"><h2>{ic("list")}延伸閱讀</h2><ul class="cat-arts">{arts_html}</ul></div>' if arts_html else '')
            + (f'<div class="pd-sec"><h2>{ic("care")}相關服務</h2><p><a class="link" href="/services/{svc["slug"]}.html">{e(svc["name"])} {ic("arrow")}</a></p></div>' if svc else '')
            + '</aside>')
    # 頁首右側 4:3 代表圖：與首頁分類卡同一張（site.json categories[].image，spec §5.2）；沒有圖就維持單欄
    hero_img = f'<div class="cat-hero-img">{img_html(c["image"], c["name"] + " 代表商品", lazy=False, priority=True)}</div>' if c.get('image') else ''
    # 分類頁標題區下方情境橫幅：每分類一張專屬圖（softener 沿用既有，其餘為新生成專屬圖）
    CAT_BANNERS = {
        'ro': ('assets/img/banner-cat-ro-v1.webp', '廚下直輸 RO 與檯面龍頭情境示意'),
        'combo': ('assets/img/banner-cat-combo-v1.webp', '淨熱一體機龍頭出熱水情境示意'),
        'whole': ('assets/img/banner-cat-whole-v3.webp', '總進水端全戶過濾與軟水設備安裝實景', False),
        'softener': ('assets/img/banner-softener-v1.webp', '全戶軟水生活情境示意'),
        'drink': ('assets/img/banner-cat-drink-v1.webp', '廚下加熱器龍頭與飲水情境示意'),
        'filter': ('assets/img/banner-cat-filter-v1.webp', '更換淨水器濾心情境示意'),
    }
    cb = CAT_BANNERS.get(c['key'])
    cat_banner = (f'<section class="sec-banner"><div class="wrap">{banner_html(cb[0], cb[1], ai=(cb[2] if len(cb) > 2 else True))}</div></section>' if cb else '')
    # 分類專屬選購指南（site.json categories[].guide）
    gd = c.get('guide') or {}
    guide_html = ''
    if gd:
        gpts = ''.join(f'<li>{ic("check")}{e(x)}</li>' for x in gd.get('points', []))
        guide_html = (f'<section class="sec sec-tight cat-guide"><div class="wrap"><div class="guide-card">'
                      f'<div><span class="eyebrow">選購指南</span><h2>{e(gd["title"])}</h2>'
                      + ''.join(f'<p>{e(x)}</p>' for x in gd.get('paras', []))
                      + f'</div><ul class="guide-points">{gpts}</ul></div></div></section>')
    body = (f'<section class="page-hero{" cat-hero" if hero_img else ""}"><div class="wrap"><div class="cat-hero-copy"><span class="eyebrow">品牌商品</span><h1>{e(c["name"])}</h1>'
            f'<p>{e(c["desc"])}</p>'
            f'<ul class="cat-facts"><li><b>{len(items)}</b><span>{"項濾心" if is_fl else "款機型"}</span></li><li><b>{len(brands)}</b><span>個品牌</span></li><li><b>{rng}</b><span>官方售價區間</span></li></ul>'
            f'<div class="hero-cta"><a class="btn btn-line" href="{e(line_href())}" data-line data-line-text="{e(ask)}">{ic("line")}<span>LINE 預約諮詢</span></a>{fl_link}</div>'
            f'{sub_jump}</div>{hero_img}</div></section>'
            f'{cat_banner}'
            f'<section class="sec sec-tight"><div class="wrap cat-layout"><div data-catalog>'
            f'<div class="filters"><div class="frow" role="group" aria-label="依品牌篩選">{chips}</div></div>'
            f'<p class="result-count" aria-live="polite"></p>'
            f'{grid}'
            f'<div class="empty" hidden><p>這個品牌的產品整理中，歡迎加 LINE 詢問。</p></div></div>'
            f'{side}</div></section>'
            f'{guide_html}'
            f'<section class="sec sec-soft"><div class="wrap"><div class="sec-head"><h2>其他分類</h2></div><div class="brand-links">{others}</div></div></section>'
            f'{cta_band()}')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": c['name'], "description": c['seoDesc'], "url": DOMAIN + path,
          "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
              {"@type": "ListItem", "position": i + 1, "url": DOMAIN + f'/products/{p["id"]}.html', "name": p['name']} for i, p in enumerate(items)]}}
    cdesc = c['seoDesc'].rstrip() + f' 目前整理 {len(items)} {"項濾心" if is_fl else "款機型"}、{len(brands)} 個品牌。'
    page(path, c['seoTitle'], cdesc, body, active='/products/', crumbs=[('/products/', '品牌商品'), (None, c['short'])], ld=ld)

def build_services():
    body = f'''<section class="page-hero"><div class="wrap">
  <span class="eyebrow">服務項目</span><h1>居家用水清洗、淨水安裝與定期保養</h1>
  <p>水塔、自來水管路與太陽能熱水器清洗，直輸 RO、全戶淨水與軟水規劃安裝，以及換濾心定期保養；施工前先說明流程與報價。</p>
</div></section>
<section class="sec sec-tight"><div class="wrap"><h2 class="sr-only">服務列表</h2><div class="s-grid">{"".join(service_card(s, ph=True) for s in SERVICES)}</div></div></section>
{cta_band()}'''
    page('/services/', '服務項目：居家用水清洗、淨水安裝與定期保養',
         f'{SITE["short"]}服務項目：水塔清洗、自來水管路清洗、太陽能熱水器清洗、直輸 RO 安裝、全戶淨水與軟水安裝，以及換濾心定期保養。台南到府施工，每項服務都列出施工流程與收費方式。',
         body, active='/services/', crumbs=[(None, '服務項目')])
    for s in SERVICES:
        build_service(s)

def build_service(s):
    pains = ''.join(f'<li>{ic("drop")}{e(x)}</li>' for x in s['pains'])
    hl = ''.join(f'<li>{ic("check")}{e(x)}</li>' for x in s['highlights'])
    steps = ''.join(f'<li><span class="no">{i+1:02d}</span><div><h3>{e(st["t"])}</h3><p>{e(st["d"])}</p></div></li>' for i, st in enumerate(s['steps']))
    rows = ''.join(f'<tr><th>{e(r["type"])}</th><td>{("NT$" + format(r["price"], ",") + " 起") if r.get("price") else e(r.get("quote") or "LINE 諮詢報價")}</td><td>{e(r["note"])}</td></tr>' for r in s['pricing'])
    faqs = [SITE['faqs'][i] for i in s.get('faqKeys', [])]
    rel = ''
    if s.get('category'):
        ps = [p for p in PRODUCTS if p['cat'] == s['category']][:4]
        if s['slug'] == 'whole-house':
            ps = [p for p in PRODUCTS if p['cat'] in ('whole', 'softener')][:4]
        if ps:
            rel = f'<section class="sec sec-soft"><div class="wrap"><div class="sec-head row"><h2>相關產品</h2><a class="link" href="{cat_url(s["category"])}">看更多 {ic("arrow")}</a></div><div class="p-grid">' + ''.join(product_card(p) for p in ps) + '</div></div></section>'
    src = f'<p class="note">參考資料：<a href="{e(s["source"])}" target="_blank" rel="noopener">{e(s["sourceText"])}</a></p>' if s.get('source') else ''
    line_txt = s.get('lineText') or f'您好，我想預約「{s["name"]}」的現場實地勘查。'
    line_btn = f'<a class="btn btn-line btn-lg" href="{e(line_href())}" data-line data-line-text="{e(line_txt)}">{ic("line")}<span>LINE 預約諮詢</span></a>'
    # 首屏右側 4:3 情境示意圖（spec §5.5）：選填 heroImage（另裁 4:3）→ image；都沒有時用純裝飾佔位（aria-hidden，不放照片）
    himg = s.get('heroImage') or s.get('image')
    svc_media = (f'<div class="svc-media">{img_html(himg, s.get("imageAlt") or "", lazy=False, priority=True)}{ai_tag(s)}</div>' if himg
                 else f'<div class="svc-media is-ph" aria-hidden="true">{ic(s["icon"], "ic huge")}</div>')
    # 選填 beforeAfter：同一現場施工前後對比（實際施工照片）
    ba = s.get('beforeAfter')
    ba_html = ''
    if ba:
        cap = f'<figcaption>{e(ba["caption"])}</figcaption>' if ba.get('caption') else ''
        ba_html = (f'<section class="sec sec-tight svc-shots"><div class="wrap narrow"><figure class="ba"><div class="ba-grid">'
                   f'<div class="ba-item"><span class="ba-tag">清洗前</span>{img_html(ba["before"], ba.get("beforeAlt") or "")}</div>'
                   f'<div class="ba-item"><span class="ba-tag is-after">清洗後</span>{img_html(ba["after"], ba.get("afterAlt") or "")}</div>'
                   f'</div>{cap}</figure></div></section>')
    # 選填 photos：實際施工照片相簿（[{src, alt, caption}]，桌機兩欄、手機一欄；
    # 直式圖加 is-portrait 用 3:4 格、橫式 4:3 格，同方向排同一列時格線對齊、不裁主體）
    photos = s.get('photos') or []
    photos_html = ''
    if photos:
        def photo_item(p):
            wh = img_size(p['src'])
            orient = ' is-portrait' if wh and wh[1] > wh[0] else ''
            return (f'<figure class="svc-photo{orient}"><div class="svc-photo-img">{img_html(p["src"], p.get("alt") or "")}</div>'
                    + (f'<figcaption>{e(p["caption"])}</figcaption>' if p.get('caption') else '') + '</figure>')
        items = ''.join(photo_item(p) for p in photos)
        note = f'<p class="svc-photos-note">{e(s["photosNote"])}</p>' if s.get('photosNote') else ''
        photos_html = (f'<section class="sec sec-tight svc-shots"><div class="wrap narrow">'
                       f'<div class="sec-head"><h2>{e(s.get("photosTitle") or "實際施工照片")}</h2></div>'
                       f'<div class="svc-photos">{items}</div>{note}</div></section>')
    # whole-house：主圖（首屏）之後的情境橫幅
    svc_banner = (f'<section class="sec-banner"><div class="wrap">{banner_html("assets/img/banner-whole-house-v1.webp", "全戶淨水與軟水情境示意")}</div></section>'
                  if s['slug'] == 'whole-house' else '')
    # 選填 intro：服務介紹段落（主圖後、pains 前）
    intro = s.get('intro') or []
    intro_html = (f'<section class="sec sec-tight svc-overview"><div class="wrap narrow svc-intro"><h2>服務介紹</h2>'
                  + ''.join(f'<p>{e(x)}</p>' for x in intro) + '</div></section>') if intro else ''
    body = f'''<section class="svc-hero"><div class="wrap svc-hero-grid">
  <div><span class="eyebrow">台南到府服務</span><h1>{e(s["title"][2:].lstrip() if s["title"].startswith("台南") else s["title"])}</h1><p class="lead">{e(s["lead"])}</p>{f'<p class="svc-notice">{ic("check")}{e(s["notice"])}</p>' if s.get("notice") else ''}
    <div class="hero-cta">{line_btn}<a class="btn btn-ghost btn-lg" href="#steps">看施工流程</a></div></div>
  {svc_media}
</div></section>
{svc_banner}
{intro_html}
<section class="sec svc-needs"><div class="wrap two-col">
  <div><h2 class="h-sm">這些情況，建議安排{e(s["name"])}</h2><ul class="pain-list">{pains}</ul></div>
  <div class="hl-box"><h2 class="h-sm">服務重點</h2><ul class="hl-list">{hl}</ul>{src}</div>
</div></section>
{ba_html}
{photos_html}
<section class="sec sec-soft" id="steps"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">施工流程</span><h2>{e(s["name"])}怎麼進行？</h2></div>
  <ol class="steps timeline-light">{steps}</ol>
</div></section>
<section class="sec svc-pricing"><div class="wrap narrow">
  <div class="sec-head"><span class="eyebrow">收費方式</span><h2>{e(s.get("priceHead") or "依房型與現場狀況報價")}</h2><p>{e(s.get("priceIntro") or "加 LINE 預約現場實地勘查，依現場狀況報價，確認後再施工。")}</p></div>
  <div class="table-wrap"><table class="tbl price-tbl"><thead><tr><th>類型</th><th>費用</th><th>計價依據</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>
{rel}
{f'<section class="sec svc-faq"><div class="wrap narrow"><div class="sec-head"><h2>常見問題</h2></div>{faq_html(faqs)}</div></section>' if faqs else ''}
{cta_band(s.get('ctaTitle') or f'預約{s["name"]}現場實地勘查', s.get('ctaText') or '告訴我們地址區域、房型與需求，我們會安排時間到府勘查並報價。')}'''
    ld = {"@context": "https://schema.org", "@type": "Service", "name": s['title'], "serviceType": s['name'], "description": s['lead'],
          "provider": business_ref(), "areaServed": area_served()}
    sp = [r['price'] for r in s['pricing'] if r.get('price')]
    if sp: ld['offers'] = {"@type": "AggregateOffer", "priceCurrency": "TWD", "lowPrice": min(sp)}
    lds = [ld] + ([faq_ld(faqs)] if faqs else [])
    sdesc = s.get('seoDesc') or (s['lead'].rstrip() + (' 服務重點：' + '、'.join(h.rstrip('。') for h in s['highlights'][:2]) + '。' if s.get('highlights') else ''))
    og = og_file(f'og-svc-{s["slug"]}-v1.jpg')
    page(f'/services/{s["slug"]}.html', s['title'], sdesc, body, active='/services/',
         crumbs=[('/services/', '服務項目'), (None, s['name'])], ld=lds,
         og_image=og, og_alt=(f'{s.get("imageAlt") or s["name"]}（情境示意）' if og else None))

FILTER_CATS = ['ro', 'combo', 'whole', 'softener']

def machine_filters(m):
    """[(filter_product_or_None, model, interval, price)] for a machine."""
    out = []
    for fid in m.get('filters', []):
        f = PBY.get(fid)
        if f: out.append((f, f['model'], f.get('interval') or '依原廠指示', f.get('price')))
    if not out:
        for x in m.get('filterInfo', []):
            if '加熱器' in x['model']: continue
            out.append((None, x['model'], x['interval'], None))
    return out

def filter_row(f, model, interval, price):
    pr = f'NT${price:,}' if price else '洽詢'
    if f:
        return (f'<li class="fm-f"><a href="/products/{f["id"]}.html">{img_html(f["image"], f["name"], "fm-fimg")}'
                f'<span class="fm-ft"><b>{e(f["name"])}</b><small>型號 {e(model)}・建議更換：{e(interval)}</small></span><span class="fm-fp">{pr}</span></a></li>')
    return (f'<li class="fm-f fm-f-text"><span class="fm-ft"><b>{e(model)}</b><small>建議更換：{e(interval)}</small></span><span class="fm-fp">洽詢</span></li>')

def machine_block(m):
    rows = machine_filters(m)
    if not rows: return ''
    b = BRANDS[m['brand']]
    return (f'<article class="fm" id="m-{m["id"]}"><a class="fm-head" href="/products/{m["id"]}.html">{img_html(m["image"], m["name"], "fm-mimg")}'
            f'<span><small>{e(b["name"])}</small><b>{e(m["model"])}</b><em>{e(m["name"])}</em></span></a>'
            f'<ul class="fm-list">{"".join(filter_row(*r) for r in rows)}</ul></article>')

def build_filters():
    secs, jumps = '', ''
    for ck in FILTER_CATS:
        c = CATS[ck]
        if c.get('subs'):
            blocks = ''
            for sb in c['subs']:
                bb = ''.join(machine_block(m) for m in PRODUCTS if m['cat'] == ck and m.get('sub') == sb['key'])
                if bb: blocks += f'<h3 class="fm-sub">{e(sb["name"])}</h3>{bb}'
        else:
            blocks = ''.join(machine_block(m) for m in PRODUCTS if m['cat'] == ck)
        if not blocks: continue
        jumps += f'<a class="fchip" href="#f-{ck}">{e(c["short"])}</a>'
        secs += (f'<section class="sec sec-tight fm-sec" id="f-{ck}"><div class="wrap"><div class="sec-head"><h2>{e(c["name"])}濾心</h2></div>'
                 f'<div class="fm-grid">{blocks}</div></div></section>')
    fl = [p for p in PRODUCTS if p['cat'] == 'filter']
    ask = '您好，我想確認我家淨水器要用哪一款濾心。'
    remind = '您好，我想登記濾心更換提醒，我的機型是：'
    body = (f'<section class="page-hero"><div class="wrap">'
            f'<span class="eyebrow">濾心專區</span><h1>依機型找濾心，定期更換</h1>'
            f'<p>先找到你家的機型，就能看到對應的濾心型號、建議更換週期與官方售價。不確定自己的機型？拍下機身型號標籤傳 LINE，我們幫你確認。</p>'
            f'<div class="hero-cta"><a class="btn btn-line" href="{e(line_href())}" data-line data-line-text="{ask}">{ic("line")}<span>LINE 預約諮詢</span></a>'
            f'<a class="btn btn-ghost" href="/services/maintenance.html">到府換濾心服務</a></div>'
            f'<div class="frow fm-jump" aria-label="依類型跳到">{jumps}</div></div></section>'
            f'{secs}'
            f'<section class="sec sec-soft"><div class="wrap"><div class="sec-head"><h2>所有濾心耗材</h2>'
            f'<p>共 {len(fl)} 項。更換週期依原廠指示，實際會受水質與用水量影響。</p></div>'
            f'<div class="p-grid">{"".join(product_card(p) for p in fl)}</div></div></section>'
            f'<section class="sec"><div class="wrap remind"><div>{ic("care", "ic big")}</div>'
            f'<div><h2>濾心到期，LINE 提醒你</h2><p>加入 LINE 並告訴我們機型與安裝日期，濾心快到期時我們會主動提醒，不用自己記。</p></div>'
            f'<a class="btn btn-line btn-lg" href="{e(line_href())}" data-line data-line-text="{remind}">{ic("line")}<span>LINE 預約諮詢</span></a></div></section>')
    page('/filters/', '濾心專區：依機型查詢淨水器濾心與更換週期',
         f'依機型查詢直輸 RO、淨熱一體機、全戶淨水與軟水設備的對應濾心型號、建議更換週期與官方售價，共整理 {len(fl)} 項濾心耗材；不確定機型可拍型號標籤傳 LINE 確認。',
         body, active='/filters/', crumbs=[(None, '濾心專區')])

# ---------- brands ----------
def brand_items(b):
    return [p for p in PRODUCTS if p['brand'] == b['key']]

def brand_links():
    return '<span>品牌介紹：</span>' + ''.join(f'<a href="/brands/{b["slug"]}.html">{e(b["name"])}</a>' for b in SITE['brands'] if brand_items(b))

def build_brands():
    order = {c['key']: i for i, c in enumerate(SITE['categories'])}
    cards = ''
    for b in SITE['brands']:
        items = brand_items(b)
        if not items: continue
        cats = sorted({p['cat'] for p in items}, key=order.get)
        cats_txt = '・'.join(e(CATS[k]['short']) for k in cats)
        # 品牌卡只用文字品牌名，不放原廠 logo 或商品形象圖（spec §1.3、§5.4）；整卡連到品牌頁，官網連結另外疊在上層
        site_a = (f'<a class="br-site" href="{e(b["site"])}" target="_blank" rel="noopener">品牌官網 {ic("arrow")}</a>') if b.get('site') else ''
        desc = f'<p>{e(b["desc"])}</p>' if b.get('desc') else ''
        cards += (f'<div class="br-card"><a class="br-name" href="/brands/{b["slug"]}.html"><b>{e(b["name"])}</b></a>{desc}'
                  f'<small>{cats_txt}・共 {len(items)} 項</small>'
                  f'<span class="br-foot"><span class="br-more">看 {len(items)} 項商品 {ic("arrow")}</span>{site_a}</span></div>')
    body = (f'<section class="page-hero"><div class="wrap"><span class="eyebrow">品牌介紹</span><h1>依品牌瀏覽淨水設備</h1>'
            f'<p>整理 {len(SITE["brands"])} 個品牌的淨水設備與濾心耗材。產品規格依各品牌公開資料整理，官方售價以品牌官方通路公告為準。</p></div></section>'
            f'<section class="sec sec-tight"><div class="wrap br-grid">{cards}</div></section>{cta_band()}')
    page('/brands/', '淨水品牌介紹：依品牌瀏覽淨水器、軟水機與濾心',
         f'依品牌瀏覽 {sum(1 for b in SITE["brands"] if brand_items(b))} 個品牌的淨水設備與濾心耗材：'
         + '、'.join(b['name'] for b in SITE['brands'] if brand_items(b))
         + '。規格依各品牌公開資料整理，官方售價以品牌官方通路公告為準。',
         body, active='/products/', crumbs=[('/products/', '品牌商品'), (None, '品牌介紹')])
    for b in SITE['brands']:
        items = brand_items(b)
        if not items: continue
        groups = ''
        for c in SITE['categories']:
            g = [p for p in items if p['cat'] == c['key']]
            if not g: continue
            groups += (f'<section class="sec sec-tight"><div class="wrap"><div class="sec-head row"><div><h2>{e(c["name"])}</h2></div>'
                       f'<a class="link" href="{cat_url(c["key"])}?brand={quote(b["key"])}">看全部{e(c["short"])} {ic("arrow")}</a></div>'
                       f'<div class="p-grid">{"".join(product_card(p) for p in g)}</div></div></section>')
        others = ''.join(f'<a href="/brands/{o["slug"]}.html">{e(o["name"])}</a>' for o in SITE['brands'] if o['key'] != b['key'] and brand_items(o))
        site_link = f'<a class="btn btn-ghost" href="{e(b["site"])}" target="_blank" rel="noopener">品牌官網</a>' if b.get('site') else ''
        ask = f'您好，我想詢問 {b["name"]} 的產品與安裝。'
        body = (f'<section class="page-hero"><div class="wrap"><span class="eyebrow">品牌介紹</span><h1>{e(b["name"])}</h1>'
                f'<p>{e(b.get("desc", ""))}</p><p class="note">本站共整理 {len(items)} 項 {e(b["name"])} 產品，{'規格依公開資料整理，實際以現場評估為準' if b['key'] == 'iSpring' else '規格依原廠公開資料，實際以原廠為準'}。</p>'
                f'<div class="hero-cta"><a class="btn btn-line" href="{e(line_href())}" data-line data-line-text="{e(ask)}">{ic("line")}<span>LINE 詢問 {e(b["name"])}</span></a>{site_link}</div>'
                f'</div></section>{groups}'
                f'<section class="sec sec-soft"><div class="wrap"><div class="sec-head"><h2>其他品牌</h2></div><div class="brand-links">{others}</div></div></section>'
                f'{cta_band()}')
        ld = {"@context": "https://schema.org", "@type": "Brand", "name": b['name'], "url": DOMAIN + f'/brands/{b["slug"]}.html'}
        bcats = '、'.join(CATS[k]['short'] for k in sorted({p['cat'] for p in items}, key=lambda k: list(CATS).index(k)))
        bdesc = f'{b["name"]}：{b.get("desc", "")} 本站整理 {len(items)} 項產品（{bcats}），含規格、官方售價與安裝說明。'
        page(f'/brands/{b["slug"]}.html', f'{b["name"]} 淨水設備與濾心', bdesc,
             body, active='/products/', crumbs=[('/products/', '品牌商品'), ('/brands/', '品牌介紹'), (None, b['name'])], ld=ld)

ART_CATS = ['選購指南', '濾心與保養', '安裝與空間規劃', '故障排查', '水質知識', '台南用水']
REL_LABEL = {
    '/services/tank-cleaning.html': '水塔清洗', '/services/pipe-cleaning.html': '自來水管路清洗',
    '/services/solar-heater-cleaning.html': '太陽能熱水器清洗',
    '/services/ro-install.html': '直輸 RO 安裝', '/services/whole-house.html': '全戶淨水／軟水安裝',
    '/services/maintenance.html': '安裝與定期保養', '/filters/': '濾心專區',
    '/products/?cat=ro': '直輸 RO 產品', '/products/?cat=combo': '淨熱一體機產品', '/products/?cat=whole': '全戶淨水產品',
    '/products/?cat=softener': '全戶軟水產品', '/products/?cat=drink': '廚下加熱器產品',
}

def rel_url(u):
    return cat_url(u.split('=')[1]) if u.startswith('/products/?cat=') else u

def art_cover(x):
    """文章封面（選配，spec §5.7）：文章自己的 cover，或 site.json articleCovers 依分類共用；都沒有就回傳空字串。"""
    return x.get('cover') or (SITE.get('articleCovers') or {}).get(x.get('cat', '')) or ''

def art_card(x):
    cov = art_cover(x)
    # 有封面才放 16:9 圖（裝飾性示意圖，alt 留空）；沒有封面時是純文字卡
    media = f'<span class="art-media">{img_html(cov, "")}</span>' if cov else ''
    return (f'<a class="art-card{" has-img" if cov else ""}" href="/knowledge/{x["slug"]}.html">{media}<span class="art-tag">{e(x.get("cat", "水質知識"))}</span>'
            f'<h3>{e(x["title"])}</h3><p>{e(x["desc"])}</p><span class="art-foot"><span class="date">{e(x["date"])}</span><span class="s-more">閱讀全文 {ic("arrow")}</span></span></a>')

def build_knowledge():
    present = [c for c in ART_CATS if any(x.get('cat') == c for x in ARTICLES)]
    jumps = ''.join(f'<a class="fchip" href="#k-{i}">{e(c)}</a>' for i, c in enumerate(present))
    secs = ''.join(
        f'<section class="sec sec-tight" id="k-{i}"><div class="wrap"><div class="sec-head"><h2>{e(c)}</h2></div>'
        f'<div class="art-grid">{"".join(art_card(x) for x in ARTICLES if x.get("cat") == c)}</div></div></section>'
        for i, c in enumerate(present))
    body = (f'<section class="page-hero"><div class="wrap"><span class="eyebrow">水質知識</span><h1>選購與保養前，先看懂這些</h1>'
            f'<p>共 {len(ARTICLES)} 篇，整理淨水、軟水、濾心保養、故障排查與台南用水知識。</p>'
            f'<div class="frow fm-jump">{jumps}</div></div></section>'
            f'<section class="sec-banner"><div class="wrap">{banner_html("assets/img/banner-hard-water-v1.webp", "硬水水垢問題示意")}</div></section>'
            f'{secs}{cta_band()}')
    page('/knowledge/', '水質知識：淨水器選購、濾心保養與水塔清洗',
         f'淨水器怎麼選、濾心多久換、熱水器黃水怎麼辦、水塔多久洗一次？共 {len(ARTICLES)} 篇文章，分為' + '、'.join(present) + '等主題。',
         body, active='/knowledge/', crumbs=[(None, '水質知識')])
    for x in ARTICLES:
        parts = []
        for blk in x['blocks']:
            if blk[0] == 'p': parts.append(f'<p>{e(blk[1])}</p>')
            elif blk[0] == 'h2': parts.append(f'<h2>{e(blk[1])}</h2>')
            elif blk[0] == 'ul': parts.append('<ul>' + ''.join(f'<li>{e(i)}</li>' for i in blk[1]) + '</ul>')
            elif blk[0] == 'table':
                head = ''.join(f'<th>{e(h)}</th>' for h in blk[1])
                rows = ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in blk[2])
                cap = f'<caption>{e(blk[3])}</caption>' if len(blk) > 3 else ''
                parts.append(f'<div class="table-wrap"><table class="tbl">{cap}<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
        srcs = x.get('sources') or ([[x['source'], x['sourceText']]] if x.get('source') else [])
        src = ('<p class="note">參考資料：' + '；'.join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' for u, t in srcs) + '</p>') if srcs else ''
        sib = [o for o in ARTICLES if o['slug'] != x['slug'] and o.get('cat') == x.get('cat')] + [o for o in ARTICLES if o['slug'] != x['slug'] and o.get('cat') != x.get('cat')]
        others = ''.join(f'<li><a href="/knowledge/{o["slug"]}.html">{e(o["title"])}</a></li>' for o in sib[:5])
        rel = ''.join(f'<a class="btn btn-ghost btn-sm" href="{rel_url(u)}">{e(REL_LABEL.get(u, u))}</a>' for u in x.get('related', []))
        rel = f'<div class="art-rel"><h2>相關服務與產品</h2><div>{rel}</div></div>' if rel else ''
        cov = art_cover(x)
        cover_html = (f'<figure class="art-cover">{img_html(cov, x["title"] + " 文章封面示意圖", lazy=False)}</figure>' if cov else '')
        ART_CTA = {
            '濾心與保養': ('濾心該換了嗎？傳型號確認', '拍下機身型號標籤傳到 LINE，我們幫你確認適用濾心與更換週期，再約到府更換。'),
            '故障排查': ('設備出狀況？先傳照片給我們看', '把異常狀況拍照或錄影傳到 LINE，我們先協助判斷，必要時再約到府檢修。'),
            '選購指南': ('不知道選哪台？先聊聊你家狀況', '加 LINE 告訴我們家庭人口、用水習慣與預算，我們依需求建議適合的機型，不硬推。'),
            '安裝與空間規劃': ('櫥下空間夠不夠？先問我們', '加 LINE 說明櫥下與檯面的空間狀況，我們先協助初步評估安裝條件，再預約現場實地勘查確認。'),
            '台南用水': ('你家用水也有這些問題？', '加 LINE 預約現場實地勘查，到府看過水塔、管路與設備狀況再給具體建議。'),
            '水質知識': ('想改善家裡的水？先問我們', '加 LINE 描述你遇到的用水問題，我們依狀況建議處理方式，必要時到府勘查。'),
        }
        cta_t, cta_d = ART_CTA.get(x.get('cat'), ('想直接問我們？', '加 LINE 預約現場實地勘查，到府看過再給你具體建議。'))
        # 單欄閱讀版：內文 720px＋右側 300px 側欄（CTA 卡 sticky）；手機側欄移到文末（spec §5.7）
        body = f'''<div class="wrap art-layout">
<article class="article">
  <header><span class="eyebrow">{e(x.get("cat", "水質知識"))}</span><h1>{e(x["title"])}</h1><p class="date">{e(x["date"])}・{e(SITE["short"])}</p></header>
  {cover_html}
  <div class="prose">{"".join(parts)}{src}</div>
  {rel}
</article>
<div class="art-side">
  <aside class="art-cta"><h2>{e(cta_t)}</h2><p>{e(cta_d)}</p><a class="btn btn-line" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 預約諮詢</span></a></aside>
  <nav class="more-arts"><h2>延伸閱讀</h2><ul>{others}</ul></nav>
</div>
</div>'''
        url = DOMAIN + f'/knowledge/{x["slug"]}.html'
        # 分享圖與 JSON-LD image：優先用文章專屬 JPG（tools/make_og.py），其次封面原圖，都沒有才用預設 OG 圖
        og = og_file(f'og-cover-{x["slug"]}-v1.jpg')
        art_imgs = [DOMAIN + '/' + p.lstrip('/') for p in (og, x.get('cover')) if p] or [DOMAIN + '/' + DEFAULT_OG]
        # description：文章摘要＋內文小標（皆取自文章本身），可在 articles.json 用 seoDesc 覆寫
        adesc = x.get('seoDesc') or x['desc'].rstrip()
        if not x.get('seoDesc') and len(adesc) < 90:
            heads = [blk[1].rstrip('？?。') for blk in x['blocks'] if blk[0] == 'h2']
            picked = []
            for h in heads:
                if len(adesc) + len('本文整理：' + '、'.join(picked + [h])) > 150: break
                picked.append(h)
            if picked: adesc += ' 本文整理：' + '、'.join(picked) + '。'
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": x['title'], "description": x['desc'], "datePublished": x['date'],
              "dateModified": x.get('updated', x['date']), "mainEntityOfPage": url, "image": art_imgs, "inLanguage": "zh-Hant-TW",
              "author": {"@type": "Organization", "name": SITE['name'], "url": DOMAIN + '/'}, "publisher": {"@type": "Organization", "name": SITE['name'], "url": DOMAIN + '/'}}
        page(f'/knowledge/{x["slug"]}.html', x['title'], adesc, body, active='/knowledge/',
             crumbs=[('/knowledge/', '水質知識'), (None, x['title'])], ld=ld, og_type='article',
             og_image=og, og_alt=(f'{x["title"]}（文章封面示意圖）' if og else None),
             lastmod=x.get('updated') or x.get('date'))

def build_static():
    brands = ''.join(f'<li>{e(b["name"])}</li>' for b in SITE['brands'])
    # 關於我們（spec §5.6）：暖色底；頁首右側照片只用真實照片（site.json aboutImage），沒有就不放圖
    about_img = f'<div class="about-photo">{img_html(SITE["aboutImage"], "蓄水池清洗施工實景", lazy=False)}</div>' if SITE.get('aboutImage') else ''
    body = f'''<section class="page-hero page-hero-warm{" has-photo" if about_img else ""}"><div class="wrap"><div><span class="eyebrow">關於我們</span><h1>{e(SITE["name"])}</h1><p class="slogan-lg">{e(SITE.get("slogan",""))}・{e(SITE.get("tagline",""))}</p><p>{e(SITE["description"])}</p></div>{about_img}</div></section>
<section class="sec sec-tight sec-warm about-main"><div class="wrap two-col">
  <div class="prose"><h2>我們做什麼</h2>
    <p>{e(SITE["short"])}專注在居家用水的完整解決方案：從水塔、自來水管路的清洗，到全戶淨水、全戶軟水，再到廚房的直輸 RO 與廚下加熱器，以及後續的濾心更換與保養。</p>
    <p>每個家庭的水質、房型與預算都不一樣。我們的做法是先了解你家的狀況，必要時先到府實地勘查，再建議真正需要的設備，避免花冤枉錢。</p>
    <h2>我們的原則</h2>
    <ul><li>設備售價含標準安裝（價格依原廠官方通路公告）；清洗服務與現場加項依現場狀況透明報價</li><li>施工前說明流程與內容</li><li>多品牌比較，依需求挑選</li><li>完工後說明使用與保養方式</li></ul>
  </div>
  <div class="hl-box"><h2 class="h-sm">銷售品牌</h2><ul class="brand-list">{brands}</ul></div>
</div></section>
<section class="sec sec-tight"><div class="wrap narrow">
  <div class="sec-head">{eyebrow("專業訓練", "TRAINING")}<h2>持續進修，把工法做確實</h2></div>
  <figure class="ba cert-photo"><div class="ba-item">{img_html('assets/img/training-certificate-v1.webp', '水管清洗訓練結業合照')}</div><figcaption>水管清洗訓練結業。</figcaption></figure>
</div></section>
<section class="sec sec-tight sec-warm"><div class="wrap narrow">
  <div class="sec-head">{eyebrow("工具與備料", "TOOLS")}<h2>工具整齊收納，現場施工不缺料</h2></div>
  <figure class="ba"><div class="ba-grid">
    <div class="ba-item"><span class="ba-tag">管件備料</span>{img_html('assets/img/fittings-storage-v1.webp', '不鏽鋼管件分類收納實景')}</div>
    <div class="ba-item"><span class="ba-tag">工作車</span>{img_html('assets/img/work-van-tools-v1.webp', '工作車內工具箱整齊排列實景')}</div>
  </div><figcaption>管件分類備料、工作車工具整齊收納，現場施工不缺料。</figcaption></figure>
</div></section>
<section class="sec sec-dark"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">服務流程</span><h2>從諮詢到完工，每一步都清楚</h2></div>
  <ol class="process timeline">{process_items()}</ol>
</div></section>{cta_band()}'''
    page('/about.html', '關於我們',
         f'認識{SITE["name"]}（{SITE.get("slogan", "")}）：從水塔、自來水管路清洗到全戶淨水、軟水與直輸 RO 規劃安裝，先了解你家的水再建議設備；說明我們的服務原則、銷售品牌與服務流程。',
         body, active='/about.html', crumbs=[(None, '關於我們')])

    body = f'''<section class="page-hero"><div class="wrap"><span class="eyebrow">常見問題</span><h1>淨水設備與清洗服務常見問題</h1><p>找不到答案？直接加 LINE 問我們。</p></div></section>
<section class="sec sec-tight"><div class="wrap narrow">{faq_html(SITE["faqs"])}</div></section>{cta_band()}'''
    page('/faq.html', '常見問題', f'水塔多久洗一次、廚下加熱器怎麼裝、軟水機要加鹽嗎？整理 {len(SITE["faqs"])} 題淨水設備、軟水設備與清洗服務的常見問題，找不到答案可直接加 LINE 詢問。', body,
         active='/faq.html', crumbs=[(None, '常見問題')], ld=faq_ld(SITE['faqs']))

    rows = []
    if C.get('lineId') or C.get('lineUrl'): rows.append(f'<li>{ic("line")}<div><b>{"LINE ID" if C.get("lineId") else "LINE"}</b><a href="{e(line_href())}" data-line>{e(C.get("lineId") or "加入 LINE 好友")}</a></div></li>')
    if C.get('mobile'): rows.append(f'<li>{ic("phone")}<div><b>手機</b><a href="tel:{tel(C["mobile"])}">{e(C["mobile"])}</a></div></li>')
    if C.get('phone'): rows.append(f'<li>{ic("phone")}<div><b>電話</b><a href="tel:{tel(C["phone"])}">{e(C["phone"])}</a></div></li>')
    if C.get('address'): rows.append(f'<li>{ic("pin")}<div><b>地址</b><a href="https://www.google.com/maps/search/?api=1&amp;query={quote(C["address"])}" target="_blank" rel="noopener">{e(C["address"])}</a></div></li>')
    if C.get('hours'): rows.append(f'<li>{ic("list")}<div><b>營業時間</b><span>{e(C["hours"])}</span></div></li>')
    if C.get('taxId'): rows.append(f'<li>{ic("list")}<div><b>統一編號</b><span>{e(C["taxId"])}</span></div></li>')
    has_line = bool(C.get('lineId') or C.get('lineUrl'))
    tno = C.get('mobile') or C.get('phone')  # 沒有 LINE 連結時改用電話；手機、市話都沒有就不放按鈕（不 KeyError）
    if has_line:
        contact_cta = (f'<a class="btn btn-line btn-lg" href="{e(line_href())}" data-line>{ic("line")}<span>LINE 預約諮詢</span></a>'
                       f'<div class="line-qr"><img src="/assets/img/line-qr.jpg" width="160" height="160" alt="{e(SITE["short"])} LINE 好友 QR Code"><p>電腦版請用手機 LINE 掃描加好友</p></div>')
    elif tno:
        contact_cta = f'<a class="btn btn-primary btn-lg" href="tel:{tel(tno)}">{ic("phone")}<span>撥打 {e(tno)}</span></a>'
    else:
        contact_cta = ''
    pending = '' if has_line else '<p class="notice">LINE 加好友連結準備中，現在請直接來電預約現場實地勘查。</p>'
    tips = ''.join(f'<li>{ic("check")}{e(t)}</li>' for t in ['您的區域（例如：台南市東區）與房型', '想詢問的設備或服務', '方便到府勘查的日期與時段'])
    body = f'''<section class="page-hero"><div class="wrap"><span class="eyebrow">聯絡我們</span><h1>加 LINE，預約現場實地勘查</h1><p>師傅到府看過管路與環境，建議與報價最準確。</p></div></section>
<section class="sec sec-tight"><div class="wrap two-col">
  <div class="contact-box">{pending}<ul class="contact-rows">{"".join(rows)}</ul>
    {contact_cta}</div>
  <div class="hl-box"><h2 class="h-sm">詢問時請提供</h2><ul class="hl-list">{tips}</ul></div>
</div></section>'''
    page('/contact.html', '聯絡我們',
         f'聯絡{SITE["name"]}：加 LINE 或來電，預約淨水設備與清洗服務的現場實地勘查。詢問時請提供區域與房型、想詢問的設備或服務，以及方便到府的時段。',
         body, crumbs=[(None, '聯絡我們')])

    body = f'''<section class="page-hero"><div class="wrap"><span class="eyebrow">互動選購</span><h1>3 步驟找出適合你家的淨水方案</h1><p>回答三個問題，立即看到建議組合；加入 LINE 好友告訴我們測驗需求，即可預約諮詢。</p></div></section>
<section class="sec sec-tight"><div class="wrap narrow">{QUIZ}</div></section>
{cta_band('想直接跟師傅討論？', '測驗結果僅供參考。加 LINE 傳需求、預約現場實地勘查，師傅到府確認後再給你合適的方案與報價。', finder=False)}'''
    page('/finder.html', '3 步驟找出適合你家的淨水方案',
         '回答住宅型態、最在意的用水問題與預算三個問題，立即看到直輸 RO、全戶過濾、全戶軟水或水塔與管路清洗的建議組合；測驗結果僅供參考，可再加 LINE 預約諮詢。',
         body, crumbs=[(None, '3 步驟找方案')])

    body = f'''<section class="page-hero"><div class="wrap"><span class="eyebrow">404</span><h1>找不到這個頁面</h1><p>頁面可能已移動或更新。</p>
<div class="hero-cta"><a class="btn btn-primary" href="/">回到首頁</a><a class="btn btn-ghost" href="/products/">看品牌商品</a></div></div></section>
{cta_band('找不到想看的內容？', '加 LINE 告訴我們你想找的設備或服務，或預約現場實地勘查，師傅到府確認後再給你合適的方案與報價。')}'''
    page('/404.html', '找不到頁面', '您要找的頁面不存在或已移除，請回到首頁或瀏覽品牌商品、服務項目。', body, noindex=True)

def valid_date(s):
    try:
        datetime.date.fromisoformat(str(s))
        return True
    except ValueError:
        return False

def build_meta():
    # lastmod 只放確實知道的內容日期（文章 updated／date）；其他頁省略，不用 build 當天日期充數
    bad = [(p, lm) for p, lm in OUT_PAGES if lm and not valid_date(lm)]
    if bad: raise ValueError('sitemap lastmod 不是 YYYY-MM-DD：' + '、'.join(f'{p}（{lm}）' for p, lm in bad))
    urls = ''.join(f'<url><loc>{e(DOMAIN + p)}</loc>' + (f'<lastmod>{lm}</lastmod>' if lm else '') + '</url>' for p, lm in OUT_PAGES)
    OUTPUT['sitemap.xml'] = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'
    if SITE.get('indexable'):
        OUTPUT['robots.txt'] = f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n'
    else:
        OUTPUT['robots.txt'] = '# 網站建置中，暫不開放搜尋引擎索引（data/site.json 的 indexable 改為 true 即開放）\nUser-agent: *\nDisallow: /\n'

def write_output():
    """所有頁面都已在記憶體產生成功後才執行：先確認輸出路徑都在允許範圍，再刪舊輸出資料夾並寫入。
    任何頁面產生失敗（資料缺欄位等）都會在這之前丟出例外，現有網站檔案不會被刪或改到一半。"""
    for rel in OUTPUT:
        top = rel.split('/')[0]
        if '..' in rel.split('/') or not ('/' not in rel or top in OUT_DIRS):
            raise ValueError(f'輸出路徑不在允許範圍：{rel}')
    for d in OUT_DIRS:
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    for rel, doc in OUTPUT.items():
        out = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as f:
            f.write(doc)

def main():
    build_home(); build_products(); build_services(); build_filters(); build_brands(); build_knowledge(); build_static(); build_meta()
    write_output()
    print(f'已產生 {len(OUT_PAGES)} 個頁面（版本 {V}）')
    if SHORT_DESC:
        print('提醒：以下頁面 description 少於 60 字，請補寫專屬說明：' + '、'.join(f'{p}（{n}）' for p, n in SHORT_DESC))

if __name__ == '__main__':
    main()
