#!/usr/bin/env python3
"""
Download every remote image referenced by the site into assets/img/remote/
and rewrite the pages to use the local copies.

Run once from the site's root folder (the one containing index.html):
    python3 localize_images.py
Needs Python 3.8+ and an internet connection. No extra packages.
"""
import os, re, hashlib, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'assets', 'img', 'remote')
os.makedirs(OUT, exist_ok=True)
IMG_RE = re.compile(r'(<img\b[^>]*?\bsrc=")(https?://[^"]+)(")', re.I)
cache = {}

def local_name(url):
    path = urllib.parse.urlparse(url).path
    base = os.path.basename(path) or 'image'
    base = re.sub(r'[^A-Za-z0-9._-]+', '-', base)
    return hashlib.sha1(url.encode()).hexdigest()[:8] + '-' + base

def fetch(url):
    if url in cache: return cache[url]
    name = local_name(url); dest = os.path.join(OUT, name)
    if not os.path.exists(dest):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (bitfari-localizer)'})
            with urllib.request.urlopen(req, timeout=30) as r, open(dest, 'wb') as f:
                f.write(r.read())
            print('  saved', name)
        except Exception as e:
            print('  FAILED', url, '-', e); cache[url] = None; return None
    cache[url] = name; return name

changed = 0
for dirpath, _, files in os.walk(ROOT):
    if os.sep + 'assets' in dirpath: continue
    for fn in files:
        if not fn.endswith('.html'): continue
        p = os.path.join(dirpath, fn)
        html = open(p, encoding='utf-8').read()
        depth = os.path.relpath(dirpath, ROOT).count(os.sep) + (0 if os.path.relpath(dirpath, ROOT) == '.' else 1)
        prefix = '../' * depth
        def rep(m):
            name = fetch(m.group(2))
            return m.group(0) if not name else f'{m.group(1)}{prefix}assets/img/remote/{name}{m.group(3)}'
        new = IMG_RE.sub(rep, html)
        if new != html:
            open(p, 'w', encoding='utf-8').write(new); changed += 1
            print('updated', os.path.relpath(p, ROOT))
print(f'Done. {changed} page(s) updated; images are in assets/img/remote/')
