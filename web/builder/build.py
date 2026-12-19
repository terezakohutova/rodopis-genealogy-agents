"""Build the ancestor site: one page per person from one JSON file per person.

Usage:
    python web/builder/build.py DATA_DIR OUT_DIR [--lock LOCK_DIR]

DATA_DIR holds site.json, people/<slug>.json and img/ (schema: web/builder/SCHEMA.md).
OUT_DIR receives index.html, one HTML file per person, css/site-<hash>.css, img/ and
_gate/ (the manifest the gate reads; never deployed).

A person with "gate": "passed" is built as <slug>.html and linked from the index.
Every other person is built as _preview-<slug>.html and linked from nowhere.

Python 3 standard library only. Images are copied as they are; an image whose
"src" starts with "placeholder:" becomes a small generated SVG (for examples).

--lock LOCK_DIR takes a build lock with os.mkdir (atomic) and removes it only if
this run created it. If the lock is held, the build stops with exit code 3 and
deletes nothing (web/deploy.md, section "Build lock").
"""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys
import time

DEFAULT_PALETTE = {
    # The look of the original site: cream paper, dark brown night, rust, deep teal, orange badge ring.
    # Change any of them in site.json; the whole site follows.
    'paper': '#f1e8d4', 'paper_hi': '#f8f3e7', 'ink': '#2b2219', 'sepia': '#4a4034',
    'accent': '#8f3b1d', 'accent_2': '#2f5560', 'night': '#211a13', 'rule': '#d9cbae', 'ring': '#f37021',
}
DEFAULT_FONTS = {
    # Archivo (condensed through font-stretch) and EB Garamond ship in web/assets/fonts (SIL OFL 1.1).
    'heading': 'Archivo, "Arial Narrow", Arial, sans-serif',
    'body': '"EB Garamond", Garamond, Georgia, serif',
}
LIVING_KEYS = {'name', 'relation', 'living', 'childhood_photos'}
ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
SILHOUETTES = ('man', 'woman', 'child', 'girl', 'baby')


class BuildError(Exception):
    pass


def esc(text):
    return html.escape(str(text), quote=True)


class Page:
    """Collects the images of one page and writes them to OUT_DIR/img."""

    def __init__(self, data_dir, out_dir, slug, palette):
        self.data_dir, self.out_dir, self.slug, self.palette = data_dir, out_dir, slug, palette

    def src(self, img, role):
        s = img.get('src', '')
        if s.startswith('silhouette:'):
            kind = s[len('silhouette:'):].strip()
            if kind not in SILHOUETTES:
                raise BuildError('%s: unknown silhouette "%s" (use one of %s)' % (self.slug, kind, ', '.join(SILHOUETTES)))
            rel = 'img/sil-%s.png' % kind
            target = os.path.join(self.out_dir, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(ASSETS, 'silhouettes', kind + '.png'), target)
            return rel
        if not s:
            raise BuildError('%s: image without src (%s)' % (self.slug, img.get('alt', role)))
        if s.startswith('placeholder:'):
            label = s[len('placeholder:'):].strip()
            digest = hashlib.sha1((role + '|' + label).encode('utf-8')).hexdigest()[:10]
            rel = 'img/ph-%s-%s.svg' % (role, digest)
            path = os.path.join(self.out_dir, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(placeholder_svg(label, role, self.palette))
            return rel
        rel = s.replace('\\', '/').lstrip('/')
        if not rel.startswith('img/') or '..' in rel.split('/'):
            raise BuildError('%s: image must live under img/: %s' % (self.slug, s))
        source = os.path.join(self.data_dir, rel)
        if not os.path.isfile(source):
            raise BuildError('%s: missing image file %s' % (self.slug, rel))
        target = os.path.join(self.out_dir, rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(source, target)
        return rel


def placeholder_svg(label, role, p):
    """A tiny SVG stand-in: shape by role, label as text. For fictional examples only."""
    sizes = {'bg': (1600, 900), 'figure': (600, 900), 'signature': (900, 220), 'badge': (400, 400),
             'doc': (900, 600), 'map': (1200, 800), 'then': (900, 600), 'now': (600, 400),
             'item': (600, 600), 'series': (900, 600), 'child': (400, 400), 'cutout': (700, 900)}
    w, h = sizes.get(role, (900, 600))
    t = esc(label)
    if role == 'figure' or role == 'cutout':
        body = ('<circle cx="%d" cy="%d" r="%d" fill="%s"/>'
                '<path d="M%d %d q%d -%d %d 0 v%d h-%d z" fill="%s"/>'
                % (w // 2, h // 4, w // 7, p['ink'], w // 5, h, w * 3 // 10, h // 2, w * 3 // 5,
                   0, w * 3 // 5, p['ink']))
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s'
                '<text x="50%%" y="%d" text-anchor="middle" font-family="serif" font-size="30" fill="%s">%s</text></svg>'
                % (w, h, body, h - 30, p['paper_hi'], t))
    if role in ('badge', 'child'):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><circle cx="200" cy="200" r="196" fill="%s"/>'
                '<circle cx="200" cy="160" r="70" fill="%s"/><path d="M80 360 q120 -170 240 0 z" fill="%s"/>'
                '<text x="200" y="385" text-anchor="middle" font-family="serif" font-size="22" fill="%s">%s</text></svg>'
                % (w, h, p['rule'], p['accent_2'], p['accent_2'], p['ink'], t))
    if role == 'signature':
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">'
                '<path d="M40 150 C140 40 200 200 300 110 S460 60 520 140 S700 90 860 120" fill="none" stroke="%s" stroke-width="7"/>'
                '<text x="450" y="205" text-anchor="middle" font-family="serif" font-size="24" fill="%s">%s</text></svg>'
                % (w, h, p['ink'], p['ink'], t))
    fill = {'bg': p['accent_2'], 'map': p['paper_hi'], 'doc': p['paper_hi'], 'now': p['rule']}.get(role, p['rule'])
    ink = p['paper_hi'] if role == 'bg' else p['ink']
    extra = ''
    if role == 'doc':
        extra = ''.join('<line x1="60" x2="%d" y1="%d" y2="%d" stroke="%s" stroke-width="3"/>'
                        % (w - 60 - (i % 3) * 90, 120 + i * 50, 120 + i * 50, p['rule']) for i in range(8))
    if role == 'map':
        extra = ('<path d="M120 640 C300 520 420 600 560 420 S900 300 1080 160" fill="none" stroke="%s" '
                 'stroke-width="6" stroke-dasharray="18 12"/>' % p['accent'])
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><rect width="%d" height="%d" fill="%s"/>%s'
            '<text x="50%%" y="50%%" text-anchor="middle" font-family="serif" font-size="34" fill="%s">%s</text></svg>'
            % (w, h, w, h, fill, extra, ink, t))


