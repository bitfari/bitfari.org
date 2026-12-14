#!/usr/bin/env python3
"""Builds the redesigned bitfari.org as a static site into ./dist"""
import os, re, json, shutil, html
from urllib.parse import urlparse, parse_qs
import markdown
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, 'dist')
CONTENT = os.path.join(HERE, 'content')

def read(n): return open(os.path.join(HERE, n), encoding='utf-8').read()

# ------------------------------------------------------------------ navigation
EXT = 'ext:'
GROUPS = [
  ('Get started', 'get-started', [('What is Bitfari?', 'what-is-bitfari'), ('Tutorials', 'tutorials'), ('Fari token – tokenomics', 'fari-token-tokenomics'), ('Fari token technical details', 'fari-token-tech'), ('Wallets', 'wallets')]),
  ('About', 'about', [('About the Foundation', 'about'), ('Contact us', 'pages/contact-us/contact'), ('Members of', 'members-of'), ('Listings', 'listings'), ('Press', 'press'), ('Interviews and events', 'interviews-and-events'), ('Presentations', 'presentations'), ('Tech and partners', 'tech-and-partners'), ('Compliance', 'compliance'), ('Trademark policy', 'trademark-policy')]),
  ('Learn', 'learn', [('Learn', 'learn-2'), ('Coupon coins', 'coupon-coins'), ('Networks', 'networks'), ('Lightpaper', 'lightpaper'), ('Whitepaper', 'whitepaper')]),
  ('Developers', 'developers', [('Network status', EXT + 'https://bitfari.net/'), ('Developer Central', 'developers'), ('Whitepaper', 'whitepaper'), ('Bug bounty program', 'bug-bounty-program'), ('GitHub repos', EXT + 'https://github.com/bitfari')]),
  ('Operators', 'operators', [('Operator Central', 'operators'), ('Get started', 'get-started'), ('Supported screens', 'supported-screens'), ('Networks', 'networks')]),
  ('Marketers', 'marketers', [('Smart billboards in the US', 'smat-billboards-in-the-us'), ('Smart billboards in Canada', 'smart-billboards-in-canada'), ('Supported screens', 'supported-screens'), ('Projection fraud', 'projection-fraud'), ('Advertiser fraud', 'advertiser-fraud'), ('Mobile ad fraud', 'mobile-ad-fraud'), ('Preventing auditor fraud', 'preventing-auditor-fraud')]),
  ('News', 'news', [('Latest news', 'news'), ('Presentations', 'presentations'), ('Interviews and events', 'interviews-and-events')]),
  ('Community', 'community', [('Ambassadors', 'ambassadors'), ('Mail list', 'maillist'), ('Memes', 'memes'), ('Asset gallery', 'asset-gallery'), ('Discord', EXT + 'https://discord.gg/qC7F6BR9Bf'), ('Telegram', EXT + 'https://t.me/bitfari'), ('Reddit', EXT + 'https://www.reddit.com/r/Bitfari/'), ('BitcoinTalk', EXT + 'https://bitcointalk.org/index.php?topic=5344556.0')]),
]

# ------------------------------------------------------------------ content
def load_pages():
    pages = {}
    for dirpath, _, files in os.walk(CONTENT):
        for f in files:
            if not f.endswith('.md'): continue
            raw = open(os.path.join(dirpath, f), encoding='utf-8').read()
            m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
            meta, body = {}, raw
            if m:
                for line in m.group(1).split('\n'):
                    if ':' in line:
                        k, v = line.split(':', 1); meta[k.strip()] = v.strip()
                body = m.group(2)
            slug = os.path.relpath(os.path.join(dirpath, f), CONTENT)[:-3].replace(os.sep, '/')
            meta['slug'] = slug; meta['body'] = body
            pages[slug] = meta
    return pages

PAGES = load_pages()

def link(url, root):
    """Map bitfari.org URLs to local pages when we have them."""
    if url.startswith(EXT): return url[len(EXT):]
    if not re.match(r'^https?://', url):
        # slug given directly
        if url in PAGES: return f'{root}{url}/index.html'
        return url
    u = urlparse(url)
    if u.netloc not in ('bitfari.org', 'www.bitfari.org'): return url
    if 'post_type' in parse_qs(u.query) and 'news' in PAGES: return f'{root}news/index.html' + (('#' + u.fragment) if u.fragment else '')
    path = u.path.strip('/')
    frag = ('#' + u.fragment) if u.fragment else ''
    if path == '': return f'{root}index.html{frag}'
    if path in PAGES: return f'{root}{path}/index.html{frag}'
    return url

def rewrite_links(markup, root):
    def rep(m):
        return f'{m.group(1)}="{html.escape(link(html.unescape(m.group(2)), root), quote=True)}"'
    return re.sub(r'\b(href)="([^"]+)"', rep, markup)

# ------------------------------------------------------------------ chrome
CHEV = '<svg width="12" height="12" viewBox="0 0 16 16" fill="none" style="stroke:var(--muted)" stroke-width="1.8" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>'

