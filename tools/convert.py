"""Convert the original WordPress (Salient) page HTML into clean content blocks
and render them with the new site's classic templates."""
import json, re, os, sys, html as H
from collections import Counter
from bs4 import BeautifulSoup, NavigableString, Tag

DATA, ROOT = sys.argv[1], sys.argv[2]
SITE = 'https://chingtienfoundation.com'
pages = json.load(open(DATA))

# ---------- link mapping ----------
POST_SLUG = {
    'meet-our-foundations-new-scholars': '/news/new-scholars/',
    'ching-tien-receives-meritorious-service-medal': '/news/meritorious-service-medal/',
}
PAGE_MAP = {
    '': '/', 'about': '/about/', 'our-history': '/our-history/', 'history': '/our-history/',
    'programs': '/programs/', 'impact': '/impact/', 'contact': '/contact/', 'founder': '/founder/',
    'team': '/team/', 'news': '/news/', 'masters': '/masters/', 'undergraduate': '/undergraduate/',
    'masters-program-scholars': '/masters/', 'undergraduate-program-scholars': '/undergraduate/',
    'masters-program-alumni': '/masters-alumni/', 'undergraduate-program-alumni': '/undergraduate-alumni/',
    'scholars': '/masters/',
}
POSTS = [k.strip('/') for k, v in pages.items() if v['status'] == 200 and '/' not in k.strip('/')
         and k.strip('/') not in PAGE_MAP]

def map_link(href):
    if not href: return href
    m = re.match(r'^(?:https?://(?:www\.)?chingtienfoundation\.com)?/([^?#]*?)/?(#.*)?$', href)
    if not m or href.startswith('#') or 'wp-content' in href: return href
    slug = m.group(1)
    if slug in PAGE_MAP: return PAGE_MAP[slug] + (m.group(2) or '')
    if slug in POST_SLUG: return POST_SLUG[slug]
    if slug in POSTS: return f'/news/{slug}/'
    return href

# ---------- helpers ----------
def img_src(img):
    for a in ('data-nectar-img-src', 'data-src', 'src'):
        v = img.get(a)
        if v and not v.startswith('data:'): return v
    ss = img.get('data-nectar-img-srcset') or img.get('srcset') or ''
    return ss.split(' ')[0] if ss else None

def clean_inline(node):
    """Return sanitized inline HTML for a text element."""
    out = []
    for c in node.children:
        if isinstance(c, NavigableString):
            out.append(H.escape(str(c), quote=False)); continue
        if not isinstance(c, Tag): continue
        n = c.name
        if n == 'br': out.append('<br>')
        elif n in ('strong', 'b'):
            inner = clean_inline(c)
            out.append(f'<strong>{inner}</strong>' if inner.strip() else inner)
        elif n in ('em', 'i'):
            if 'icon' in ' '.join(c.get('class', [])): continue
            inner = clean_inline(c)
            out.append(f'<em>{inner}</em>' if inner.strip() else inner)
        elif n == 'a':
            href = map_link(c.get('href', ''))
            inner = clean_inline(c)
            if not inner.strip(): continue
            ext = ' target="_blank" rel="noopener"' if href.startswith('http') and 'chingtienfoundation.com' not in href else ''
            out.append(f'<a href="{H.escape(href)}"{ext}>{inner}</a>')
        elif n in ('img', 'script', 'style', 'svg'): continue
        else: out.append(clean_inline(c))
    s = ''.join(out)
    s = re.sub(r'(\s*<br>\s*)+$', '', re.sub(r'^(\s*<br>\s*)+', '', s))
    return re.sub(r'\s+', ' ', s).strip()

SKIP_CLASSES = ('nectar-sharing', 'nectar-social', 'blog_next_prev_buttons', 'nectar-love', 'divider-wrap',
                'wpb_tabs_nav', 'tabbed', 'row-bg-wrap', 'column-bg-overlay-wrap', 'nectar-post-grid-filters')

