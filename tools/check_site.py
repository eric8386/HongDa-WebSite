#!/usr/bin/env python3
"""全站靜態 HTML 健檢（唯讀，只用 Python 標準庫）。

用法（在專案根目錄或任何地方皆可）：
    python3 tools/check_site.py            # 跑全部檢查，有 FAIL 就 exit 1（WARN 不影響）
    python3 tools/check_site.py --limit 50 # 每項最多列出 50 筆明細（預設 30，0 = 全部）

檢查項目：H1 數量、標題跳級、img alt/width/height（寬高須為正整數）、
fetchpriority=high 數量與必要性（商品頁 .pd-img、分類頁 .cat-hero-img img）、
內部連結與錨點、三個 no-cache meta（Expires 須為 0）、robots noindex（indexable=true 直接 FAIL）、
canonical/og:url、sitemap（XML 解析）與實際頁面一致、>200KB 圖片分級、JSON-LD 可解析。
不檢查外部連結，不修改任何檔案。
"""
import json
import os
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT_REAL = os.path.realpath(ROOT)
PAGE_DIRS = ('products', 'services', 'knowledge', 'filters', 'brands')
IMG_LIMIT = 200 * 1024
IMG_HIGH = 1024 * 1024
DETAIL_PREFIXES = ('assets/catalog/detail/', 'assets/catalog/m/detail/')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta',
        'param', 'source', 'track', 'wbr'}

with open(os.path.join(ROOT, 'data', 'site.json'), encoding='utf-8') as f:
    SITE = json.load(f)
DOMAIN = SITE['domain'].rstrip('/')
INDEXABLE = bool(SITE.get('indexable'))


# ---------- 收集頁面 ----------
def collect_pages():
    pages = [n for n in os.listdir(ROOT) if n.endswith('.html') and os.path.isfile(os.path.join(ROOT, n))]
    for d in PAGE_DIRS:
        for dp, _, fs in os.walk(os.path.join(ROOT, d)):
            pages += [os.path.relpath(os.path.join(dp, n), ROOT) for n in fs if n.endswith('.html')]
    return sorted(p.replace(os.sep, '/') for p in pages)


def url_path(rel):
    """檔案相對路徑 → 網站路徑（index.html → 目錄 /）"""
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel


# ---------- HTML 解析 ----------
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = []      # (level, text)
        self.imgs = []          # attrs dict（另加 _lazy、_anc＝祖先 class 集合）
        self.sources = []       # <source> attrs（另加 _lazy：所屬 <picture> 的 img 是否 lazy）
        self.links = []         # (tag, attr, value)
        self.ids = set()
        self.metas = []
        self.link_tags = []
        self.ldjson = []
        self._h = None
        self._ld = None
        self._stack = []        # (tag, class 集合)
        self._pic = None        # 目前 <picture> 內的 source 清單

    def _start(self, tag, attrs, push):
        d = {k: (v if v is not None else '') for k, v in attrs}
        if 'id' in d:
            self.ids.add(d['id'])
        if tag == 'a' and 'name' in d:
            self.ids.add(d['name'])
        if re.fullmatch(r'h[1-6]', tag):
            self._h = [int(tag[1]), '']
        if tag == 'picture':
            self._close_picture()
            self._pic = []
        elif tag == 'img':
            d['_lazy'] = d.get('loading', '').strip().lower() == 'lazy'
            d['_anc'] = set().union(*(c for _, c in self._stack)) if self._stack else set()
            if self._pic is not None:
                for s in self._pic:
                    s.setdefault('_lazy', d['_lazy'])
            self.imgs.append(d)
            if d.get('src'):
                self.links.append(('img', 'src', d['src']))
            for u in srcset_urls(d.get('srcset', '')):
                self.links.append(('img', 'srcset', u))
        elif tag == 'source':
            self.sources.append(d)
            if self._pic is not None:
                self._pic.append(d)
            for u in srcset_urls(d.get('srcset', '')):
                self.links.append(('source', 'srcset', u))
        elif tag == 'a' and 'href' in d:
            self.links.append(('a', 'href', d['href']))
        elif tag == 'link':
            self.link_tags.append(d)
            rel = d.get('rel', '').lower()
            if 'href' in d and rel not in ('canonical', 'preconnect', 'dns-prefetch'):
                self.links.append(('link', 'href', d['href']))
        elif tag == 'script':
            if d.get('src'):
                self.links.append(('script', 'src', d['src']))
            if d.get('type', '').lower() == 'application/ld+json':
                self._ld = []
        elif tag == 'meta':
            self.metas.append(d)
        if push and tag not in VOID:
            self._stack.append((tag, set(d.get('class', '').split())))

    def _close_picture(self):
        # <picture> 結束：沒找到 img 的 source 保守視為非 lazy
        if self._pic is not None:
            for s in self._pic:
                s.setdefault('_lazy', False)
            self._pic = None

    def handle_starttag(self, tag, attrs):
        self._start(tag, attrs, push=True)

    def handle_startendtag(self, tag, attrs):
        self._start(tag, attrs, push=False)

    def handle_endtag(self, tag):
        if self._h and tag == f'h{self._h[0]}':
            self.headings.append((self._h[0], ' '.join(self._h[1].split())))
            self._h = None
        if tag == 'script' and self._ld is not None:
            self.ldjson.append(''.join(self._ld))
            self._ld = None
        if tag == 'picture':
            self._close_picture()
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                del self._stack[i:]
                break

    def handle_data(self, data):
        if self._h:
            self._h[1] += data
        if self._ld is not None:
            self._ld.append(data)

    def close(self):
        super().close()
        self._close_picture()