def figure(page, img, role, cls='', link=False, caption=True):
    """Every image is a figure with alt text and a caption that carries its source."""
    for key in ('alt', 'source'):
        if not img.get(key):
            raise BuildError('%s: image %s has no %s' % (page.slug, img.get('src'), key))
    src = page.src(img, role)
    tag = '<img src="%s" alt="%s" loading="lazy">' % (esc(src), esc(img['alt']))
    if link:
        tag = '<a class="zoom" href="%s">%s</a>' % (esc(src), tag)
    cap = ''
    if caption:
        cap = '<figcaption>%s<small class="src" title="Source">i %s</small></figcaption>' % (
            esc(img.get('caption', '')) + ' ' if img.get('caption') else '', esc(img['source']))
    return '<figure class="%s">%s%s</figure>' % (esc(cls or role), tag, cap)


def multi_figure(page, items, cls):
    """Several layered images (scene background + figures) under one caption with one source each."""
    tags, srcs = [], []
    for img, role in items:
        for key in ('alt', 'source'):
            if not img.get(key):
                raise BuildError('%s: image %s has no %s' % (page.slug, img.get('src'), key))
        tags.append('<img class="%s" src="%s" alt="%s" loading="lazy">' % (role, esc(page.src(img, role)), esc(img['alt'])))
        srcs.append('<small class="src" title="Source">i %s%s</small>' % (
            esc(img['caption']) + ': ' if img.get('caption') else '', esc(img['source'])))
    return '<figure class="%s">%s<figcaption>%s</figcaption></figure>' % (cls, ''.join(tags), ''.join(srcs))


def project(bbox, w, h, lat, lon):
    """Linear projection of lat/lon onto a map image cut to bbox [west, south, east, north].
    Good enough for one map sheet (a few tens of km); not for a whole country."""
    west, south, east, north = bbox
    return (lon - west) / (east - west) * w, (north - lat) / (north - south) * h