def blocks_of(node):
    """Walk a container and return a flat list of content blocks."""
    out = []
    for c in node.children:
        if not isinstance(c, Tag): continue
        cls = ' '.join(c.get('class', []))
        if any(k in cls for k in SKIP_CLASSES) and 'wpb_tab ' not in cls + ' ': continue
        n = c.name
        if n in ('script', 'style', 'noscript'): continue
        if 'wpb_row' in cls:
            out.append(('row', row_of(c))); continue
        if 'wpb_tab' in cls.split():
            title = c.get('id', '').replace('tab-', '').replace('-', ' ').strip().capitalize()
            out.append(('tab', title, blocks_of(c))); continue
        if 'nectar_single_testimonial' in cls:
            q = c.select_one('p, .testimonial-content') or c
            name = c.select_one('.wrap span, .title, .testimonial-name')
            out.append(('quote', clean_inline(q), name.get_text(' ', strip=True) if name else '')); continue
        if 'nectar-split-heading' in cls:
            t = c.get_text(' ', strip=True)
            if t: out.append(('h', 2, H.escape(t)))
            continue
        if 'nectar-cta' in cls or 'nectar-button' in cls or (n == 'a' and 'nectar-button' in cls):
            a = c if n == 'a' else c.find('a')
            if a and a.get_text(strip=True):
                out.append(('btn', map_link(a.get('href', '')), a.get_text(' ', strip=True)))
            continue
        if 'nectar_video_lightbox' in cls or 'nectar-video-box' in cls:
            a = c.find('a', href=True)
            if a: out.append(('video', a['href']))
            continue
        if n == 'iframe':
            out.append(('embed', c.get('src') or c.get('data-src'))); continue
        if n == 'video':
            s = c.find('source'); out.append(('video', (s and s.get('src')) or c.get('src'))); continue
        if n == 'audio':
            s = c.find('source'); out.append(('audio', (s and s.get('src')) or c.get('src'))); continue
        if n == 'img':
            s = img_src(c)
            if s and 'gravatar' not in s:
                out.append(('img', s, c.get('alt', ''), int(c.get('width') or 0), int(c.get('height') or 0)))
            continue
        if n in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            t = clean_inline(c)
            if t: out.append(('h', int(n[1]), t))
            continue
        if n == 'p':
            if c.find('img') or c.find('iframe'):
                out.extend(blocks_of(c))
            t = clean_inline(c)
            if t:
                style = c.get('style', '')
                bold = 'vc_custom_heading' in cls and 'font-weight:600' in style.replace(' ', '')
                big = 'vc_custom_heading' in cls and re.search(r'font-size:\s*(2[4-9]|[3-9]\d)px', style)
                out.append(('p', f'<strong>{t}</strong>' if bold and '<strong>' not in t else t, 'lead' if big else ''))
            continue
        if n in ('ul', 'ol'):
            items = [clean_inline(li) for li in c.find_all('li', recursive=False)]
            items = [i for i in items if i]
            if items: out.append(('list', n, items))
            continue
        if n == 'blockquote':
            t = ' '.join(clean_inline(p) for p in (c.find_all('p') or [c]))
            if t: out.append(('quote', t, ''))
            continue
        if n == 'table':
            out.append(('raw', str(c))); continue
        out.extend(blocks_of(c))
    return out

def row_of(row):
    cols = []
    wrap = row.find(class_=re.compile(r'row_col_wrap')) or row
    for col in wrap.find_all(class_='wpb_column', recursive=False) or [wrap]:
        m = re.search(r'vc_col-sm-(\d+)', ' '.join(col.get('class', [])))
        cols.append((int(m.group(1)) if m else 12, blocks_of(col)))
    return cols