def srcset_urls(s):
    return [c.strip().split()[0] for c in s.split(',') if c.strip()]


# ---------- 內部連結解析 ----------
def is_external(u):
    sp = urlsplit(u)
    if sp.scheme in ('mailto', 'tel', 'javascript', 'data', 'sms'):
        return True
    if sp.scheme in ('http', 'https') or u.startswith('//'):
        return (sp.netloc or '').lower() not in (urlsplit(DOMAIN).netloc.lower(), 'www.' + urlsplit(DOMAIN).netloc.lower())
    return False


def to_local(u):
    """本站絕對網址 → 站內路徑（保留錨點）；其他原樣回傳"""
    if u.startswith(('http://', 'https://', '//')):
        sp = urlsplit(u)
        return (sp.path or '/') + (('#' + sp.fragment) if sp.fragment else '')
    return u


def inside_root(rel):
    fp = os.path.realpath(os.path.join(ROOT, rel))
    return os.path.commonpath([fp, ROOT_REAL]) == ROOT_REAL


def resolve(page_rel, u):
    """回傳 (目標檔案相對路徑或 None, 錨點)；None 表示找不到檔案或超出網站根目錄"""
    sp = urlsplit(u)
    path, frag = unquote(sp.path), unquote(sp.fragment)
    if not path:
        return page_rel, frag
    trailing = path.endswith('/')
    if not path.startswith('/'):
        path = posixpath.join(posixpath.dirname('/' + page_rel), path)
    path = posixpath.normpath(path)          # 收掉 . 與 ..（不會超過 /）
    if trailing and not path.endswith('/'):
        path += '/'
    rel = path.lstrip('/')
    cands = []
    if path.endswith('/'):
        cands.append(rel + 'index.html')
    else:
        cands.append(rel)
        if '.' not in posixpath.basename(rel):
            cands += [rel + '.html', rel + '/index.html']
    for c in cands:
        if c == '':
            c = 'index.html'
        if not inside_root(c):
            continue
        if os.path.isfile(os.path.join(ROOT, c)):
            return c, frag
    return None, frag


# ---------- 結果 ----------
RESULTS = []   # (name, fails, warns, note)


def report(name, problems, note='', warns=None):
    RESULTS.append((name, problems, warns or [], note))


def pos_int(v):
    return bool(re.fullmatch(r'[1-9]\d*', (v or '').strip()))


def local_name(tag):
    return tag.rsplit('}', 1)[-1]


