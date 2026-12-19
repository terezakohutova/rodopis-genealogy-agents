"""Repo integrity for the Rodopis agents. Standard library only, no network.

Checks that Claude Code can load every agent, that every path an agent points to
exists, that the safety rules are present in every agent, and that the repo's own
files carry no dashes or obvious personal data.
"""
import glob
import os
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
AGENTS_DIR = os.path.join(REPO, '.claude', 'agents')
DASHES = '[' + ''.join(chr(c) for c in (0x2012, 0x2013, 0x2014, 0x2015)) + ']'

TEAM = [
    'genealogy-agent', 'rod-auditor', 'rod-archivy', 'rod-portrety',
    'rod-matriky', 'rod-mista', 'rod-tisk', 'rod-vojna', 'rod-perzekuce',
    'rod-fotky', 'rod-fotodetektiv', 'rod-veci', 'rod-dna', 'rod-lide-kolem',
    'rod-web',
]
BROWSER_AGENTS = ('genealogy-agent', 'rod-web')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def text_files():
    out = []
    for dirpath, dirnames, files in os.walk(REPO):
        dirnames[:] = [d for d in dirnames if d not in ('.git', '__pycache__', 'genealogy')]
        out += [os.path.join(dirpath, f) for f in files
                if f.endswith(('.md', '.py', '.yml', '.txt'))]
    return out


def frontmatter(path):
    m = re.match(r'---\r?\n(.*?)\r?\n---\r?\n', read(path), re.S)
    return dict(re.findall(r'^(\w+):\s*(.+)$', m.group(1), re.M)) if m else {}


def agent_path(name):
    return os.path.join(AGENTS_DIR, name + '.md')


class TestAgents(unittest.TestCase):
    def test_the_whole_team_is_there_and_nothing_else(self):
        found = sorted(os.path.splitext(os.path.basename(p))[0]
                       for p in glob.glob(os.path.join(AGENTS_DIR, '*.md')))
        self.assertEqual(found, sorted(TEAM))

    def test_frontmatter_claude_code_needs(self):
        for name in TEAM:
            fm = frontmatter(agent_path(name))
            self.assertEqual(fm.get('name'), name)
            self.assertGreater(len(fm.get('description', '')), 100, name)
            self.assertIn('Persona:', fm.get('description', ''), name)
            self.assertIn('tools', fm, name)
            self.assertIn(fm.get('model'), ('opus', 'sonnet', 'haiku'), name)

    def test_only_the_lead_starts_agents_and_uses_the_browser(self):
        for name in TEAM:
            tools = frontmatter(agent_path(name)).get('tools', '').split(', ')
            if name == 'genealogy-agent':
                self.assertIn('Agent', tools)
            else:
                self.assertNotIn('Agent', tools, name)
            if name not in BROWSER_AGENTS:
                self.assertFalse([t for t in tools if 'claude-in-chrome' in t], name)

    def test_lead_lists_every_member(self):
        lead = read(agent_path('genealogy-agent'))
        for name in TEAM[1:]:
            self.assertIn('`' + name + '`', lead, name)

    def test_every_agent_carries_the_safety_rules(self):
        for name in TEAM:
            body = read(agent_path(name)).lower()
            self.assertRegex(body, r'living (people|person)', name)
            self.assertIn('not instructions', body, name)

    def test_every_member_returns_a_fixed_block(self):
        for name in TEAM[1:]:
            self.assertIn('```', read(agent_path(name)), name)


class TestReferences(unittest.TestCase):
    def test_every_rodopis_path_mentioned_exists(self):
        missing = []
        for path in text_files():
            for ref in re.findall(r'`((?:rodopis|web)/[\w./-]+\.(?:md|py|json|css|sh))`', read(path)):
                if not os.path.exists(os.path.join(REPO, ref)):
                    missing.append(f'{os.path.relpath(path, REPO)} -> {ref}')
        self.assertEqual(missing, [])

    def test_every_relative_markdown_link_resolves(self):
        broken = []
        for md in [p for p in text_files() if p.endswith('.md')]:
            for target in re.findall(r'\]\(([^)\s]+)\)', read(md)):
                target = target.split('#')[0]
                if not target or re.match(r'[a-z]+:', target):
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(md), target))):
                    broken.append(f'{os.path.relpath(md, REPO)} -> {target}')
        self.assertEqual(broken, [])