def old_map(page, spec, points, cls='map', route=None):
    """An old map (or any map image) with numbered points, an optional route line and a scale bar,
    as inline SVG inside a captioned figure. spec: image, bbox, width, height, scale_km, label.
    points: list of (number, name, lat, lon, note, css_class)."""
    import math
    img = spec['image']
    for key in ('alt', 'source'):
        if not img.get(key):
            raise BuildError('%s: map image %s has no %s' % (page.slug, img.get('src'), key))
    w, h = int(spec.get('width', 1600)), int(spec.get('height', 1100))
    bbox = spec['bbox']
    if len(bbox) != 4 or not (bbox[0] < bbox[2] and bbox[1] < bbox[3]):
        raise BuildError('%s: map bbox must be [west, south, east, north]' % page.slug)
    pts = {}
    for n, name, lat, lon, note, extra in points:
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (lat, lon)):
            raise BuildError('%s: place "%s" needs lat and lon as numbers' % (page.slug, name))
    out = ['<svg class="oldmap" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, esc(img['alt'])),
           '<image href="%s" x="0" y="0" width="%d" height="%d"></image>' % (esc(page.src(img, 'map')), w, h),
           '<rect class="m-veil" x="0" y="0" width="%d" height="%d"></rect>' % (w, h)]
    for n, name, lat, lon, note, extra in points:
        x, y = project(bbox, w, h, lat, lon)
        pts[n] = (min(max(x, 30), w - 30), min(max(y, 30), h - 30))
    if route:
        d = 'M' + ' L'.join('%.0f %.0f' % pts[n] for n in route if n in pts)
        out.append('<path class="m-route" d="%s"></path>' % d)
    for n, name, lat, lon, note, extra in points:
        x, y = pts[n]
        side = 'end' if x > w * .6 else 'start'
        dx = -30 if side == 'end' else 30
        out.append('<g class="m-pt %s"><circle class="m-dot" cx="%.0f" cy="%.0f" r="22"></circle>'
                   '<text class="m-num" x="%.0f" y="%.0f">%s</text>'
                   '<text class="m-lab %s" x="%.0f" y="%.0f">%s</text>%s</g>'
                   % (esc(extra), x, y, x, y + 8, esc(n), side, x + dx, y + 2, esc(name),
                      '<text class="m-note %s" x="%.0f" y="%.0f">%s</text>' % (side, x + dx, y + 30, esc(note)) if note else ''))
    if spec.get('scale_km'):
        west, south, east, north = bbox
        mid = math.radians((north + south) / 2)
        px = spec['scale_km'] / (111.32 * math.cos(mid)) / (east - west) * w
        out.append('<g class="m-scale"><path d="M40 %.0f h%.0f"></path><text class="m-note start" x="40" y="%.0f">%s km</text></g>'
                   % (h - 40, px, h - 54, esc(spec['scale_km'])))
    out.append('</svg>')
    cap = '<figcaption>%s<small class="src" title="Source">i %s</small></figcaption>' % (
        esc(img['caption']) + ' ' if img.get('caption') else '', esc(img['source']))
    return '<figure class="%s">%s%s</figure>' % (esc(cls), ''.join(out), cap)


def paras(texts):
    return ''.join('<p>%s</p>' % esc(t) for t in texts)