def flatten(blocks):
    """Turn nested rows into a simple sequence of sections the templates understand."""
    out = []
    for b in blocks:
        if b[0] == 'tab':
            inner = flatten(b[2])
            firsth = next((x for x in inner if x[0] == 'h'), None)
            same = firsth and re.sub(r'\W', '', re.sub('<[^>]+>', '', firsth[2])).lower() == re.sub(r'\W', '', b[1]).lower()
            if b[1] and not same: out.append(('h', 2, H.escape(b[1])))
            out.extend(inner); continue
        if b[0] != 'row': out.append(b); continue
        cols = [(w, flatten(bl)) for w, bl in b[1]]
        cols = [(w, bl) for w, bl in cols if bl]
        if not cols: continue
        if len(cols) == 1: out.extend(cols[0][1]); continue
        def as_imgs(bl):
            r = []
            for x in bl:
                if x[0] == 'img': r.append(x)
                elif x[0] == 'gallery': r.extend(x[1])
                else: return None
            return r
        img_only = [as_imgs(bl) is not None for w, bl in cols]
        if all(img_only):
            out.append(('gallery', [x for w, bl in cols for x in as_imgs(bl)])); continue
        if len(cols) == 2 and any(img_only) and not all(img_only):
            side = 'left' if img_only[0] else 'right'
            imgs = as_imgs(cols[0][1]) if img_only[0] else as_imgs(cols[1][1])
            text = cols[1][1] if img_only[0] else cols[0][1]
            out.append(('media', side, imgs, text)); continue
        out.append(('cols', [bl for w, bl in cols]))
    # merge consecutive single images into galleries
    merged = []
    for b in out:
        if b[0] == 'img' and merged and merged[-1][0] == 'img':
            merged[-1] = ('gallery', [merged[-1], b])
        elif b[0] == 'img' and merged and merged[-1][0] == 'gallery':
            merged[-1][1].append(b)
        else: merged.append(b)
    return merged

# ---------- rendering ----------
def is_portrait_small(b):
    return b[3] and b[3] <= 360

def r_img(b, cls=''):
    alt = H.escape(b[2] or '')
    return f'<img src="{H.escape(b[1])}" alt="{alt}" loading="lazy"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>'

def yt_embed(url):
    m = re.search(r'(?:youtube\.com/(?:watch\?v=|embed/)|youtu\.be/)([\w-]{11})', url or '')
    if m: return f'https://www.youtube-nocookie.com/embed/{m.group(1)}'
    m = re.search(r'vimeo\.com/(?:video/)?(\d+)', url or '')
    if m: return f'https://player.vimeo.com/video/{m.group(1)}'
    return None

def render(blocks, ctx='article'):
    o = []
    for b in blocks:
        t = b[0]
        if t == 'h':
            lvl = 2 if b[1] <= 2 else 3
            o.append(f'<h{lvl}>{b[2]}</h{lvl}>')
        elif t == 'p':
            o.append(f'<p class="lead-p">{b[1]}</p>' if b[2] == 'lead' else f'<p>{b[1]}</p>')
        elif t == 'list':
            o.append(f'<{b[1]}>' + ''.join(f'<li>{i}</li>' for i in b[2]) + f'</{b[1]}>')
        elif t == 'quote':
            cite = f'<cite>{H.escape(b[2])}</cite>' if b[2] else ''
            o.append(f'<blockquote class="content-quote"><p>{b[1]}</p>{cite}</blockquote>')
        elif t == 'img':
            o.append(f'<figure class="content-img{" small" if is_portrait_small(b) else ""}">{r_img(b)}</figure>')
        elif t == 'gallery':
            n = len(b[1])
            o.append(f'<div class="content-gallery g{min(n, 4)}">' + ''.join(f'<figure>{r_img(x)}</figure>' for x in b[1]) + '</div>')
        elif t == 'media':
            imgs = ''.join(r_img(x) for x in b[2])
            o.append(f'<div class="media-row img-{b[1]}"><div class="media-img">{imgs}</div><div class="media-text">{render(b[3], ctx)}</div></div>')
        elif t == 'cols':
            o.append(f'<div class="content-cols c{min(len(b[1]), 4)}">' + ''.join(f'<div>{render(c, ctx)}</div>' for c in b[1]) + '</div>')
        elif t == 'btn':
            o.append(f'<p><a class="btn btn-outline-dark" href="{H.escape(b[1])}">{H.escape(b[2])}</a></p>')
        elif t in ('embed', 'video'):
            e = yt_embed(b[1])
            if e: o.append(f'<div class="video-embed"><iframe src="{e}" title="Video" allowfullscreen loading="lazy"></iframe></div>')
            elif b[1] and re.search(r'\.(mp4|webm)$', b[1]): o.append(f'<video class="content-video" controls src="{H.escape(b[1])}"></video>')
            elif b[1]: o.append(f'<p><a class="btn btn-outline-dark" href="{H.escape(b[1])}" target="_blank" rel="noopener">Watch the video</a></p>')
        elif t == 'audio':
            o.append(f'<audio controls src="{H.escape(b[1])}"></audio>')
        elif t == 'raw':
            o.append(b[1])
    return '\n'.join(o)

