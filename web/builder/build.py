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
    # Placeholder palette. Change it in site.json; the whole site follows.
    'paper': '#f1ece2', 'paper_hi': '#faf7f0', 'ink': '#2a231c',
    'accent': '#9c4a26', 'accent_2': '#2f5a63', 'night': '#1f2427', 'rule': '#cfc4b2',
}
DEFAULT_FONTS = {
    'heading': '"Archivo Narrow", "Arial Narrow", "Helvetica Neue", Arial, sans-serif',
    'body': '"EB Garamond", Garamond, Georgia, "Times New Roman", serif',
}
LIVING_KEYS = {'name', 'relation', 'living', 'childhood_photos'}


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
        cards = ''.join(
            '<li class="place"><h3>%s <span class="years">%s</span></h3>%s%s%s</li>' % (
                esc(pl['name']), esc(pl.get('years', '')), figure(p, pl['then'], 'then') if pl.get('then') else '',
                figure(p, pl['now'], 'now', cls='now') if pl.get('now') else '', paras([pl['text']]) if pl.get('text') else '')
            for pl in m.get('places', []))
        out.append('<section class="migration paper"><p class="lab">Where life took %s</p><h2>%s</h2>%s<ol class="places">%s</ol></section>'
                   % (esc(person.get('pronoun_obj', 'them')), esc(m.get('title', 'The road')), figure(p, m['image'], 'map', cls='map'), cards))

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
    notice = '<p class="notice">%s</p>' % esc(site['notice']) if site.get('notice') else ''
    robots = '<meta name="robots" content="noindex, nofollow">' if site.get('noindex', True) else ''
    return ('<!DOCTYPE html>\n<html lang="%s"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">%s'
            '<title>%s</title><link rel="stylesheet" href="%s"></head><body>'
            '<nav class="top"><a href="index.html">%s</a></nav>%s<main>%s</main></body></html>\n'
            % (esc(site.get('lang', 'en')), robots, esc(title), esc(css_href), esc(site['title']), notice, body))


def css(site):
    p, f = site['palette'], site['fonts']
    head = ':root{%s--heading:%s;--body:%s}\n' % (
        ''.join('--%s:%s;' % (k.replace('_', '-'), v) for k, v in p.items()), f['heading'], f['body'])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site.css'), encoding='utf-8') as fh:
        return head + fh.read()


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def build(data_dir, out_dir):
    site = load(os.path.join(data_dir, 'site.json'))
    site['palette'] = dict(DEFAULT_PALETTE, **site.get('palette', {}))
    site['fonts'] = dict(DEFAULT_FONTS, **site.get('fonts', {}))
    people_dir = os.path.join(data_dir, 'people')
    persons = [load(os.path.join(people_dir, f)) for f in sorted(os.listdir(people_dir)) if f.endswith('.json')]
    linked = {x['slug'] for x in persons if x.get('gate') == 'passed'}

    os.makedirs(os.path.join(out_dir, 'css'), exist_ok=True)
    os.makedirs(os.path.join(out_dir, '_gate'), exist_ok=True)
    # The CSS file name carries a hash of its content: a changed stylesheet is a new file (caches keep old ones).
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
        living = [w for g in person.get('people', []) for w in g['people'] if w.get('living')]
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
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(shell(site, site['title'], '<section class="index paper"><h1>%s</h1>%s</section>' % (esc(site['title']), menu), css_href))

    with open(os.path.join(out_dir, '_gate', 'pages.json'), 'w', encoding='utf-8') as f:
        json.dump({'pages': manifest, 'gate': site.get('gate', {}), 'reference_page': site.get('reference_page', '')},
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
