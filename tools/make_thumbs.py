#!/usr/bin/env python3
"""為商品主圖產生縮圖（macOS sips）。

assets/catalog/<路徑>.jpg|png（不含 thumb/、m/、detail/ 底下的檔案）
  → assets/catalog/thumb/<相同路徑>.jpg（長邊 640px）

build.py 的 img_html() 看到對應的縮圖就改用縮圖（商品卡片、列表等）；
沒有縮圖時直接用原圖。原圖長邊不到 640px 的就照原尺寸轉存，不放大。
已存在且比原圖新的縮圖會略過；原圖被刪掉的縮圖會一併清掉。
新增或更換商品主圖後執行：python3 tools/make_thumbs.py
"""
import os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets', 'catalog')
DST = os.path.join(SRC, 'thumb')
SKIP = {'thumb', 'm', 'detail'}
SIZE = 640


def long_side(f):
    o = subprocess.run(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', f],
                       capture_output=True, text=True).stdout
    n = [int(x) for x in re.findall(r'pixel(?:Width|Height): (\d+)', o)]
    return max(n) if n else 0


made = kept = removed = 0
wanted = set()
for base, dirs, files in os.walk(SRC):
    if base == SRC:
        dirs[:] = [d for d in dirs if d not in SKIP]
    dirs.sort()
    for fn in sorted(files):
        if not fn.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue
        src = os.path.join(base, fn)
        rel = os.path.relpath(src, SRC)
        out = os.path.join(DST, os.path.splitext(rel)[0] + '.jpg')
        wanted.add(out)
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src):
            kept += 1
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        cmd = ['sips', '-s', 'format', 'jpeg']
        if long_side(src) > SIZE:
            cmd += ['-Z', str(SIZE)]
        subprocess.run(cmd + [src, '--out', out], capture_output=True, check=True)
        made += 1

if os.path.isdir(DST):
    for base, _, files in os.walk(DST, topdown=False):
        for fn in files:
            f = os.path.join(base, fn)
            if f not in wanted and not fn.startswith('.'):
                os.remove(f)
                removed += 1
        if base != DST and not os.listdir(base):
            os.rmdir(base)

print(f'thumbnails: {made} made, {kept} up to date, {removed} removed')