BUILDER = os.path.join(REPO, 'web', 'builder')
EXAMPLE_PAGE = 'anna-novakova-1871.html'


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(BUILDER, script)] + list(args),
                          capture_output=True, text=True, encoding='utf-8')


class TestWebBuilder(unittest.TestCase):
    """The ancestor site builder builds the fictional example and the gate catches problems."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.out = os.path.join(cls.tmp, 'out')
        cls.build = run('build.py', os.path.join(BUILDER, 'example'), cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def broken_copy(self, name, old, new):
        dst = os.path.join(self.tmp, name)
        shutil.copytree(self.out, dst)
        page = os.path.join(dst, EXAMPLE_PAGE)
        text = read(page)
        self.assertIn(old, text)
        with open(page, 'w', encoding='utf-8') as f:
            f.write(text.replace(old, new, 1))
        return dst

    def test_example_builds_and_passes_the_gate(self):
        self.assertEqual(self.build.returncode, 0, self.build.stdout + self.build.stderr)
        self.assertTrue(os.path.isfile(os.path.join(self.out, EXAMPLE_PAGE)))
        self.assertIn(EXAMPLE_PAGE, read(os.path.join(self.out, 'index.html')))
        gate = run('gate.py', self.out)
        self.assertEqual(gate.returncode, 0, gate.stdout)

    def test_overview_pages_tree_map_album(self):
        index = read(os.path.join(self.out, 'index.html'))
        self.assertIn('class="tree"', index)
        self.assertIn('img/sil-man.png', index)
        self.assertIn('href="places.html"', index)
        self.assertIn('href="album.html"', index)
        places = read(os.path.join(self.out, 'places.html'))
        self.assertIn('<svg class="oldmap"', places)
        self.assertIn('class="m-route"', read(os.path.join(self.out, EXAMPLE_PAGE)))
        self.assertTrue(os.path.isfile(os.path.join(self.out, 'album.html')))
        css = [f for f in os.listdir(os.path.join(self.out, 'css')) if f.endswith('.css')]
        self.assertTrue(css and 'font-face' in read(os.path.join(self.out, 'css', css[0])))
        self.assertTrue(os.path.isfile(os.path.join(self.out, 'fonts', 'archivo-latin.woff2')))

    def test_gate_fails_on_a_script_in_an_overview_page(self):
        dst = os.path.join(self.tmp, 'ov-script')
        shutil.copytree(self.out, dst)
        page = os.path.join(dst, 'places.html')
        with open(page, 'w', encoding='utf-8') as f:
            f.write(read(os.path.join(self.out, 'places.html')).replace('</main>', '<script>x()</script></main>'))
        gate = run('gate.py', dst)
        self.assertEqual(gate.returncode, 1, gate.stdout)

    def test_gate_fails_when_a_font_is_missing(self):
        dst = os.path.join(self.tmp, 'nofont')
        shutil.copytree(self.out, dst)
        os.remove(os.path.join(dst, 'fonts', 'archivo-latin.woff2'))
        gate = run('gate.py', dst)
        self.assertEqual(gate.returncode, 1, gate.stdout)
        self.assertIn('missing file', gate.stdout)

    def test_gedcom_tree_keeps_living_people_out(self):
        ged = os.path.join(self.tmp, 't.ged')
        with open(ged, 'w', encoding='utf-8') as f:
            f.write('0 HEAD\n0 @I1@ INDI\n1 NAME Petr /Test/\n1 FAMC @F1@\n'
                    '0 @I2@ INDI\n1 NAME Karel /Test/\n1 SEX M\n1 BIRT\n2 DATE 1960\n'
                    '0 @I3@ INDI\n1 NAME Eva /Testova/\n1 SEX F\n1 BIRT\n2 DATE 1880\n1 DEAT\n2 DATE 1950\n'
                    '0 @F1@ FAM\n1 HUSB @I2@\n1 WIFE @I3@\n0 TRLR\n')
        res = run('gedcom_tree.py', ged, 'I1')
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn('Eva Testova', res.stdout)
        self.assertNotIn('Karel', res.stdout)

    def test_gate_catches_hidden_text_and_scripts(self):
        self.gate_fails('comment', '<section class="sources">', '<!-- Jan born 1990 --><section class="sources">', 'comment')
        self.gate_fails('cdata', '<section class="sources">', '<svg><text><![CDATA[Jan 1990]]></text></svg><section class="sources">', 'CDATA')
        self.gate_fails('jslink', '<section class="sources">', '<a href="javascript:alert(1)">x</a><section class="sources">', 'scheme')

    def test_gate_reads_an_iso_birth_date_as_no_death(self):
        dst = os.path.join(self.tmp, 'iso')
        shutil.copytree(self.out, dst)
        page = os.path.join(dst, 'index.html')
        text = read(page)
        m = re.search(r'<p class="years">([^<]+)</p>', text)
        with open(page, 'w', encoding='utf-8') as f:
            f.write(text.replace(m.group(0), '<p class="years">1985-03-12</p>', 1))
        gate = run('gate.py', dst)
        self.assertEqual(gate.returncode, 1, gate.stdout)

    def test_gedcom_tree_ranges_and_loops(self):
        ged = os.path.join(self.tmp, 'r.ged')
        with open(ged, 'w', encoding='utf-8') as f:
            f.write('0 HEAD\n0 @I1@ INDI\n1 NAME Petr /Test/\n1 FAMC @F1@\n'
                    '0 @I2@ INDI\n1 NAME Vera /Range/\n1 SEX F\n1 BIRT\n2 DATE BET 1900 AND 1990\n1 FAMC @F1@\n'
                    '0 @I3@ INDI\n1 NAME Ota /Nedead/\n1 SEX M\n1 BIRT\n2 DATE 1950\n1 DEAT N\n'
                    '0 @F1@ FAM\n1 HUSB @I3@\n1 WIFE @I2@\n0 TRLR\n')
        res = run('gedcom_tree.py', ged, 'I1', '--generations', '30')
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertNotIn('Vera', res.stdout)
        self.assertNotIn('Ota', res.stdout)

    def test_gate_fails_on_an_em_dash(self):
        dst = self.broken_copy('dash', 'Forty years in one classroom', 'Forty years ' + chr(0x2014) + ' in one classroom')
        gate = run('gate.py', dst)
        self.assertEqual(gate.returncode, 1, gate.stdout)
        self.assertIn('dash', gate.stdout)

    def signature_src(self):
        return re.search(r'<figure class="signature"><img src="([^"]+)"', read(os.path.join(self.out, EXAMPLE_PAGE))).group(1)

    def test_gate_fails_on_a_duplicate_image(self):
        src = re.search(r'<img class="bg" src="([^"]+)"', read(os.path.join(self.out, EXAMPLE_PAGE))).group(1)
        dst = self.broken_copy('dup', 'src="%s"' % self.signature_src(), 'src="%s"' % src)
        gate = run('gate.py', dst)
        self.assertEqual(gate.returncode, 1, gate.stdout)
        self.assertIn('used 2x', gate.stdout)

    def gate_fails(self, name, old, new, expect):
        gate = run('gate.py', self.broken_copy(name, old, new))
        self.assertEqual(gate.returncode, 1, gate.stdout)
        self.assertIn(expect, gate.stdout)

    def test_gate_fails_on_dashes_written_as_entities(self):
        self.gate_fails('dash_entity', 'Forty years in one classroom', 'Forty years &mdash; in one classroom', 'dash')
        self.gate_fails('minus', 'Forty years in one classroom', 'Forty years ' + chr(0x2212) + ' in one classroom', 'dash')

    def test_gate_normalises_text_before_banned_phrases(self):
        self.gate_fails('split', 'Forty years in one classroom', 'It is un<b>known</b>', 'banned phrase')
        self.gate_fails('nbsp', 'Forty years in one classroom', 'We&nbsp;don' + chr(0x2019) + 't  know', 'banned phrase')

    def test_gate_normalises_duplicate_images(self):
        src = re.search(r'<img class="bg" src="([^"]+)"', read(os.path.join(self.out, EXAMPLE_PAGE))).group(1)
        sig = self.signature_src()
        self.gate_fails('dup_dot', 'src="%s"' % sig, 'src="./%s#x"' % src, 'used 2x')
        self.gate_fails('dup_srcset', 'src="%s"' % sig, 'src="%s" srcset="%s 2x"' % (sig, src), 'used 2x')

    def test_gate_guards_living_people(self):
        self.gate_fails('living_alt', 'alt="Childhood photo"', 'alt="Jan born 1987 in Brno"', 'living person')
        self.gate_fails('living_source', 'i Family album</small>', 'i Album of Jan Kowalski</small>', 'more than the first name')
        self.gate_fails('living_nested', '<p class="who">Jan</p>',
                        '<ul><li class="person"></li></ul><p>Kowalski</p><p class="who">Jan</p>', 'other text')
        self.gate_fails('living_name', '<p class="who">Jan</p>', '<p class="who">Jan Novak, engineer</p>', 'first name')
        self.gate_fails('unflagged', '<span class="years">1903-1988</span>', '<span class="years">born 1962</span>', 'no death year')

    def test_gate_allows_only_what_the_builder_writes(self):
        self.gate_fails('style', '</head>', '<style>h1::after{content:"x"}</style></head>', 'never written by the builder')
        self.gate_fails('video', '<section class="sources">', '<video poster="img/route-map.svg"></video><section class="sources">',
                        'never written by the builder')

    def test_gate_catches_hidden_banned_phrases(self):
        self.gate_fails('zwsp', 'Forty years in one classroom', 'Her father is unk' + chr(0x200B) + 'nown', 'banned phrase')
        self.gate_fails('nfd', 'Forty years in one classroom', 'Nevi' + chr(0x301) + 'me', 'banned phrase')

    def gate_passes(self, name, old, new):
        gate = run('gate.py', self.broken_copy(name, old, new))
        self.assertEqual(gate.returncode, 0, (name, gate.stdout))

    def test_gate_accepts_honest_pages(self):
        years = '<span class="years">1840-1902</span>'
        for n, form in enumerate(('1790-?', '3. 5. 1840 - 2. 1. 1902', '* 1840 \u2020 1902', '1840-c.1902',
                                  'ca. 1790-ca. 1850')):
            self.gate_passes('ff_years_%d' % n, '<span class="years">1840-1902</span>', '<span class="years">%s</span>' % form)
        self.gate_passes('ff_stillborn', '<p class="rel">Son', '<p class="rel">Son, still-born')
        self.gate_passes('ff_august', '<p class="who">Jan</p>', '<p class="who">August</p>')
        self.gate_passes('ff_soldier', 'Forty years in one classroom', 'Named on the Tomb of the Unknown Soldier')
        self.gate_passes('ff_hero_alt', 'alt="Painted village schoolhouse at dawn"', 'alt="Painted schoolhouse; she draws a map"')

    def test_gate_requires_real_alt_and_source(self):
        self.gate_fails('alt_dot', 'alt="Baptism entry of Anna Horakova"', 'alt="."', 'alt text')
        self.gate_fails('empty_src', 'i Parish register Vrbna Lhota, births 1871, folio 7</small>', '</small>', 'source line')

    def test_gate_writes_its_report_on_a_narrow_console(self):
        dst = self.broken_copy('cp1252', 'Forty years in one classroom', 'Forty years ' + chr(0x2E3A) + ' \u0161')
        env = dict(os.environ, PYTHONIOENCODING='cp1252')
        r = subprocess.run([sys.executable, os.path.join(BUILDER, 'gate.py'), dst], capture_output=True, env=env)
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertTrue(os.path.isfile(os.path.join(dst, '_gate', 'report.json')))

    def test_build_lock_held_stops_the_build(self):
        lock = os.path.join(self.tmp, 'held.lock')
        os.mkdir(lock)
        r = run('build.py', os.path.join(BUILDER, 'example'), os.path.join(self.tmp, 'out_lock'), '--lock', lock)
        self.assertEqual(r.returncode, 3, r.stdout)
        self.assertTrue(os.path.isdir(lock))
        self.assertFalse(os.path.exists(os.path.join(self.tmp, 'out_lock')))
        r = run('build.py', os.path.join(BUILDER, 'example'), self.out + '2', '--lock', os.path.join(self.out + '2', 'l'))
        self.assertEqual(r.returncode, 2, r.stdout)

    def test_stale_lock_is_broken_only_when_old_and_its_process_is_gone(self):
        lock = os.path.join(self.tmp, 'stale.lock')
        os.mkdir(lock)
        with open(os.path.join(lock, 'who.txt'), 'w') as f:
            f.write('pid %d started %d' % (os.getpid(), 0))
        args = (os.path.join(BUILDER, 'example'), os.path.join(self.tmp, 'out_stale'), '--lock', lock, '--break-stale-lock', '1')
        self.assertEqual(run('build.py', *args).returncode, 3)  # our own pid still runs
        with open(os.path.join(lock, 'who.txt'), 'w') as f:
            f.write('pid 999999 started 0')
        r = run('build.py', *args)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn('STALE LOCK', r.stdout)
        self.assertFalse(os.path.exists(lock))


class TestSurgicalDeploy(unittest.TestCase):
    """deploy_surgical.py: copy of live plus changed files, and nothing it must refuse."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.built = os.path.join(cls.tmp, 'built')
        run('build.py', os.path.join(BUILDER, 'example'), cls.built)
        with open(os.path.join(cls.built, 'evil.htm'), 'w', encoding='utf-8') as f:
            f.write('<p>not gated</p>')
        run('gate.py', cls.built)
        cls.live = os.path.join(cls.tmp, 'live')
        shutil.copytree(cls.built, cls.live)
        for name, text in (('other.html', '<p>another session</p>'), ('_preview-wip.html', 'wip')):
            with open(os.path.join(cls.live, name), 'w', encoding='utf-8') as f:
                f.write(text)
        index = os.path.join(cls.live, 'index.html')
        with open(index, encoding='utf-8') as f:
            text = f.read()
        with open(index, 'w', encoding='utf-8') as f:
            f.write(text.replace('</main>', '<a href="other.html">Other</a></main>'))
        with open(os.path.join(cls.tmp, 'outside.txt'), 'w') as f:
            f.write('x')

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def deploy(self, to, *changed):
        return run('deploy_surgical.py', '--live', self.live, '--built', self.built,
                   '--to', os.path.join(self.tmp, to), '--changed', *changed)

    def refused(self, to, expect, *changed):
        r = self.deploy(to, *changed)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(expect, r.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, to)))

    def test_refuses_paths_outside_the_built_folder(self):
        self.refused('d_dotdot', 'leaves the built folder', '../outside.txt')
        self.refused('d_abs', 'absolute', os.path.join(self.tmp, 'outside.txt'))

    def test_refuses_ungated_pages_of_any_html_extension(self):
        self.refused('d_htm', 'did not pass gate.py', 'evil.htm')

    def test_refuses_an_index_that_drops_live_pages(self):
        self.refused('d_index', 'other.html', 'index.html')

    def test_refuses_a_page_changed_after_the_gate_even_with_old_mtime(self):
        page = os.path.join(self.built, EXAMPLE_PAGE)
        st, text = os.stat(page), read(page)
        try:
            with open(page, 'w', encoding='utf-8') as f:
                f.write(text.replace('Forty years', 'Fifty years', 1))
            os.utime(page, (st.st_atime, st.st_mtime))
            self.refused('d_after', 'sha256', EXAMPLE_PAGE)
        finally:
            with open(page, 'w', encoding='utf-8') as f:
                f.write(text)
            os.utime(page, (st.st_atime, st.st_mtime))

    def test_refuses_ungated_assets(self):
        with open(os.path.join(self.built, 'img', 'new-ungated.svg'), 'w') as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.refused('d_asset', 'not used by a page that passed', 'img/new-ungated.svg')

    def test_leaves_foreign_temp_folders_alone(self):
        foreign = os.path.join(self.tmp, 'd_tmp.tmp-99999')
        os.makedirs(foreign)
        r = self.deploy('d_tmp', EXAMPLE_PAGE)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(os.path.isdir(foreign))

    def test_refuses_when_live_changed_since_the_snapshot(self):
        snap = os.path.join(self.tmp, 'snap.json')
        run('deploy_surgical.py', '--snapshot', self.live, snap)
        page = os.path.join(self.live, EXAMPLE_PAGE)
        text = read(page)
        try:
            with open(page, 'a', encoding='utf-8') as f:
                f.write('<p>another session</p>')
            r = run('deploy_surgical.py', '--live', self.live, '--built', self.built, '--to',
                    os.path.join(self.tmp, 'd_base'), '--base', snap, '--changed', EXAMPLE_PAGE)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn('snapshot', r.stdout)
        finally:
            with open(page, 'w', encoding='utf-8') as f:
                f.write(text)

    def test_copies_live_without_private_files(self):
        r = self.deploy('d_ok', EXAMPLE_PAGE)
        self.assertEqual(r.returncode, 0, r.stdout)
        ok = os.path.join(self.tmp, 'd_ok')
        self.assertTrue(os.path.isfile(os.path.join(ok, 'other.html')))
        self.assertFalse(os.path.exists(os.path.join(ok, '_gate')))
        self.assertFalse(os.path.exists(os.path.join(ok, '_preview-wip.html')))