def main():
    limit = 30
    if '--limit' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--limit') + 1])

    rels = collect_pages()
    parsed = {}
    for r in rels:
        p = Page()
        with open(os.path.join(ROOT, r), encoding='utf-8') as f:
            p.feed(f.read())
        p.close()
        parsed[r] = p
    print(f'掃描 {len(rels)} 個 HTML 頁面（indexable={INDEXABLE}，domain={DOMAIN}）\n')

    # 1. H1 恰 1 個
    report('每頁 H1 恰 1 個', [f'{r}: H1 有 {sum(1 for l, _ in p.headings if l == 1)} 個'
                              for r, p in parsed.items() if sum(1 for l, _ in p.headings if l == 1) != 1])

    # 2. 標題跳級
    probs = []
    for r, p in parsed.items():
        prev = 0
        for lvl, txt in p.headings:
            if prev and lvl > prev + 1:
                probs.append(f'{r}: h{prev} → h{lvl}「{txt[:30]}」')
            prev = lvl
    report('標題不跳級', probs)

    # 3. img alt/width/height（alt 可為空字串；width/height 須為正整數）
    probs = []
    for r, p in parsed.items():
        for d in p.imgs:
            src = d.get('src', '?').split('?')[0]
            miss = [k for k in ('alt', 'width', 'height') if k not in d]
            if miss:
                probs.append(f'{r}: {src} 缺 {"/".join(miss)}')
            bad = [f'{k}="{d[k]}"' for k in ('width', 'height') if k in d and not pos_int(d[k])]
            if bad:
                probs.append(f'{r}: {src} {"、".join(bad)} 不是正整數')
    report('img alt/width/height 齊全且寬高為正整數', probs)

    # 4a. fetchpriority=high 最多 1 張
    probs = []
    for r, p in parsed.items():
        n = sum(1 for d in p.imgs if d.get('fetchpriority', '').strip().lower() == 'high')
        n += sum(1 for d in p.link_tags if d.get('fetchpriority', '').strip().lower() == 'high')
        if n > 1:
            probs.append(f'{r}: fetchpriority=high 有 {n} 個')
    report('每頁 fetchpriority=high ≤ 1', probs)

    # 4b. 主圖必須 fetchpriority=high：商品詳情頁 img.pd-img、分類頁 .cat-hero-img img
    probs, checked = [], 0
    for r, p in parsed.items():
        for d in p.imgs:
            if r.startswith('products/') and 'pd-img' in d.get('class', '').split():
                kind = '商品主圖 .pd-img'
            elif 'cat-hero-img' in d['_anc']:
                kind = '分類主圖 .cat-hero-img img'
            else:
                continue
            checked += 1
            if d.get('fetchpriority', '').strip().lower() != 'high':
                probs.append(f'{r}: {kind} {d.get("src", "?").split("?")[0]} 缺 fetchpriority="high"')
    report('主圖 fetchpriority=high', probs, f'檢查 {checked} 張')

    # 5. 內部連結與錨點
    probs = []
    for r, p in parsed.items():
        seen = set()
        for tag, attr, u in p.links:
            if not u or u == '#' or is_external(u) or (tag, u) in seen:
                continue
            seen.add((tag, u))
            target, frag = resolve(r, to_local(u))
            if target is None:
                probs.append(f'{r}: <{tag} {attr}> {u} → 檔案不存在或超出網站根目錄')
            elif frag and target.endswith('.html'):
                if frag not in parsed.get(target, Page()).ids and target in parsed:
                    probs.append(f'{r}: {u} → {target} 找不到 id="{frag}"')
    report('內部連結與錨點存在', probs)

    # 6. 三個 no-cache meta（Expires 精確比對 0）
    probs = []
    for r, p in parsed.items():
        have = {m.get('http-equiv', '').strip().lower(): m.get('content', '').strip().lower()
                for m in p.metas if m.get('http-equiv')}
        miss = []
        if 'no-cache' not in have.get('cache-control', ''):
            miss.append('cache-control')
        if 'no-cache' not in have.get('pragma', ''):
            miss.append('pragma')
        if have.get('expires') != '0':
            miss.append('expires' + (f'（值為「{have["expires"]}」）' if 'expires' in have else ''))
        if miss:
            probs.append(f'{r}: 缺或錯 {", ".join(miss)}')
    report('三個 no-cache meta', probs)

    # 7. robots noindex（indexable=true 直接 FAIL：未經使用者明確同意不可公開）
    probs = []
    if INDEXABLE:
        probs.append('data/site.json: indexable=true —— 規定須維持 false，直到使用者明確說「全部完成、可以公開」')
    for r, p in parsed.items():
        rob = ' '.join(m.get('content', '').lower() for m in p.metas if m.get('name', '').lower() == 'robots')
        if 'noindex' not in rob:
            probs.append(f'{r}: robots meta 沒有 noindex')
    try:
        with open(os.path.join(ROOT, 'robots.txt'), encoding='utf-8') as f:
            if not re.search(r'^Disallow:\s*/\s*$', f.read(), re.M):
                probs.append('robots.txt: 沒有 Disallow: /')
    except OSError:
        probs.append('robots.txt: 檔案不存在')
    report('robots noindex（indexable 須為 false）', probs)

    # 8. canonical / og:url
    probs = []
    for r, p in parsed.items():
        want = DOMAIN + url_path(r)
        canon = [d.get('href', '') for d in p.link_tags if d.get('rel', '').lower() == 'canonical']
        ogurl = [m.get('content', '') for m in p.metas if m.get('property', '') == 'og:url']
        if r == '404.html':
            for u in canon + ogurl:
                if not u.startswith(DOMAIN + '/'):
                    probs.append(f'{r}: {u} 不是 {DOMAIN}')
            continue
        if len(canon) != 1:
            probs.append(f'{r}: canonical 有 {len(canon)} 個')
        elif canon[0] != want:
            probs.append(f'{r}: canonical {canon[0]} ≠ {want}')
        if len(ogurl) != 1:
            probs.append(f'{r}: og:url 有 {len(ogurl)} 個')
        elif ogurl[0] != want:
            probs.append(f'{r}: og:url {ogurl[0]} ≠ {want}')
    report('canonical / og:url 指向 ' + DOMAIN, probs)

    # 9. sitemap 與實際頁面一致（扣 404），用 ElementTree 解析
    probs, note = [], ''
    sm_path = os.path.join(ROOT, 'sitemap.xml')
    if not os.path.isfile(sm_path):
        probs.append('sitemap.xml: 檔案不存在')
    else:
        try:
            root_el = ET.parse(sm_path).getroot()
        except ET.ParseError as ex:
            probs.append(f'sitemap.xml: XML 結構錯誤：{ex}')
            root_el = None
        if root_el is not None:
            if local_name(root_el.tag) != 'urlset':
                probs.append(f'sitemap.xml: 根元素是 <{local_name(root_el.tag)}>，應為 <urlset>')
            locs = []
            for i, url_el in enumerate(root_el):
                if local_name(url_el.tag) != 'url':
                    probs.append(f'sitemap.xml: 第 {i + 1} 個子元素是 <{local_name(url_el.tag)}>，應為 <url>')
                    continue
                loc_els = [c for c in url_el if local_name(c.tag) == 'loc']
                if len(loc_els) != 1 or not (loc_els[0].text or '').strip():
                    probs.append(f'sitemap.xml: 第 {i + 1} 個 <url> 的 <loc> 數量為 {len(loc_els)} 或內容為空')
                    continue
                locs.append(loc_els[0].text.strip())
            sm = set(locs)
            if len(locs) != len(sm):
                probs.append(f'sitemap.xml: 有 {len(locs) - len(sm)} 個重複 URL')
            actual = {DOMAIN + url_path(r) for r in rels if r != '404.html'}
            probs += [f'sitemap 有但頁面不存在: {u}' for u in sorted(sm - actual)]
            probs += [f'頁面存在但 sitemap 沒有: {u}' for u in sorted(actual - sm)]
            note = f'sitemap {len(sm)} 筆／頁面 {len(actual)} 個（不含 404）'
    report('sitemap 與實際頁面一致', probs, note)

    # 10. 頁面實際引用的圖片 > 200KB 分級
    #     非 lazy（img 無 loading=lazy；<source> 依所屬 <picture> 的 img）> 200KB → FAIL
    #     lazy 商品介紹長圖（assets/catalog/detail/、assets/catalog/m/detail/）> 200KB → WARN（> 1MiB 高優先）
    #     其他 lazy 圖 > 200KB → FAIL
    refs = {}   # 檔案相對路徑 → {'eager': set(頁面), 'lazy': set(頁面)}
    for r, p in parsed.items():
        items = []
        for d in p.imgs:
            urls = ([d['src']] if d.get('src') else []) + srcset_urls(d.get('srcset', ''))
            items += [(u, d['_lazy']) for u in urls]
        for d in p.sources:
            items += [(u, d.get('_lazy', False)) for u in srcset_urls(d.get('srcset', ''))]
        for u, lazy in items:
            if not u or is_external(u):
                continue
            target, _ = resolve(r, to_local(u))   # 依引用頁面解析相對路徑，且限制在網站根目錄內
            if target is None:
                continue                          # 不存在／越界由「內部連結」檢查回報
            refs.setdefault(target, {'eager': set(), 'lazy': set()})['lazy' if lazy else 'eager'].add(r)
    fails, warns_hi, warns = [], [], []
    for target, ref in refs.items():
        size = os.path.getsize(os.path.join(ROOT, target))
        if size <= IMG_LIMIT:
            continue
        n = len(ref['eager'] | ref['lazy'])
        line = f'{target}  {size / 1024:.0f} KB（{n} 頁引用）'
        if ref['eager']:
            fails.append((0, -size, f'[非 lazy] {line}'))
        elif target.startswith(DETAIL_PREFIXES):
            if size > IMG_HIGH:
                warns_hi.append((-size, f'[lazy｜介紹長圖｜高優先 >1MiB] {line}'))
            else:
                warns.append((-size, f'[lazy｜介紹長圖] {line}'))
        else:
            fails.append((1, -size, f'[lazy] {line}'))
    report('引用圖片 ≤ 200KB', [x[-1] for x in sorted(fails)],
           f'介紹長圖 WARN {len(warns_hi) + len(warns)} 張（其中高優先 {len(warns_hi)}）' if warns_hi or warns else '',
           warns=[x[-1] for x in sorted(warns_hi)] + [x[-1] for x in sorted(warns)])

    # 11. JSON-LD 可解析
    probs = []
    total = 0
    for r, p in parsed.items():
        for i, txt in enumerate(p.ldjson):
            total += 1
            try:
                json.loads(txt)
            except ValueError as ex:
                probs.append(f'{r}: 第 {i + 1} 段 JSON-LD 解析失敗：{ex}')
    report('JSON-LD 可解析', probs, f'共 {total} 段')

    # ---------- 輸出 ----------
    counts = {'PASS': 0, 'WARN': 0, 'FAIL': 0}

    def show(items, tag=''):
        shown = items if limit == 0 else items[:limit]
        for x in shown:
            print(f'    - {tag}{x}')
        if len(items) > len(shown):
            print(f'    …其餘 {len(items) - len(shown)} 筆（用 --limit 0 顯示全部）')

    for name, problems, warns_, note in RESULTS:
        status = 'FAIL' if problems else ('WARN' if warns_ else 'PASS')
        counts[status] += 1
        extra = []
        if problems:
            extra.append(f'FAIL {len(problems)} 筆')
        if warns_:
            extra.append(f'WARN {len(warns_)} 筆')
        print(f'[{status}] {name}' + (f'（{note}）' if note else '') + (('：' + '，'.join(extra)) if extra else ''))
        show(problems)
        show(warns_, 'WARN ')
    print(f'\n結果：{counts["PASS"]} PASS／{counts["WARN"]} WARN／{counts["FAIL"]} FAIL')
    return 1 if counts['FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main())
