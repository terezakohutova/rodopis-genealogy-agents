"""Deterministic part of the quality gate, run on a built site.

Usage:
    python web/builder/gate.py OUT_DIR [page.html ...]

Reads the HTML in OUT_DIR and the manifest OUT_DIR/_gate/pages.json that
build.py writes. Without page names it checks the index and every HTML page.
Writes OUT_DIR/_gate/report.json (with a sha256 of every page and of every file
it uses; deploy_surgical.py compares them), prints a short report and exits 1
when anything fails.

Pages are builder output, so the gate works from an allowlist: any element or
attribute build.py never writes (script, style, video, object, inline styles,
srcset ...) fails. This is only the part a script can measure; the full gate
(web/quality-gate.md) also needs a fresh run, side by side with the reference
page, at 1366 and 390 px. The gate cannot tell that a person is alive when the
data does not say so: the "living" flag is the researcher's job.

Python 3 standard library only.
"""
import hashlib
import html
import json
import os
import posixpath
import re
import sys
import time
import unicodedata
import urllib.parse
from html.parser import HTMLParser

DASH_CODES = (list(range(0x2010, 0x2016)) + [0x2053, 0x2212, 0x2E17, 0x2E1A, 0x2E3A, 0x2E3B, 0x2E40, 0x301C,
                                             0x3030, 0xFE31, 0xFE32, 0xFE58, 0xFE63, 0xFF0D])
DASHES = re.compile('[' + ''.join(chr(c) for c in DASH_CODES) + ']')
INVISIBLE = re.compile('[\u00ad\u200b\u200c\u200d\u2060\ufeff\u180e]')
DEFAULT_BANNED = ["we don't know", 'we do not know', 'it is not known', 'is not known', 'not known',
                  'is unknown', 'was unknown', 'are unknown', 'remains unknown', 'remain unknown', 'unknown father',
                  'father unknown', 'not yet found', 'we searched', 'we could not find', 'could not be found',
                  'nevíme', 'není známo', 'není známý', 'neznámo']
DEFAULT_HERO_BANNED = [r'google', r'street-?view', r'mapy', r'openstreetmap', r'(^|[-_.])osm([-_.]|$)',
                       r'satellite', r'(^|[-_.])maps?([-_.]|$)']
LIVING_KEYS = {'name', 'relation', 'living', 'childhood_photos'}
HTML_EXT = ('.html', '.htm', '.xhtml')
TEXT_ASSETS = ('.svg', '.css', '.json', '.txt', '.js', '.xml')
# What build.py writes, element by element. Anything else fails.
ALLOWED = {
    'html': {'lang'}, 'head': set(), 'meta': {'charset', 'name', 'content'}, 'title': set(),
    'link': {'rel', 'href'}, 'body': set(), 'nav': {'class'}, 'main': set(),
    'section': {'class', 'id', 'data-chapter'}, 'figure': {'class'}, 'figcaption': set(),
    'img': {'src', 'alt', 'loading', 'class'}, 'small': {'class', 'title'}, 'a': {'href', 'class'},
    'p': {'class'}, 'div': {'class', 'aria-hidden'}, 'span': {'class'}, 'h1': set(), 'h2': set(), 'h3': set(),
    'ol': {'class'}, 'ul': {'class'}, 'li': {'class', 'data-deceased'}, 'strong': set(), 'br': set(),
    'blockquote': set(), 'footer': set(),
    # inline SVG of old maps (build.old_map): no script, no style, no foreign references
    'svg': {'class', 'viewbox', 'role', 'aria-label'}, 'image': {'href', 'x', 'y', 'width', 'height'},
    'rect': {'class', 'x', 'y', 'width', 'height'}, 'path': {'class', 'd'}, 'g': {'class'},
    'circle': {'class', 'cx', 'cy', 'r'}, 'text': {'class', 'x', 'y'},
}
# Files a page may show more than once (generic silhouettes in a tree or a family list).
DEFAULT_REPEATABLE = ['img/sil-%s.png' % k for k in ('man', 'woman', 'child', 'girl', 'baby')]
SAFE_SCHEMES = ('http:', 'https:', 'mailto:')
VOID = {'img', 'meta', 'link', 'br', 'input', 'source', 'hr', 'wbr', 'area', 'base', 'col', 'embed', 'track', 'param'}
BLOCK = {'p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'section', 'figure', 'figcaption', 'br', 'blockquote',
         'footer', 'nav', 'main', 'small', 'title', 'body', 'head', 'html'}