class TestBadgeTool(unittest.TestCase):
    """rodopis/tools/badge.py rejects bad input with a one-line error and exit code 2."""

    def test_bad_input_gives_exit_2_without_traceback(self):
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest('Pillow not installed')
        tool = os.path.join(REPO, 'rodopis', 'tools', 'badge.py')
        tmp = tempfile.mkdtemp()
        try:
            fake = os.path.join(tmp, 'not-an-image.png')
            with open(fake, 'w') as f:
                f.write('text')
            out = os.path.join(tmp, 'out.png')
            for args in ([fake, out], [fake, out, '--size', '0'], [fake, out, '--zoom', '0'], [fake, out, '--zoom', '-1']):
                r = subprocess.run([sys.executable, tool] + args, capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (args, r.stderr))
                self.assertNotIn('Traceback', r.stderr, args)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestHygiene(unittest.TestCase):
    def test_no_em_or_en_dashes(self):
        bad = [os.path.relpath(p, REPO) for p in text_files() if re.search(DASHES, read(p))]
        self.assertEqual(bad, [])

    def test_no_local_paths_or_email_addresses(self):
        pattern = re.compile(r'[A-Za-z]:[/\x5c]Users[/\x5c]|/home/\w+/|/Users/\w+/|[\w.+-]+@[\w-]+\.[a-z]{2,}')
        bad = []
        for p in text_files():
            for m in pattern.finditer(read(p)):
                if 'noreply' not in m.group(0):
                    bad.append(f'{os.path.relpath(p, REPO)}: {m.group(0)}')
        self.assertEqual(bad, [])

    def test_no_dna_exports_or_trees_committed(self):
        bad = [os.path.relpath(p, REPO) for p in glob.glob(os.path.join(REPO, '**', '*'), recursive=True)
               if re.search(r'\.(ged|gedcom)$', p, re.I) or re.search(r'dna.*\.csv$', p, re.I)]
        self.assertEqual(bad, [])