def header(root, current_group=None):
    items = []
    for label, landing, sub in GROUPS:
        links = []
        slugs = [s for _, s in sub]
        if landing in PAGES and landing not in slugs:
            links.append(f'<a href="{link(landing, root)}">{html.escape(label)} overview</a>')
        for t, s in sub:
            if s.startswith(EXT) or s in PAGES:
                links.append(f'<a href="{link(s, root)}">{html.escape(t)}</a>')
        cur = ' class="current"' if label == current_group else ''
        items.append(f'    <li{cur}><button aria-expanded="false">{html.escape(label)}{CHEV}</button>\n      <div class="drop">{"".join(links)}</div></li>')
    return f'''<header class="nav" id="nav">
  <a class="brand" href="{root}index.html" aria-label="Bitfari home">
    <img src="{root}assets/img/logo.png" alt="Bitfari logo" width="32" height="30" style="display:block">
    <span>bitfari</span>
  </a>
  <ul class="menu" id="menu">
{chr(10).join(items)}
  </ul>
  <div class="spacer"></div>
  <div class="search">
    <svg width="16" height="16" viewBox="0 0 16 16" fill="none" style="stroke:var(--muted)" stroke-width="1.6" aria-hidden="true"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg>
    <input type="search" id="q" placeholder="Search the site…" aria-label="Search Bitfari" autocomplete="off">
    <span class="kbd">/</span>
    <div class="search-results" id="searchResults" hidden></div>
  </div>
  <button class="theme-toggle" id="themeToggle" type="button" aria-label="Switch to light mode" title="Switch to light mode">
    <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
    <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/></svg>
  </button>
  <a class="btn btn-ghost btn-sm" href="https://land.bitfari.com/">Launch app</a>
  <button class="burger" id="burger" aria-label="Open menu" aria-expanded="false">
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" style="stroke:var(--text)" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
  </button>
</header>'''

LOGO_DATA_RE = re.compile(r'data:image/png;base64,[A-Za-z0-9+/=]+')

def footer(root):
    f = read('partials_footer.html')
    f = LOGO_DATA_RE.sub(root + 'assets/img/logo.png', f)
    return rewrite_links(f, root)

def cta(root):
    return f'''<section class="cta fx-host">
  <div class="fx" aria-hidden="true"><canvas class="field" data-mode="leave"></canvas></div>
  <div class="fx fx-scrim" aria-hidden="true"></div>
  <div class="eyebrow">context-based advertising</div>
  <h2>Customize the city to your liking.</h2>
  <p>Open the app to win prizes, save money and share your message with the world.</p>
  <div class="row">
    <a class="btn btn-primary" href="{link('get-started', root)}">Get started</a>
    <a class="btn btn-ghost" href="{link('what-is-bitfari', root)}">Discover the app</a>
  </div>
</section>'''

def head(root, title, desc):
    return f'''<!doctype html>
<html lang="en" data-root="{root}">
<head>
<meta charset="utf-8">
<script src="{root}assets/js/theme-init.js"></script>
<meta name="theme-color" content="#071019">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="icon" href="{root}assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Mona+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="{root}assets/css/style.css">
<script src="{root}assets/js/search-index.js" defer></script>
<script src="{root}assets/js/main.js" defer></script>
<script src="{root}assets/js/field.js" defer></script>
</head>
<body>
'''

# ------------------------------------------------------------------ pages
def group_of(slug):
    for label, landing, sub in GROUPS:
        if slug == landing or slug in [s for _, s in sub]:
            return label, landing, sub
    return None, None, []

def shortcodes(body):
    def yt(m):
        vid = m.group(1)
        return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?rel=0" '
                f'title="Bitfari video" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')
    def pl(m):
        lid = m.group(1)
        return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/videoseries?list={lid}" '
                f'title="Bitfari tutorial playlist" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>')
    body = re.sub(r'^@youtube (\S+)\s*$', yt, body, flags=re.M)
    body = re.sub(r'^@playlist (\S+)\s*$', pl, body, flags=re.M)
    return body

def render_md(body, root=''):
    md = markdown.Markdown(extensions=['extra', 'sane_lists', 'toc'])
    out = md.convert(shortcodes(body))
    soup = BeautifulSoup(out, 'html.parser')
    for img in soup.find_all('img'):
        if img.get('src', '').startswith('assets/'): img['src'] = root + img['src']
        img['loading'] = 'lazy'; img['decoding'] = 'async'
        if not img.get('alt'): img['alt'] = ''
    for t in soup.find_all('table'):
        wrap = soup.new_tag('div', attrs={'class': 'table-wrap'}); t.wrap(wrap)
    for a in soup.find_all('a', href=True):
        if a['href'].startswith('assets/'): a['href'] = root + a['href']
        if re.match(r'^https?://', a['href']) and urlparse(a['href']).netloc not in ('bitfari.org', 'www.bitfari.org'):
            a['rel'] = 'noopener'
    return str(soup)

def plain(md_body):
    t = re.sub(r'!\[[^\]]*\]\([^)]*\)', ' ', md_body)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'[#*_>`|-]+', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()