def render_person(person, site, data_dir, out_dir, linked):
    p = Page(data_dir, out_dir, person['slug'], site['palette'])
    out = []
    hero = person['hero']
    facts = person.get('facts', [])
    if len(facts) != 3:
        raise BuildError('%s: the header needs exactly 3 facts, found %d' % (person['slug'], len(facts)))
    sig = ''
    if hero.get('signature'):
        sig = figure(p, hero['signature'], 'signature', cls='signature')
    out.append(
        '<section class="hero">%s<div class="hero-card"><p class="lab">%s</p><h1>%s</h1>'
        '<p class="name">%s <span class="years">%s</span></p>%s<p class="relation">%s</p>'
        '<ol class="facts">%s</ol></div></section>' % (
            multi_figure(p, [(hero['background'], 'bg')] + [(f, 'figure') for f in hero.get('figures', [])], 'hero-art'),
            esc(person.get('branch', '')), esc(person['title']), esc(person['name']), esc(person['years']),
            sig, esc(person['relation']), ''.join('<li>%s</li>' % esc(f) for f in facts)))

    if person.get('map'):
        m = person['map']
        numbered = bool(m.get('old_map'))
        cards = ''.join(
            '<li class="place"><h3>%s%s <span class="years">%s</span></h3>%s%s%s</li>' % (
                '<span class="num">%d</span> ' % n if numbered and 'lat' in pl and 'lon' in pl else '',
                esc(pl['name']), esc(pl.get('years', '')), figure(p, pl['then'], 'then') if pl.get('then') else '',
                figure(p, pl['now'], 'now', cls='now') if pl.get('now') else '', paras([pl['text']]) if pl.get('text') else '')
            for n, pl in enumerate(m.get('places', []), 1))
        if m.get('old_map'):
            pts = [(n, pl['name'], pl['lat'], pl['lon'], pl.get('note', ''), '')
                   for n, pl in enumerate(m.get('places', []), 1) if 'lat' in pl and 'lon' in pl]
            drawn = old_map(p, m['old_map'], pts, route=[n for n, *_ in pts] if m['old_map'].get('route', True) else None)
        else:
            drawn = figure(p, m['image'], 'map', cls='map')
        out.append('<section class="migration paper"><p class="lab">Where life took %s</p><h2>%s</h2>%s<ol class="places">%s</ol></section>'
                   % (esc(person.get('pronoun_obj', 'them')), esc(m.get('title', 'The road')), drawn, cards))

    if person.get('addresses'):
        rows = []
        for a in person['addresses']:
            then = figure(p, a['then'], 'then') if a.get('then') else '<div class="empty" aria-hidden="true"></div>'
            now = figure(p, a['now'], 'now', cls='now') if a.get('now') else '<div class="empty small" aria-hidden="true"></div>'
            rows.append('<li><div class="pair">%s%s</div><h3>%s</h3><p class="years">%s</p>%s</li>' % (
                then, now, esc(a['address']), esc(a.get('years', '')), paras([a['text']]) if a.get('text') else ''))
        out.append('<section class="addresses paper"><p class="lab">Addresses then and now</p><h2>Where %s lived</h2><ol>%s</ol></section>'
                   % (esc(person.get('pronoun_subj', 'they')), ''.join(rows)))

    for n, ch in enumerate(person['chapters'], 1):
        lab = 'Chapter %d &middot; %s' % (n, esc(ch['years']))
        out.append('<section class="chapter-head" id="k%d">%s<div class="head-card"><p class="lab">%s</p><h2>%s</h2><p class="place">%s</p></div></section>'
                   % (n, figure(p, ch['header'], 'bg', cls='head-bg'), lab, esc(ch['title']), esc(ch['place'])))
        sc = ch.get('scene')
        if sc:
            out.append('<section class="scene">%s<div class="card"><h3>%s</h3>%s</div></section>' % (
                multi_figure(p, [(sc['background'], 'bg')] + [(f, 'figure') for f in sc.get('figures', [])], 'scene-art'),
                esc(sc.get('card_title', '')), paras(sc.get('card', []))))
        se = ch.get('series')
        if se:
            out.append('<section class="series"><h3>%s</h3><div class="strip">%s</div></section>' % (
                esc(se['title']), ''.join(figure(p, im, 'series', link=True) for im in se['images'])))
        story = []
        for part in ch.get('story', []):
            docs = ''.join(figure(p, d, 'doc', cls='doc', link=True) for d in part.get('docs', []))
            story.append('<div class="claim"><p>%s</p>%s</div>' % (esc(part['text']), '<div class="docs">%s</div>' % docs if docs else ''))
        out.append('<section class="chapter-story paper" data-chapter="%d">%s</section>' % (n, ''.join(story)))
        if ch.get('voice'):
            v = ch['voice']
            out.append('<section class="voice"><blockquote><p>%s</p><footer>%s <small class="src" title="Source">i %s</small></footer></blockquote></section>'
                       % (esc(v['quote']), esc(v.get('from', '')), esc(v['source'])))
        if ch.get('episode'):
            ep = ch['episode']
            steps = ''.join('<li class="step">%s<p>%s</p></li>' % (figure(p, s['image'], 'doc', cls='doc', link=True), esc(s['text']))
                            for s in ep['steps'])
            out.append('<section class="episode"><h3>%s</h3><ol class="steps">%s</ol></section>' % (esc(ep['title']), steps))
        if ch.get('divider'):
            out.append('<section class="cutout">%s</section>' % figure(p, ch['divider'], 'cutout', cls='cutout-fig'))

    if person.get('wore'):
        w = person['wore']
        items = ''.join('<li>%s<h3>%s</h3><p>%s</p></li>' % (figure(p, it['image'], 'item'), esc(it['name']), esc(it['text']))
                        for it in w['items'])
        out.append('<section class="wore paper"><p class="lab">Showcase</p><h2>%s</h2>%s<ul class="vitrine">%s</ul></section>'
                   % (esc(w.get('title', 'What they wore')), paras([w['intro']]) if w.get('intro') else '', items))

    c = person['closing']
    out.append('<section class="closing">%s<div class="card"><h2>%s</h2>%s</div></section>'
               % (multi_figure(p, [(c['background'], 'bg')], 'scene-art'), esc(c['title']), paras(c.get('text', []))))

    groups = []
    for g in person.get('people', []):
        cards = []
        for who in g['people']:
            if who.get('living'):
                # Living people: first name, relation and childhood photos only, whatever the data holds.
                extra = sorted(set(who) - LIVING_KEYS)
                first = str(who.get('name', '')).split()[:1]
                if extra or len(str(who.get('name', '')).split()) > 1:
                    print('WARNING %s: living person shown with first name and relation only; ignored: %s'
                          % (person['slug'], ', '.join(extra + (['rest of the name'] if len(str(who.get('name', '')).split()) > 1 else []))))
                # Fixed neutral alt text; the source line must not name anyone (gate.py checks it).
                photos = ''.join(figure(p, {'src': im['src'], 'alt': 'Childhood photo', 'source': im.get('source', '')},
                                        'child', cls='childhood') for im in who.get('childhood_photos', []))
                cards.append('<li class="person living">%s<p class="who">%s</p><p class="rel">%s</p></li>'
                             % (photos, esc(first[0] if first else ''), esc(who.get('relation', ''))))
                continue
            badge = figure(p, who['badge'], 'badge', cls='badge') if who.get('badge') else ''
            name = esc(who['name'])
            if who.get('slug') and who['slug'] in linked:
                name = '<a href="%s.html">%s</a>' % (esc(who['slug']), name)
            years = ' <span class="years">%s</span>' % esc(who['years']) if who.get('years') else ''
            dead = ' data-deceased="true"' if who.get('deceased') else ''
            cards.append('<li class="person"%s>%s<p class="who">%s</p><p class="rel">%s%s</p></li>'
                         % (dead, badge, name, esc(who.get('relation', '')), years))
        groups.append('<div class="group"><h3>%s</h3><ul>%s</ul></div>' % (esc(g['group']), ''.join(cards)))
    out.append('<section class="people paper"><p class="lab">Those around %s</p><h2>Family</h2>%s</section>'
               % (esc(person.get('pronoun_obj', 'them')), ''.join(groups)))

    if person.get('sources'):
        out.append('<section class="sources"><h2>Sources</h2><ol>%s</ol></section>'
                   % ''.join('<li>%s</li>' % esc(s) for s in person['sources']))
    return out