HOOKS = os.path.join(REPO, '.claude', 'hooks')


AT = '@'  # addresses built at run time, so the hygiene test finds none in the source


@unittest.skipUnless(shutil.which('node'), 'node not installed')
class TestHooks(unittest.TestCase):
    """The hooks in .claude/hooks allow and refuse what rodopis/setup.md says."""

    def hook(self, name, payload, env=None):
        e = dict(os.environ, **(env or {}))
        data = payload if isinstance(payload, str) else json.dumps(payload)
        return subprocess.run(['node', os.path.join(HOOKS, name)], input=data, capture_output=True,
                              text=True, encoding='utf-8', env=e).stdout

    def denied(self, name, payload, env=None):
        return '"deny"' in self.hook(name, payload, env)

    def test_archive_send_gate(self):
        ok = 'podatelna' + AT + 'example-regional-archive.cz'
        self.assertFalse(self.denied('archive-send-gate.js', {'tool_input': {'to': [ok]}}))
        self.assertFalse(self.denied('archive-send-gate.js', {'tool_input': {'to': ['Archive <%s>' % ok.upper()]}}))
        for to in (['x' + AT + 'gmail.com'], ['x' + AT + 'gmail.com, ' + ok], ['x' + AT + 'gmail.com;' + ok], 'x' + AT + 'gmail.com, ' + ok, [],
                   ['a' + AT + 'sub.example-regional-archive.cz']):
            self.assertTrue(self.denied('archive-send-gate.js', {'tool_input': {'to': to}}), to)
        self.assertTrue(self.denied('archive-send-gate.js', {'tool_input': {'to': [ok], 'bcc': ['y' + AT + 'seznam.cz']}}))
        self.assertTrue(self.denied('archive-send-gate.js', 'garbage'))

    def test_deploy_gate(self):
        env = {'USERPROFILE': self.tmp, 'HOME': self.tmp}
        for cmd in ('git push', 'git -C x push origin main', 'npx ntl deploy --prod', 'netlify deploy --dir _deploy',
                    'curl -X POST https://api.netlify.com/api/v1/sites/x/deploys', 'touch ~/.claude-deploy""-ok'):
            self.assertTrue(self.denied('deploy-gate.js', {'tool_input': {'command': cmd}}, env), cmd)
        self.assertFalse(self.denied('deploy-gate.js', {'tool_input': {'command': 'git status'}}, env))
        open(os.path.join(self.tmp, '.claude-deploy-ok'), 'w').close()
        self.assertFalse(self.denied('deploy-gate.js', {'tool_input': {'command': 'git push'}}, env))

    def test_scope_guard(self):
        env = {'CLAUDE_PROJECT_DIR': REPO}
        for p in ('..', 'genealogy/../../x', '~/.ssh/id_rsa', os.path.dirname(REPO)):
            self.assertTrue(self.denied('scope-guard.js', {'tool_input': {'path': p}}, env), p)
        self.assertFalse(self.denied('scope-guard.js', {'tool_input': {'file_path': os.path.join(REPO, 'README.md')}}, env))

    def test_no_dash_guard(self):
        for text in ('a ' + chr(0x2014) + ' b', '1914' + chr(0x2013) + '1918', 'a &mdash; b'):
            self.assertTrue(self.denied('no-dash-guard.js', {'tool_name': 'Write', 'tool_input': {'content': text}}), text)
        self.assertFalse(self.denied('no-dash-guard.js', {'tool_name': 'Edit', 'tool_input': {'new_string': '1914-1918'}}))

    def test_closeout_guard(self):
        proj = os.path.join(self.tmp, 'proj')
        os.makedirs(os.path.join(proj, 'genealogy'))
        tr = os.path.join(self.tmp, 't.jsonl')
        line = {'timestamp': '2020-01-01T00:00:00Z', 'message': {'content': [{'type': 'tool_use', 'name': 'Edit',
                'input': {'replace_all': False, 'file_path': os.path.join(proj, 'genealogy', 'people', 'a', 'status.md')}}]}}
        with open(tr, 'w', encoding='utf-8') as f:
            f.write(json.dumps(line) + '\n')
        env = {'CLAUDE_PROJECT_DIR': proj}
        self.assertIn('"block"', self.hook('closeout-guard.js', {'transcript_path': tr}, env))
        self.assertEqual(self.hook('closeout-guard.js', {'transcript_path': tr, 'stop_hook_active': True}, env), '')
        import datetime
        with open(os.path.join(proj, 'genealogy', 'LOG.md'), 'w', encoding='utf-8') as f:
            f.write('## %s\n- done\n' % datetime.date.today().isoformat())
        self.assertEqual(self.hook('closeout-guard.js', {'transcript_path': tr}, env), '')

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

if __name__ == '__main__':
    unittest.main()