REF_ATTRS = ('src', 'href', 'poster', 'data', 'srcset', 'xlink:href', 'background', 'action', 'formaction')
NUMBER_WORDS = re.compile(r'\b(eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)\b')
MONTHS = re.compile(r'\b(january|february|march|april|may|june|july|august|september|october|november|december|'
                    r'leden|únor|březen|duben|květen|červen|červenec|srpen|září|říjen|listopad|prosinec)\b')
DEATH_MARK = re.compile(r'†|\+\s*\d|(^|\s)d\.\s*\d|-\s*\?|'
                        r'-\s*((c|ca|about|abt|circa)\.?\s*)?(\d{1,2}\.\s*\d{1,2}\.\s*)?\d{3,4}(?![\d-])')
ALIVE_WORDS = re.compile(r'\b(still alive|still living|is alive|is living|lives in|lives at|living in|living at)\b')
WORD = re.compile(r"[^\W\d_][\w'-]*")


def normalise(text):
    """Text as a reader sees it: entities decoded, NFKC, invisible characters gone, spaces and apostrophes uniform."""
    t = unicodedata.normalize('NFKC', html.unescape(text))
    t = INVISIBLE.sub('', t)
    t = re.sub(r"[\u2018\u2019\u02bc\u2032`]", "'", t)
    t = re.sub(r'\s+', ' ', t)
    return t.casefold().strip()


def letters(text):
    return sum(c.isalpha() for c in text or '')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def is_external(ref):
    r = html.unescape(ref or '').strip()
    return bool(re.match(r'[a-z][a-z0-9+.-]*:', r, re.I)) or r.startswith('//') or r.startswith('\\\\')


def ref_key(ref, page_dir='.'):
    """Normalised site path of a local reference, or None for external and empty ones."""
    ref = html.unescape(ref or '').strip().replace('\\', '/')
    if not ref or ref.startswith('#') or is_external(ref):
        return None
    path = urllib.parse.unquote(urllib.parse.urlsplit(ref).path)
    if not path:
        return None
    path = path.lstrip('/') if path.startswith('/') else posixpath.join(page_dir, path)
    return posixpath.normpath(re.sub(r'/+', '/', path))


def dash_in(text):
    t = html.unescape(text)
    m = DASHES.search(t) or DASHES.search(unicodedata.normalize('NFKC', t))
    return m.group(0) if m else None


def banned_in(text, cfg):
    t = normalise(text)
    for ok in cfg.get('allowed_phrases', []):
        t = t.replace(normalise(ok), ' ')
    return [p for p in cfg.get('banned_phrases', DEFAULT_BANNED)
            if re.search(r'(?<!\w)' + re.escape(normalise(p)) + r'(?!\w)', t)]