def shell(site, title, body, css_href):
    extra = ''.join('<a href="%s">%s</a>' % (f, esc(t)) for f, t in site.get('_nav', []))
    notice = '<p class="notice">%s</p>' % esc(site['notice']) if site.get('notice') else ''
    robots = '<meta name="robots" content="noindex, nofollow">' if site.get('noindex', True) else ''
    return ('<!DOCTYPE html>\n<html lang="%s"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">%s'
            '<title>%s</title><link rel="stylesheet" href="%s"></head><body>'
            '<nav class="top"><a href="index.html">%s</a>%s</nav>%s<main>%s</main></body></html>\n'
            % (esc(site.get('lang', 'en')), robots, esc(title), esc(css_href), esc(site['title']), extra, notice, body))


def css(site):
    p, f = site['palette'], site['fonts']
    head = ':root{%s--heading:%s;--body:%s}\n' % (
        ''.join('--%s:%s;' % (k.replace('_', '-'), v) for k, v in p.items()), f['heading'], f['body'])
    faces = ''
    if site.get('bundled_fonts', True):
        uni = {'latin': 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212,U+FEFF,U+FFFD',
               'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20AB,U+20AD-20C4,U+2C60-2C7F,U+A720-A7FF'}
        for sub, rng in uni.items():
            faces += ('@font-face{font-family:Archivo;font-style:normal;font-weight:400 900;font-stretch:62%% 125%%;font-display:swap;'
                      'src:url(../fonts/archivo-%s.woff2) format("woff2");unicode-range:%s}\n' % (sub, rng))
            faces += ('@font-face{font-family:"EB Garamond";font-style:normal;font-weight:400 600;font-display:swap;'
                      'src:url(../fonts/ebgaramond-%s.woff2) format("woff2");unicode-range:%s}\n' % (sub, rng))
            faces += ('@font-face{font-family:"EB Garamond";font-style:italic;font-weight:400;font-display:swap;'
                      'src:url(../fonts/ebgaramond-italic-%s.woff2) format("woff2");unicode-range:%s}\n' % (sub, rng))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site.css'), encoding='utf-8') as fh:
        return faces + head + fh.read()


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def tree_person(page, who, linked, read_label):
    """One person in the tree: badge in a ring, name, years, a button to the life story when it exists."""
    badge = who.get('badge') or {'src': 'silhouette:%s' % ('woman' if who.get('sex') == 'f' else 'man'),
                                 'alt': 'Silhouette, no portrait', 'source': 'Generic silhouette, not a likeness'}
    btn = ''
    if who.get('slug') and who['slug'] in linked:
        btn = '<a class="btn" href="%s.html">%s</a>' % (esc(who['slug']), esc(read_label))
    dead = ' data-deceased="true"' if who.get('deceased') else ''
    note = '<p class="note">%s</p>' % esc(who['note']) if who.get('note') else ''
    return ('<li class="person"%s>%s<p class="who">%s</p><p class="years">%s</p>%s%s</li>'
            % (dead, figure(page, badge, 'badge', cls='badge'), esc(who['name']), esc(who.get('years', '')), note, btn))