# ---------- shared chrome from the homepage ----------
idx = open(f'{ROOT}/index.html').read()
head_fonts = re.search(r'<link rel="preconnect".*?rel="stylesheet">\n  <link rel="stylesheet" href="style.css">', idx, re.S).group(0).replace('href="style.css"', 'href="/style.css"')
header = re.search(r'  <header class="nav".*?</header>', idx, re.S).group(0).replace('href="#top"', 'href="/"')
footer = re.sub(r'href="#(\w+)"', r'href="/#\1"', re.search(r'  <section class="donate".*?</footer>', idx, re.S).group(0))

def doc(title, desc, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{H.escape(title)} – Ching Tien Foundation for Women</title>
  <meta name="description" content="{H.escape(desc[:160])}">
  {head_fonts}
</head>
<body class="article-page">

{header}

{body}

{footer}

</body>
</html>
'''

def write(path, content):
    os.makedirs(os.path.join(ROOT, path.strip('/')), exist_ok=True)
    open(os.path.join(ROOT, path.strip('/'), 'index.html'), 'w').write(content)

def page_blocks(key):
    s = BeautifulSoup(pages[key]['html'], 'lxml')
    for sel in SKIP_CLASSES:
        for e in s.select('.' + sel): e.decompose()
    main = s.select_one('.post-content') or s.select_one('.main-content') or s.body
    return flatten(blocks_of(main))

DATE_ONLY = re.compile(r'^\s*((January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2},\s*)?20\d\d)\s*$')
def first_text(blocks):
    for b in blocks:
        if b[0] == 'p':
            t = re.sub('<[^>]+>', '', b[1])
            if DATE_ONLY.match(t) or len(t) < 25 or (len(t) < 45 and t.rstrip().endswith(',')): continue
            return t
        if b[0] in ('media',):
            t = first_text(b[3])
            if t: return t
    return ''

MONTHS = 'January February March April May June July August September October November December'.split()
def guess_date(key, blocks, html_text):
    m = re.search(r'\b(' + '|'.join(MONTHS) + r')\s+(20\d\d)\b', re.sub('<[^>]+>', ' ', html_text[:3000]))
    if m: return m.group(1), int(m.group(2))
    ups = Counter(re.findall(r'uploads/(20\d\d)/(\d\d)/', html_text))
    if ups:
        (y, mo), _ = ups.most_common(1)[0]
        return MONTHS[int(mo) - 1], int(y)
    return None, None

# known dates from the news listing
KNOWN = {
    'egrc-alumni-embark-on-a-leadership-journey': ('November', 2026, 'November 5, 2026'),
    'egrc-alumni-paying-it-forward': ('August', 2026, 'August 18, 2026'),
    'our-leadership-forum-was-a-resounding-success': ('August', 2026, 'August 16, 2026'),
    'inaugural-virtual-leadership-program-succeeds': ('June', 2026, 'June 13, 2026'),
}

# ---------- build posts ----------
def strip_title(t):
    return re.sub(r'\s*\|\s*[A-Z][a-z]+ 20\d\d$', '', re.sub(r'\s+–\s+Ching Tien Foundation for Women$', '', t)).strip()

def drop_title_dupe(blocks, title):
    norm = lambda s: re.sub(r'\W+', '', re.sub('<[^>]+>', '', s)).lower()
    return [b for i, b in enumerate(blocks) if not (i < 4 and b[0] == 'h' and norm(b[2]) == norm(title))]

def take_hero(blocks):
    for i, b in enumerate(blocks[:6]):
        if b[0] == 'img' and (b[3] == 0 or b[3] >= 500):
            return b, blocks[:i] + blocks[i + 1:]
        if b[0] == 'gallery':
            return b[1][0], blocks[:i] + ([('gallery', b[1][1:])] if len(b[1]) > 2 else [('img',) + tuple(b[1][1][1:])] if len(b[1]) == 2 else []) + blocks[i + 1:]
    return None, blocks

posts_meta = []
for slug in POSTS:
    key = f'/{slug}/'
    p = pages[key]
    title = strip_title(p['title'])
    blocks = drop_title_dupe(page_blocks(key), title)
    if slug in KNOWN: mon, yr, full = KNOWN[slug]
    else:
        mon, yr = guess_date(key, blocks, p['html']); full = f'{mon} {yr}' if mon else ''
    hero, body_blocks = take_hero(blocks)
    body_blocks = [b for i, b in enumerate(body_blocks) if not (i < 3 and b[0] == 'p' and DATE_ONLY.match(re.sub('<[^>]+>', '', b[1])))]
    excerpt = first_text(body_blocks)[:180]
    def any_img(bl):
        for x in bl:
            if x[0] == 'img': return x[1]
            if x[0] == 'gallery' and x[1]: return x[1][0][1]
            if x[0] == 'media' and x[2]: return x[2][0][1]
            if x[0] == 'cols':
                for c in x[1]:
                    r = any_img(c)
                    if r: return r
        return None
    card_img = hero[1] if hero else any_img(body_blocks)
    posts_meta.append(dict(slug=slug, url=f'/news/{slug}/', title=title, date=full, sort=(yr or 0, (MONTHS.index(mon) if mon else 0) + (int(re.search(r' (\d{1,2}),', full).group(1)) / 100 if re.search(r' (\d{1,2}),', full or '') else 0)),
                           img=card_img, excerpt=excerpt))
    hero_html = f'<div class="container article-feature">{r_img(hero)}</div>' if hero else ''
    body = f'''  <article>
    <section class="article-hero{'' if hero else ' no-feature'}">
      <div class="container narrow">
        <a href="/news/" class="back">← All news</a>
        <p class="eyebrow light">News{(' · ' + full) if full else ''}</p>
        <h1>{H.escape(title)}</h1>
      </div>
    </section>
    {hero_html}
    <div class="container narrow article-body rich">
{render(body_blocks)}
    </div>
    <nav class="post-nav container narrow">
      <a href="/news/"><small>Back to</small>← All news</a>
      <span></span>
    </nav>
  </article>'''
    write(f'/news/{slug}/', doc(title, excerpt, body))

# the two hand-built articles
posts_meta += [
    dict(slug='meritorious-service-medal', url='/news/meritorious-service-medal/', title='Ching Tien Receives Meritorious Service Medal',
         date='November 25, 2026', sort=(2026, 10.25), img=f'{SITE}/wp-content/uploads/2026/11/WhatsApp-Image-2026-11-25-at-22.02.12.jpeg',
         excerpt='Ching Tien receives the Meritorious Service Medal from the Governor General of Canada at Rideau Hall.'),
    dict(slug='new-scholars', url='/news/new-scholars/', title='Meet our Foundation’s New Scholars', date='November 5, 2026',
         sort=(2026, 10.05), img=f'{SITE}/wp-content/uploads/2026/11/Photo-Collage.jpg',
         excerpt='Five new Master’s scholars from China, Vietnam and Nepal begin their global study journeys.'),
]
posts_meta.sort(key=lambda m: m['sort'], reverse=True)

# ---------- news listing ----------
news_blocks = page_blocks('/news/')
# keep only the media archive part
arch = []
on = False
for b in news_blocks:
    txt = re.sub('<[^>]+>', '', b[2] if b[0] == 'h' else b[1] if b[0] == 'p' else '')
    if 'Media archive' in txt: on = True; continue
    if on: arch.append(b)
cards = '\n'.join(f'''        <article class="news-card">
          <a href="{m['url']}" class="news-card-img">{f'<img src="{H.escape(m["img"])}" alt="" loading="lazy">' if m['img'] else '<span class="noimg">Ching Tien Foundation</span>'}</a>
          <div class="news-body">
            <span class="tag">{H.escape(m['date'])}</span>
            <h3><a href="{m['url']}">{H.escape(m['title'])}</a></h3>
            <p>{H.escape(m['excerpt'])}{'…' if len(m['excerpt']) >= 180 else ''}</p>
          </div>
        </article>''' for m in posts_meta)
news_body = f'''  <section class="article-hero program-hero">
    <div class="container narrow">
      <p class="eyebrow light">Stories and updates</p>
      <h1>News</h1>
      <p class="article-sub">Newsletters, scholar stories and updates from the Ching Tien Foundation for Women.</p>
    </div>
  </section>
  <div class="container news-list">
{cards}
  </div>
  <section class="media-archive">
    <div class="container narrow rich">
      <p class="eyebrow center">In the media</p>
      <h2 class="center">Media archive</h2>
{render(arch)}
    </div>
  </section>'''
write('/news/', doc('News', 'News and stories from the Ching Tien Foundation for Women.', news_body))

# ---------- standard pages ----------
PAGES = [
    ('/about/', '/about/', 'About', 'Who we are'),
    ('/our-history/', '/our-history/', 'Our history', 'Since 2005'),
    ('/programs/', '/programs/', 'Programs', 'What we do'),
    ('/impact/', '/impact/', 'Our impact', 'Stories of change'),
    ('/founder/', '/founder/', 'Our founder', 'Ching Tien'),
    ('/team/', '/team/', 'Our team', 'Board and staff'),
    ('/contact/', '/contact/', 'Contact', 'Get in touch'),
    ('/masters-program-alumni/', '/masters-alumni/', 'Master’s Program Alumni', 'Scholars'),
    ('/undergraduate-program-alumni/', '/undergraduate-alumni/', 'Undergraduate Program Alumni', 'Scholars'),
]
for key, out, title, eyebrow in PAGES:
    blocks = drop_title_dupe(page_blocks(key), title)
    blocks = drop_title_dupe(blocks, strip_title(pages[key]['title']))
    body = f'''  <section class="article-hero program-hero">
    <div class="container narrow">
      <p class="eyebrow light">{H.escape(eyebrow)}</p>
      <h1>{H.escape(title)}</h1>
    </div>
  </section>
  <div class="container page-body rich">
{render(blocks, 'page')}
  </div>'''
    write(out, doc(title, first_text(blocks)[:160], body))

contact_body = '''  <section class="article-hero program-hero">
    <div class="container narrow">
      <p class="eyebrow light">Get in touch</p>
      <h1>Contact</h1>
      <p class="article-sub">We would love to hear from you, whether you are a supporter, a partner or a young woman interested in our programs.</p>
    </div>
  </section>
  <div class="container contact-grid">
    <div class="contact-card">
      <p class="eyebrow">Call</p>
      <h3><a href="tel:+16046447923">604 644 7923</a></h3>
    </div>
    <div class="contact-card">
      <p class="eyebrow">Email</p>
      <h3><a href="mailto:info@chingtienfoundation.com">info@chingtienfoundation.com</a></h3>
    </div>
    <div class="contact-card">
      <p class="eyebrow">Stay informed</p>
      <h3><a href="https://us14.list-manage.com/subscribe?u=2e3f7946518aee11b9ec59b4c&amp;id=b888f60ce7" target="_blank" rel="noopener">Subscribe to our newsletter</a></h3>
    </div>
  </div>
  <div class="container narrow center contact-note">
    <p>The Ching Tien Foundation for Women is a registered Canadian charity<br>83435 9077 RR0001</p>
  </div>'''
write('/contact/', doc('Contact', 'Contact the Ching Tien Foundation for Women.', contact_body))

json.dump(posts_meta, open('/home/user/build/posts_meta.json', 'w'), indent=1)
print('posts', len(posts_meta), 'pages', len(PAGES))