class Scan(HTMLParser):
    """Walks a page once: allowlist violations, references, images, sections, figures, people, visible text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.violations, self.refs, self.images = [], [], [], []
        self.sections, self.figures, self.persons, self.people = [], [], [], []
        self.chunks, self.attr_text = [], []
        self.fig = self.section = None
        self.in_caption = self.in_src = 0
        self.src_text = ''
        self.counter = 0

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or '') for k, v in attrs}
        cls = a.get('class', '').split()
        self.counter += 1
        if tag not in ALLOWED:
            self.violations.append('element <%s> is never written by the builder' % tag)
        else:
            bad = sorted(set(a) - ALLOWED[tag])
            if bad:
                self.violations.append('attribute(s) %s on <%s> are never written by the builder' % (', '.join(bad), tag))
        for k in REF_ATTRS:
            if a.get(k):
                vals = [part.strip().split()[0] for part in a[k].split(',') if part.strip()] if k == 'srcset' else [a[k]]
                for v in vals:
                    self.refs.append((v, tag, k, self.counter))
        for k in ('alt', 'title', 'aria-label'):
            if a.get(k):
                self.attr_text.append(a[k])
                for p in self.persons:
                    p['caption'].append(a[k])
        if tag in BLOCK:
            self.chunks.append(' ')
        href = a.get('href') if tag == 'a' else None
        if tag not in VOID:
            self.stack.append((tag, cls, href))
        depth = len(self.stack)
        if tag == 'section':
            self.section = {'classes': cls, 'docs': 0, 'imgs': [], 'chapter': a.get('data-chapter')}
            self.sections.append(self.section)
        if tag == 'li' and 'person' in cls:
            p = {'depth': depth, 'living': 'living' in cls or any(x['living'] for x in self.persons),
                 'deceased': 'data-deceased' in a, 'who': '', 'rel': '', 'years': '', 'other': [], 'caption': [],
                 'fields': [], 'links': 0}
            self.persons.append(p)
            self.people.append(p)
        if self.persons:
            for c in ('who', 'rel', 'years'):
                if c in cls:
                    self.persons[-1]['fields'].append((c, depth))
            if href:
                for p in self.persons:
                    p['links'] += 1
        if tag == 'figure':
            self.fig = {'classes': cls, 'imgs': 0, 'srcs': 0, 'empty_srcs': 0, 'caption': '', 'section': self.section}
            self.figures.append(self.fig)
        if tag == 'figcaption':
            self.in_caption += 1
        if tag == 'small' and 'src' in cls:
            self.in_src += 1
            self.src_text = ''
        if tag == 'svg':
            img = {'src': '(inline map)', 'alt': a.get('aria-label', '').strip(), 'cls': cls, 'figure': self.fig,
                   'section': self.section, 'zoom': None}
            self.images.append(img)
            if self.fig is not None:
                self.fig['imgs'] += 1
        if tag == 'img':
            zoom = next((h for t, _, h in reversed(self.stack) if t == 'a'), None)
            img = {'src': a.get('src', ''), 'alt': a.get('alt', '').strip(), 'cls': cls, 'figure': self.fig,
                   'section': self.section, 'zoom': zoom}
            self.images.append(img)
            if self.fig is not None:
                self.fig['imgs'] += 1
            if self.section is not None:
                self.section['imgs'].append(img)

    def handle_comment(self, data):
        self.violations.append('HTML comment: the builder never writes one (hidden text)')

    def unknown_decl(self, data):
        self.violations.append('CDATA or declaration: the builder never writes one (hidden text)')

    def handle_pi(self, data):
        self.violations.append('processing instruction: the builder never writes one')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag not in ALLOWED:
            self.violations.append('end tag </%s> is never written by the builder' % tag)
        if tag in BLOCK:
            self.chunks.append(' ')
        if tag == 'figcaption' and self.in_caption:
            self.in_caption -= 1
        if tag == 'small' and self.in_src:
            self.in_src -= 1
            if self.fig is not None and self.in_caption:
                if letters(self.src_text) >= 3:
                    self.fig['srcs'] += 1
                else:
                    self.fig['empty_srcs'] += 1
        if tag == 'figure' and self.fig is not None:
            f = self.fig
            if 'doc' in f['classes'] and f['section'] is not None and f['imgs'] and f['srcs'] >= f['imgs']:
                f['section']['docs'] += 1
            self.fig = None
        if tag == 'section':
            self.section = None
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                depth = i + 1
                for p in self.persons:
                    while p['fields'] and p['fields'][-1][1] >= depth:
                        p['fields'].pop()
                while self.persons and self.persons[-1]['depth'] >= depth:
                    self.persons.pop()
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.in_src:
            self.src_text += data
        if self.fig is not None and self.in_caption:
            self.fig['caption'] += data
        for n, p in enumerate(self.persons):
            top = n == len(self.persons) - 1
            if self.in_caption:
                p['caption'].append(data)
            elif top and p['fields']:
                p[p['fields'][-1][0]] += data
            else:
                p['other'].append(data)
        self.chunks.append(data)

    def visible(self):
        return ''.join(self.chunks)


def scan(path):
    with open(path, encoding='utf-8') as f:
        raw = f.read()
    s = Scan()
    s.feed(raw)
    s.close()
    return raw, s


def check_people(s):
    fails = []
    for p in s.people:
        if p['living']:
            who = normalise(p['who'])
            rel = normalise(p['rel'] + ' ' + p['years'])
            if len(who.split()) != 1 or not re.fullmatch(r"[^\W\d_][\w'-]*", who):
                fails.append('a living person shows more than a first name: "%s"' % p['who'].strip()[:60])
            if not rel or len(rel.split()) > 3 or re.search(r"[^\w\s'-]", rel) or re.search(r'\d', rel):
                fails.append("a living person's relation is more than a short term: \"%s\"" % rel[:60])
            other = ' '.join(p['other']).strip()
            if other:
                fails.append('a living person carries other text: "%s"' % other[:60])
            captions = [normalise(c) for c in p['caption']]
            everything = ' '.join(captions + [rel, other.casefold()])
            no_name = re.sub(r'(?<!\w)%s(?!\w)' % re.escape(who), ' ', everything) if who else everything
            if re.search(r'\d', everything) or NUMBER_WORDS.search(everything) or MONTHS.search(no_name):
                fails.append('a living person shows a date or year: "%s"' % everything[:80])
            first = p['who'].strip()
            for c in p['caption']:
                for seg in re.split(r'[.!?:;,()]', re.sub(r'^\s*i\s+', '', html.unescape(c))):
                    words = WORD.findall(seg)
                    for w in words[1:]:
                        if w[0].isupper() and w != first:
                            fails.append('a living person\'s photo text names more than the first name: "%s"' % c.strip()[:60])
                            break
                    else:
                        continue
                    break
            if p['links']:
                fails.append('a living person carries a link')
        else:
            years = html.unescape(p['years']).strip()
            text = normalise(p['rel'] + ' ' + p['years'] + ' ' + ' '.join(p['other']))
            if not p['deceased'] and not DEATH_MARK.search(years):
                fails.append('"%s" has no death year or mark: give one, set "deceased": true, or flag as living'
                             % (p['who'].strip()[:40] or '?'))
            if ALIVE_WORDS.search(text):
                fails.append('"%s" is described as alive but not flagged living' % p['who'].strip()[:40])
    return sorted(set(fails), key=fails.index)


def css_urls(out, key):
    """Local files a stylesheet loads through url() (fonts), as site paths."""
    with open(os.path.join(out, *key.split('/')), encoding='utf-8', errors='replace') as f:
        text = f.read()
    found = set()
    for ref in re.findall(r'url\(\s*["\']?([^"\')]+)', text):
        k = ref_key(ref, posixpath.dirname(key) or '.')
        if k:
            found.add(k)
    return found


def check_assets(out, keys, cfg):
    fails, hashes = [], {}
    keys = set(keys)
    for key in list(keys):
        if key.lower().endswith('.css') and os.path.isfile(os.path.join(out, *key.split('/'))):
            for k in css_urls(out, key):
                if not os.path.isfile(os.path.join(out, *k.split('/'))):
                    fails.append('stylesheet %s loads a missing file %s' % (key, k))
                keys.add(k)
    for key in sorted(keys):
        path = os.path.join(out, *key.split('/'))
        if not os.path.isfile(path):
            continue
        hashes[key] = sha256(path)
        if key.lower().endswith(TEXT_ASSETS):
            with open(path, encoding='utf-8', errors='replace') as f:
                text = f.read()
            if dash_in(text):
                fails.append('asset %s contains a dash U+%04X' % (key, ord(dash_in(text))))
            if key.lower().endswith('.svg') and re.search(r'<\s*(script|foreignobject|iframe|object|embed)\b|\son\w+\s*=|javascript:', text, re.I):
                fails.append('asset %s is an SVG with script or embedded content' % key)
            visible = re.sub(r'<[^>]+>', ' ', text) if key.lower().endswith('.svg') else text
            for ph in banned_in(visible, cfg):
                fails.append('asset %s contains the banned phrase "%s"' % (key, ph))
    return fails, hashes


def common_checks(raw, s, out, page_dir, cfg):
    fails = list(dict.fromkeys(s.violations))
    d = dash_in(raw)
    if d:
        fails.append('dash U+%04X (also caught as an entity or compatibility form)' % ord(d))
    for ph in banned_in(s.visible() + ' ' + ' '.join(s.attr_text), cfg):
        fails.append('banned phrase: "%s"' % ph)
    keys = set()
    for ref, tag, attr, _ in s.refs:
        if tag == 'a' and attr == 'href' and is_external(ref) and not html.unescape(ref).strip().lower().startswith(SAFE_SCHEMES) \
                and not html.unescape(ref).strip().startswith('//'):
            fails.append('link with a script or unknown scheme: %s' % ref[:60])
            continue
        if is_external(ref) and not (tag == 'a' and attr == 'href'):
            fails.append('external reference <%s %s="%s">: pages use local files only' % (tag, attr, ref[:60]))
            continue
        key = ref_key(ref, page_dir)
        if key is None:
            continue
        if not os.path.exists(os.path.join(out, *key.split('/'))):
            fails.append('broken local reference <%s %s="%s">' % (tag, attr, ref))
        elif not key.lower().endswith(HTML_EXT):
            keys.add(key)
    asset_fails, hashes = check_assets(out, keys, cfg)
    return fails + asset_fails, hashes


def check_figures(s, out, page_dir, cfg):
    fails = []
    for img in s.images:
        if letters(img['alt']) < 3:
            fails.append('image without a real alt text: %s' % img['src'])
        if img['figure'] is None:
            fails.append('image outside a figure (no caption): %s' % img['src'])
        elif 'doc' in img['figure']['classes']:
            zkey = ref_key(img['zoom'] or '', page_dir)
            if not zkey or not os.path.isfile(os.path.join(out, *zkey.split('/'))):
                fails.append('document crop does not zoom on click (no link to an existing image): %s' % img['src'])
    for fig in s.figures:
        if fig['imgs'] and fig['srcs'] < fig['imgs']:
            fails.append('figure without a real source line for every image (%d of %d%s)' % (
                fig['srcs'], fig['imgs'], ', %d empty' % fig['empty_srcs'] if fig['empty_srcs'] else ''))
        if not fig['imgs']:
            fails.append('empty figure (class %s)' % ' '.join(fig['classes']))
    owners = {}
    for ref, tag, attr, elem in s.refs:
        key = ref_key(ref, page_dir)
        if key and tag not in ('a', 'link'):
            owners.setdefault(key.casefold(), set()).add(elem)
    for key, who in sorted(owners.items()):
        if len(who) > 1:
            if any(key.startswith(r.casefold()) for r in DEFAULT_REPEATABLE + cfg.get('repeatable', [])):
                continue
            fails.append('image used %dx on the page: %s' % (len(who), key))
    return fails


def check_page(path, out, cfg, entry, index_links):
    fails, warns = [], []
    raw, s = scan(path)
    page_dir = posixpath.dirname(os.path.relpath(path, out).replace(os.sep, '/')) or '.'
    more, hashes = common_checks(raw, s, out, page_dir, cfg)
    fails += more

    fails += check_figures(s, out, page_dir, cfg)

    hero = [x for x in s.sections if 'hero' in x['classes']]
    if not hero:
        fails.append('no hero section')
    for img in (hero[0]['imgs'] if hero else []):
        hay = posixpath.basename((ref_key(img['src'], page_dir) or img['src']).lower()) + ' ' + ' '.join(img['cls'])
        for pat in cfg.get('hero_banned', DEFAULT_HERO_BANNED):
            if re.search(pat, hay):
                fails.append('map or street view image in the hero (/%s/): %s' % (pat, img['src']))
                break
    stories = [x for x in s.sections if 'chapter-story' in x['classes']]
    lo, hi = cfg.get('min_docs_per_chapter', 1), cfg.get('warn_docs_per_chapter', 3)
    for st in stories:
        if st['docs'] < lo:
            fails.append('chapter %s has %d document crops (minimum %d)' % (st['chapter'], st['docs'], lo))
        elif st['docs'] < hi:
            warns.append('chapter %s has %d document crops (aim for %d where they exist)' % (st['chapter'], st['docs'], hi))
    if not 5 <= len(stories) <= 7:
        warns.append('%d chapters (the checklist asks for 5 to 7 where sources allow)' % len(stories))
    words = len(normalise(s.visible()).split())
    if words < 1500:
        warns.append('%d words (the checklist asks for about 1,500 where sources allow)' % words)
    pos = lambda c: next((i for i, x in enumerate(s.sections) if c in x['classes']), None)
    if pos('closing') is None:
        fails.append('no closing scene')
    if pos('wore') is not None and pos('closing') is not None and pos('wore') > pos('closing'):
        fails.append('"what they wore" comes after death and burial')
    if pos('people') is None:
        fails.append('no "people around" section')
    fails += check_people(s)
    for w in (entry or {}).get('living', []):
        extra = set(w.get('keys', w)) - LIVING_KEYS
        if extra:
            warns.append('a living person has more fields in the data than are shown (not built): %s'
                         % ', '.join(sorted(extra)))
    name = os.path.relpath(path, out).replace(os.sep, '/')
    if posixpath.basename(name).startswith('_preview-'):
        if name in index_links:
            fails.append('preview page is linked from the index')
    elif name not in index_links:
        fails.append('page is not linked from index.html (a page must be in the tree, not only at a URL)')
    return list(dict.fromkeys(fails)), warns, hashes


def write_report(out, report):
    os.makedirs(os.path.join(out, '_gate'), exist_ok=True)
    with open(os.path.join(out, '_gate', 'report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass
    if not argv:
        print(__doc__)
        return 2
    out = argv[0]
    try:
        with open(os.path.join(out, '_gate', 'pages.json'), encoding='utf-8') as f:
            manifest = json.load(f)
        idx_raw, idx = scan(os.path.join(out, 'index.html'))
    except (OSError, ValueError) as e:
        print('GATE: cannot read %s (%s); build first with build.py' % (out, e.__class__.__name__))
        return 2
    cfg = manifest.get('gate', {})
    entries = {e['file']: e for e in manifest['pages']}
    index_links = {k for k in (ref_key(r) for r, t, a, _ in idx.refs if t == 'a') if k}

    lines, report = [], {}
    idx_fails, idx_hashes = common_checks(idx_raw, idx, out, '.', cfg)
    idx_fails += check_figures(idx, out, '.', cfg) + check_people(idx)
    overview = manifest.get('overview', [])
    for key in sorted(index_links):
        if posixpath.basename(key).startswith('_preview-'):
            idx_fails.append('links a preview page: %s' % key)
    report['index.html'] = {'status': 'fail' if idx_fails else 'pass', 'fails': idx_fails, 'warns': [],
                            'checked': time.time(), 'sha256': sha256(os.path.join(out, 'index.html')),
                            'assets': idx_hashes}
    lines.append('index.html  %s' % ('NOT PASSED' if idx_fails else 'PASSED'))
    lines += ['  fail: ' + x for x in idx_fails]

    pages = argv[1:] or sorted(set(entries) | {f for f in os.listdir(out) if f.lower().endswith(HTML_EXT)
                                               and f != 'index.html'})
    for page in pages:
        path = os.path.join(out, page)
        hashes, digest = {}, None
        if not os.path.isfile(path):
            fails, warns = ['file missing'], []
        elif page in overview:
            raw, sc = scan(path)
            fails, hashes = common_checks(raw, sc, out, '.', cfg)
            fails += check_figures(sc, out, '.', cfg) + check_people(sc)
            if page not in index_links:
                fails.append('overview page is not linked from index.html')
            fails, warns, digest = list(dict.fromkeys(fails)), [], sha256(path)
        elif page not in entries:
            fails, warns = ['page not built from data (not in _gate/pages.json)'], []
        else:
            fails, warns, hashes = check_page(path, out, cfg, entries.get(page), index_links)
            digest = sha256(path)
        report[page] = {'status': 'fail' if fails else 'pass', 'fails': fails, 'warns': warns,
                        'checked': time.time(), 'sha256': digest, 'assets': hashes}
        lines.append('%s  %s  (%d fail, %d warning)' % (page, 'NOT PASSED' if fails else 'PASSED', len(fails), len(warns)))
        lines += ['  fail: ' + x for x in fails] + ['  warn: ' + x for x in warns]
    write_report(out, report)
    failed = any(r['status'] == 'fail' for r in report.values())
    ref = manifest.get('reference_page')
    print('GATE (deterministic part) %s' % out)
    print('\n'.join(lines))
    print('RESULT: %s. Still required: the eye check by a fresh run against the reference page%s (web/quality-gate.md).'
          % ('NOT PASSED' if failed else 'PASSED', ' "%s"' % ref if ref else ''))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