def render_tree(site, data_dir, out_dir, linked):
    """Index: title and intro over the tree; one column per side (father, mother), oldest couples at the top.
    Deceased ancestors only: a living entry is left out with a warning."""
    t = site['tree']
    page = Page(data_dir, out_dir, 'index', site['palette'])
    read_label = t.get('read_label', 'Read the life story')
    sides = t.get('sides', {})
    cols = {}
    for gen in t['generations']:
        for c in gen['couples']:
            people = []
            for who in c['people']:
                if who.get('living'):
                    print('WARNING tree: living person left out of the tree (the tree shows deceased ancestors only)')
                    continue
                people.append(tree_person(page, who, linked, read_label))
            if people:
                cols.setdefault(c.get('side', 'family'), []).append(
                    '<li class="couple"><p class="lab">%s</p><ul class="pair">%s</ul></li>'
                    % (esc(c.get('label') or gen['label']), ''.join(people)))
    trunk = cols.pop('family', [])
    order = [k for k in ('father', 'mother') if k in cols] + [k for k in cols if k not in ('father', 'mother')]
    columns = ''.join('<div class="side %s"><h2>%s</h2><p class="lab">%s</p><ol class="couples">%s</ol></div>'
                      % (esc(k), esc(sides.get(k, {}).get('title', k.capitalize())), esc(sides.get(k, {}).get('places', '')),
                         ''.join(cols[k])) for k in order)
    return ('<section class="tree"><div class="intro"><div class="sun" aria-hidden="true"></div><div class="head"><p class="lab">%s</p>'
            '<h1>%s</h1></div>%s</div><div class="sides">%s</div>%s</section>'
            % (esc(t.get('label', 'Family tree')), esc(t.get('title', site['title'])),
               paras([t['intro']]) if t.get('intro') else '', columns,
               '<div class="trunk"><ol class="couples">%s</ol></div>' % ''.join(trunk) if trunk else ''))


def render_places(site, persons, data_dir, out_dir, linked):
    """All places of all linked pages on one map, grouped by branch. Places need lat and lon."""
    pm = site['places_map']
    page = Page(data_dir, out_dir, 'places', site['palette'])
    branches = [b['key'] for b in pm.get('branches', [])]
    names = {b['key']: b['name'] for b in pm.get('branches', [])}
    seen, points, cards = {}, [], {}
    for person in persons:
        if person['slug'] not in linked or not person.get('map'):
            continue
        br = person.get('branch') or 'Family'
        for pl in person['map'].get('places', []):
            if 'lat' not in pl or 'lon' not in pl:
                continue
            try:
                key = (pl['name'], round(float(pl['lat']), 3), round(float(pl['lon']), 3))
            except (TypeError, ValueError):
                raise BuildError('%s: place "%s" needs lat and lon as numbers' % (person['slug'], pl.get('name')))
            if key not in seen:
                seen[key] = len(seen) + 1
                fam = 'fam-%d' % (branches.index(br) + 1 if br in branches else 0)
                points.append((seen[key], pl['name'], pl['lat'], pl['lon'], '', fam))
            cards.setdefault(br, []).append((seen[key], pl, person))
    groups = []
    for br in sorted(cards, key=lambda b: branches.index(b) if b in branches else 99):
        items = ''.join('<li class="place"><h3><span class="num">%d</span> %s <span class="years">%s</span></h3>%s%s'
                        '<p class="who"><a href="%s.html">%s</a></p></li>'
                        % (n, esc(pl['name']), esc(pl.get('years', '')),
                           figure(page, pl['then'], 'then') if pl.get('then') and pl['then'].get('src') else '',
                           paras([pl['text']]) if pl.get('text') else '', esc(person['slug']), esc(person['name']))
                        for n, pl, person in cards[br])
        groups.append('<div class="group"><h2>%s</h2><ol class="places">%s</ol></div>' % (esc(names.get(br, br)), items))
    body = ('<section class="placesmap paper"><p class="lab">%s</p><h1>%s</h1>%s%s%s</section>'
            % (esc(pm.get('label', 'Places')), esc(pm.get('title', 'Where the family lived')),
               paras([pm['intro']]) if pm.get('intro') else '', old_map(page, pm, points, cls='map wide'), ''.join(groups)))
    return body