def inner_page(p):
    slug = p['slug']
    depth = slug.count('/') + 1
    root = '../' * depth
    label, landing, sub = group_of(slug)
    section = p.get('section') or label or 'Bitfari'
    title = p.get('title', slug)
    lede = p.get('lede', '')
    body = rewrite_links(render_md(p['body'], root), root)

    side = ''
    if sub:
        links = []
        if landing in PAGES and landing not in [s for _, s in sub]:
            cls = ' aria-current="page"' if landing == slug else ''
            links.append(f'<a href="{link(landing, root)}"{cls}>{html.escape(label)} overview</a>')
        for t, s in sub:
            if s.startswith(EXT) or s in PAGES:
                cls = ' aria-current="page"' if s == slug else ''
                ext = ' <span aria-hidden="true">↗</span>' if s.startswith(EXT) else ''
                links.append(f'<a href="{link(s, root)}"{cls}>{html.escape(t)}{ext}</a>')
        side = f'<nav class="side" aria-label="{html.escape(label)} pages"><div class="side-title">{html.escape(label)}</div>{"".join(links)}</nav>'

    source = 'https://bitfari.org/' + ('?post_type=post' if slug == 'news' else slug + '/')
    out = head(root, f'{title} — Bitfari', p.get('description', lede or title))
    out += header(root, label) + '\n<main>\n'
    out += f'''<section class="page-hero fx-host">
  <div class="fx" aria-hidden="true"><canvas class="field" data-mode="arrive"></canvas></div>
  <div class="fx fx-scrim" aria-hidden="true"></div>
  <div class="wrap page-hero-inner">
    <nav class="crumbs mono" aria-label="Breadcrumb"><a href="{root}index.html">bitfari</a><span>/</span>{f'<a href="{link(landing, root)}">{html.escape(section.lower())}</a><span>/</span>' if landing in PAGES and landing != slug else ''}<span aria-current="page">{html.escape(slug.split('/')[-1])}</span></nav>
    <h1>{html.escape(title)}</h1>
    {f'<p class="lede">{html.escape(lede)}</p>' if lede else ''}
  </div>
</section>
<div class="wrap page-body{' no-side' if not side else ''}">
  {side}
  <article class="prose">
{body}
  </article>
</div>
'''
    out += cta(root) + '\n</main>\n\n' + footer(root) + '\n</body>\n</html>\n'
    return out

def home_page():
    root = ''
    s = read('partials_home_main.html')
    s = LOGO_DATA_RE.sub('assets/img/logo.png', s)
    s = rewrite_links(s, root)
    out = head(root, 'Bitfari — The advertising network that runs on every screen',
               'Any screen. Any OS. Any location. Set up a screen and earn today, or reach wider for pennies on the dollar.')
    out += header(root) + '\n' + s + '\n\n' + footer(root) + '\n</body>\n</html>\n'
    return out

# ------------------------------------------------------------------ build
def build():
    if os.path.exists(DIST): shutil.rmtree(DIST)
    os.makedirs(os.path.join(DIST, 'assets/css')); os.makedirs(os.path.join(DIST, 'assets/js')); os.makedirs(os.path.join(DIST, 'assets/img'))
    shutil.copy(os.path.join(HERE, 'logo.png'), os.path.join(DIST, 'assets/img/logo.png'))
    shutil.copy(os.path.join(HERE, 'logo.png'), os.path.join(DIST, 'assets/img/favicon.png'))
    css = read('partials_css.css') + '\n' + read('inner.css')
    open(os.path.join(DIST, 'assets/css/style.css'), 'w').write(css.strip() + '\n')
    open(os.path.join(DIST, 'assets/js/theme-init.js'), 'w').write(read('partials_theme_init.js').strip() + '\n')
    open(os.path.join(DIST, 'assets/js/main.js'), 'w').write(read('partials_main.js').strip() + '\n')
    open(os.path.join(DIST, 'assets/js/field.js'), 'w').write(read('partials_field.js').strip() + '\n')

    index = [{'u': 'index.html', 't': 'Home', 's': 'Bitfari', 'x': 'advertising network any screen any os any location screen operators advertisers auditors fari token message boards analytics'}]
    for slug, p in sorted(PAGES.items()):
        d = os.path.join(DIST, slug); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(inner_page(p))
        label = group_of(slug)[0] or p.get('section', '')
        index.append({'u': f'{slug}/index.html', 't': p.get('title', slug), 's': label, 'x': plain(p.get('lede', '') + ' ' + p['body'])[:2500]})
    open(os.path.join(DIST, 'index.html'), 'w').write(home_page())
    open(os.path.join(DIST, 'assets/js/search-index.js'), 'w').write('window.BITFARI_SEARCH=' + json.dumps(index, ensure_ascii=False) + ';\n')
    open(os.path.join(DIST, '404.html'), 'w').write(inner_page({'slug': '404', 'title': 'Page not found', 'lede': 'That page doesn’t exist, or it moved.', 'body': 'Try the search box above, or head back to the [home page](https://bitfari.org/).'}).replace('../', '/'))
    print(f'Built {len(PAGES)} content pages + home into {DIST}')

if __name__ == '__main__':
    build()
