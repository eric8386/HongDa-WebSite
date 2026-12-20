#!/usr/bin/env python3
"""產生每頁專屬分享圖（og:image）：服務主圖 → og-svc-<slug>-v1.jpg、文章封面 → og-cover-<slug>-v1.jpg。

用法：python3 tools/make_og.py   （需要 Pillow；新增或更換服務圖／文章封面後執行，build 不會自動做）
輸出到 assets/img/，寬 1200px、JPEG，盡量壓在 300KB 以內。build.py 偵測到檔案存在才會使用。
"""
import json, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'img')
W, LIMIT = 1200, 300 * 1024

def load(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f:
        return json.load(f)

def convert(src, dst):
    im = Image.open(os.path.join(ROOT, src.lstrip('/')))
    im = im.convert('RGB')
    if im.width != W:
        im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    for q in (82, 76, 70, 64, 58):
        im.save(dst, 'JPEG', quality=q, optimize=True, progressive=True)
        if os.path.getsize(dst) <= LIMIT:
            break
    return im.size, os.path.getsize(dst)

def main():
    jobs = []
    for s in load('services.json'):
        src = s.get('heroImage') or s.get('image')
        if src: jobs.append((src, s.get('og') or f'og-svc-{s["slug"]}-v1.jpg'))
    for x in load('articles.json'):
        if x.get('cover'): jobs.append((x['cover'], f'og-cover-{x["slug"]}-v1.jpg'))
    for src, name in jobs:
        try:
            (w, h), size = convert(src, os.path.join(OUT, name))
            print(f'{name}\t{w}x{h}\t{size // 1024} KB')
        except OSError as err:
            print(f'略過 {src}：{err}', file=sys.stderr)

if __name__ == '__main__':
    main()