def render_album(site, data_dir, out_dir):
    al = site['album']
    page = Page(data_dir, out_dir, 'album', site['palette'])
    decades = {}
    for ph in al['photos']:
        y = str(ph.get('year', ''))
        key = (y[:3] + '0s') if len(y) == 4 and y.isdigit() else al.get('undated_label', 'Undated')
        decades.setdefault(key, []).append(ph)
    parts = []
    for key in sorted(decades):
        parts.append('<div class="decade"><h2>%s</h2><div class="strip">%s</div></div>'
                     % (esc(key), ''.join(figure(page, ph, 'series', link=True) for ph in decades[key])))
    return ('<section class="album paper"><p class="lab">%s</p><h1>%s</h1>%s%s</section>'
            % (esc(al.get('label', 'Album')), esc(al.get('title', 'Family album')),
               paras([al['intro']]) if al.get('intro') else '', ''.join(parts)))


def build(data_dir, out_dir):
    site = load(os.path.join(data_dir, 'site.json'))
    site['palette'] = dict(DEFAULT_PALETTE, **site.get('palette', {}))
    site['fonts'] = dict(DEFAULT_FONTS, **site.get('fonts', {}))
    people_dir = os.path.join(data_dir, 'people')
    persons = [load(os.path.join(people_dir, f)) for f in sorted(os.listdir(people_dir)) if f.endswith('.json')]
    linked = {x['slug'] for x in persons if x.get('gate') == 'passed'}
    site['_nav'] = [(f, t) for f, t, k in (('places.html', site.get('places_map', {}).get('nav', 'Places'), 'places_map'),
                                           ('album.html', site.get('album', {}).get('nav', 'Album'), 'album')) if site.get(k)]

    os.makedirs(os.path.join(out_dir, 'css'), exist_ok=True)
    os.makedirs(os.path.join(out_dir, '_gate'), exist_ok=True)
    # The CSS file name carries a hash of its content: a changed stylesheet is a new file (caches keep old ones).
    fonts_src = os.path.join(ASSETS, 'fonts')
    if site.get('bundled_fonts', True) and os.path.isdir(fonts_src):
        os.makedirs(os.path.join(out_dir, 'fonts'), exist_ok=True)
        for fn in [n for n in os.listdir(fonts_src) if n.endswith(".woff2")]:   # licences stay in the repo
            shutil.copy2(os.path.join(fonts_src, fn), os.path.join(out_dir, 'fonts', fn))
    sheet = css(site)
    css_href = 'css/site-%s.css' % hashlib.sha1(sheet.encode('utf-8')).hexdigest()[:10]
    with open(os.path.join(out_dir, *css_href.split('/')), 'w', encoding='utf-8') as f:
        f.write(sheet)

    manifest = []
    for person in persons:
        slug = person['slug']
        file = slug + '.html' if slug in linked else '_preview-' + slug + '.html'
        body = ''.join(render_person(person, site, data_dir, out_dir, linked))
        with open(os.path.join(out_dir, file), 'w', encoding='utf-8') as f:
            f.write(shell(site, '%s, %s' % (person['name'], person['title']), body, css_href))
        # Only the field names of living people go into the manifest (the gate warns about extra fields); no values.
        living = [{'keys': sorted(w)} for g in person.get('people', []) for w in g['people'] if w.get('living')]
        manifest.append({'slug': slug, 'file': file, 'gate': person.get('gate', 'pending'),
                         'chapters': len(person['chapters']), 'living': living,
                         'branch': person.get('branch', '')})
        print('built %s%s' % (file, '' if slug in linked else '  (preview, not linked)'))

    branches = {}
    for person in persons:
        if person['slug'] in linked:
            branches.setdefault(person.get('branch') or 'Family', []).append(person)
    menu = ''.join('<div class="group"><h2>%s</h2><ul>%s</ul></div>' % (
        esc(b), ''.join('<li><a href="%s.html"><strong>%s</strong> <span class="years">%s</span><br>%s</a></li>'
                        % (esc(x['slug']), esc(x['name']), esc(x['years']), esc(x['title'])) for x in xs))
        for b, xs in sorted(branches.items()))
    overview = []
    if site.get('places_map'):
        with open(os.path.join(out_dir, 'places.html'), 'w', encoding='utf-8') as f:
            f.write(shell(site, site['places_map'].get('title', 'Places'), render_places(site, persons, data_dir, out_dir, linked), css_href))
        overview.append('places.html')
    if site.get('album'):
        with open(os.path.join(out_dir, 'album.html'), 'w', encoding='utf-8') as f:
            f.write(shell(site, site['album'].get('title', 'Album'), render_album(site, data_dir, out_dir), css_href))
        overview.append('album.html')
    tree = render_tree(site, data_dir, out_dir, linked) if site.get('tree') else ''
    links = ''.join('<li><a href="%s">%s</a></li>' % (f, esc(t)) for f, t in site['_nav'])
    index_body = '%s<section class="index paper"><h1>%s</h1>%s%s</section>' % (
        tree, esc(site.get('pages_title', site['title'])), menu, '<ul class="overview">%s</ul>' % links if links else '')
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(shell(site, site['title'], index_body, css_href))

    with open(os.path.join(out_dir, '_gate', 'pages.json'), 'w', encoding='utf-8') as f:
        json.dump({'pages': manifest, 'overview': overview, 'gate': site.get('gate', {}), 'reference_page': site.get('reference_page', '')},
                  f, ensure_ascii=False, indent=1)
    print('built index.html with %d linked page(s); manifest in _gate/pages.json' % len(linked))


def pid_alive(pid):
    """True when a process with this id runs (POSIX signal 0; on Windows OpenProcess, never a kill)."""
    if os.name == 'nt':
        import ctypes
        k = ctypes.windll.kernel32
        handle = k.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        code = ctypes.c_ulong()
        k.GetExitCodeProcess(handle, ctypes.byref(code))
        k.CloseHandle(handle)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def stale(lock, minutes):
    """A lock is stale when it is older than `minutes` and the pid in who.txt no longer runs."""
    who = os.path.join(lock, 'who.txt')
    try:
        with open(who, encoding='utf-8') as f:
            text = f.read()
    except OSError:
        text = ''
    started = re.search(r'started (\d+)', text)
    age = time.time() - (int(started.group(1)) if started else os.path.getmtime(lock))
    pid = re.search(r'pid (\d+)', text)
    return age > minutes * 60 and not (pid and pid_alive(int(pid.group(1)))), text.strip()


def main(argv):
    ap = argparse.ArgumentParser(description='Build the ancestor site (web/builder/SCHEMA.md).')
    ap.add_argument('data_dir')
    ap.add_argument('out_dir')
    ap.add_argument('--lock', help='lock folder, created atomically; outside the out folder')
    ap.add_argument('--break-stale-lock', type=float, metavar='MINUTES',
                    help='remove the lock first if it is older than MINUTES and its process is gone')
    a = ap.parse_args(argv)
    lock = a.lock
    if lock:
        out_abs, lock_abs = os.path.abspath(a.out_dir), os.path.abspath(lock)
        if lock_abs == out_abs or lock_abs.startswith(out_abs + os.sep) or out_abs.startswith(lock_abs + os.sep):
            print('LOCK REFUSED: the lock folder must be outside the out folder: %s' % lock)
            return 2
        if a.break_stale_lock is not None and os.path.isdir(lock):
            is_stale, who = stale(lock, a.break_stale_lock)
            if is_stale:
                print('STALE LOCK removed: %s (%s)' % (lock, who or 'no who.txt'))
                try:
                    os.remove(os.path.join(lock, 'who.txt'))
                except OSError:
                    pass
                os.rmdir(lock)
        try:
            os.mkdir(lock)
        except FileExistsError:
            print('LOCK HELD: %s exists, another build is running. Wait and retry; delete nothing.' % lock)
            return 3
        except OSError as e:
            print('LOCK FAILED: cannot create %s (%s)' % (lock, e.__class__.__name__))
            return 2
        with open(os.path.join(lock, 'who.txt'), 'w', encoding='utf-8') as f:
            f.write('build.py pid %d started %d (%s)\n' % (os.getpid(), time.time(), time.strftime('%Y-%m-%d %H:%M:%S')))
    try:
        build(a.data_dir, a.out_dir)
        return 0
    except BuildError as e:
        print('BUILD FAILED: %s' % e)
        return 1
    except (OSError, ValueError) as e:
        print('BUILD FAILED: cannot read the data (%s: %s)' % (e.__class__.__name__, e))
        return 1
    except TypeError as e:
        print('BUILD FAILED: a value has the wrong type (%s); check numbers and lists against web/builder/SCHEMA.md' % e)
        return 1
    except KeyError as e:
        print('BUILD FAILED: a required field is missing in the data: %s (web/builder/SCHEMA.md)' % e)
        return 1
    finally:
        if lock:  # only reached when this run created the lock
            try:
                os.remove(os.path.join(lock, 'who.txt'))
            except OSError:
                pass
            os.rmdir(lock)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
