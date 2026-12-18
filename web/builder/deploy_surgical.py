"""Assemble a surgical deploy folder: a copy of the LIVE site plus only the changed files.

Usage:
    python web/builder/deploy_surgical.py --live LIVE_COPY --built OUT_DIR --to DEPLOY_DIR
        --changed page.html img/new-file.jpg ... [--dry-run] [--allow-unlink] [--base SNAPSHOT.json]
    python web/builder/deploy_surgical.py --snapshot LIVE_COPY SNAPSHOT.json

LIVE_COPY   a folder holding exactly what is live now (downloaded from the host, or the
            folder of the last deploy). It is never modified.
OUT_DIR     the folder build.py wrote, after gate.py ran on it.
DEPLOY_DIR  a new folder outside LIVE_COPY and OUT_DIR; never overwritten.

What it does (web/deploy.md):
1. Refuses when a changed path is absolute or leaves OUT_DIR; when a changed page (.html,
   .htm, .xhtml, any case) is a _preview- page, did not pass gate.py, or was rebuilt after
   the gate ran (sha256 in the gate report); when an asset is not used by a page that passed
   the gate, or changed after it; when a file type is not a known web asset; when a changed image would
   overwrite a live file of the same name with other bytes (a changed image needs a new
   name, caches keep the old one); when a changed page refers to a local file that is
   neither live nor in the change list; when a changed page is not linked from the index the
   deploy folder will have; when a new index.html drops links to pages the live index
   links (unless --allow-unlink); and, with --base, when a live file you change has
   changed since your session took its snapshot (another session deployed it).
2. Copies LIVE_COPY into a new temporary folder (tempfile.mkdtemp next to DEPLOY_DIR)
   without _gate/, _preview- pages and manifests, copies the changed files over it, and
   renames it to DEPLOY_DIR only at the end. A failure removes only that temporary
   folder. Nothing in LIVE_COPY or OUT_DIR is touched.
3. Writes DEPLOY_DIR.manifest.json next to the folder (what changed, from where, sha1);
   an existing manifest is never overwritten (a timestamped name is used instead).
4. Prints the commands for the user: the deploy and the check that the site answers 401
   without a password. It calls no hosting tool itself.

Python 3 standard library only.
"""
import argparse
import hashlib
import json
import os
import posixpath
import re
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate  # noqa: E402  (shared HTML scanner and reference normalising)

PAGE_EXT = gate.HTML_EXT
ASSET_EXT = ('.css', '.js', '.mjs', '.svg', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif', '.ico',
             '.woff', '.woff2', '.mp4', '.webm', '.pdf', '.txt', '.json', '.xml')
HOST_FILES = ('_headers', '_redirects')


def sha1(path):
    h = hashlib.sha1()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def inside(path, folder):
    path, folder = os.path.normcase(os.path.realpath(path)), os.path.normcase(os.path.realpath(folder))
    return path == folder or path.startswith(folder.rstrip(os.sep) + os.sep)


def never_deployed(rel):
    parts = rel.split('/')
    name = parts[-1]
    return ('_gate' in parts or name.startswith('_preview-') or name.endswith('.manifest.json')
            or (name.startswith('_') and name not in HOST_FILES))


def ignore_private(_dir, names):
    return [n for n in names if n == '_gate' or n.startswith('_preview-') or n.endswith('.manifest.json')]


def snapshot(live, out):
    hashes = {}
    for dirpath, dirnames, files in os.walk(live):
        for f in files:
            full = os.path.join(dirpath, f)
            hashes[os.path.relpath(full, live).replace(os.sep, '/')] = gate.sha256(full)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'live': os.path.abspath(live), 'taken': time.strftime('%Y-%m-%d %H:%M:%S'), 'sha256': hashes},
                  f, indent=1)
    print('snapshot of %d live file(s) written to %s; pass it as --base when you deploy' % (len(hashes), out))
    return 0


def main(argv):
    if argv[:1] == ['--snapshot']:
        if len(argv) != 3:
            print('usage: deploy_surgical.py --snapshot LIVE_COPY SNAPSHOT.json')
            return 2
        return snapshot(argv[1], argv[2])
    ap = argparse.ArgumentParser(description='Assemble a surgical deploy folder (web/deploy.md).')
    ap.add_argument('--live', required=True)
    ap.add_argument('--built', required=True)
    ap.add_argument('--to', required=True)
    ap.add_argument('--changed', nargs='+', required=True)
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--allow-unlink', action='store_true', help='let a new index.html drop links to live pages')
    ap.add_argument('--base', help='snapshot taken with --snapshot at the start of the session')
    a = ap.parse_args(argv)
    live, built, to = a.live, a.built, a.to.rstrip('/\\')
    problems = []
    if not os.path.isdir(live):
        problems.append('live copy not found: %s' % live)
    if not os.path.isdir(built):
        problems.append('built folder not found: %s' % built)
    if os.path.lexists(to):
        problems.append('deploy folder already exists, pick a new name: %s' % to)
    for name, folder in (('live copy', live), ('built folder', built)):
        if os.path.isdir(folder) and (inside(to, folder) or inside(folder, to)):
            problems.append('deploy folder must be outside the %s and not contain it' % name)
    try:
        with open(os.path.join(built, '_gate', 'report.json'), encoding='utf-8') as f:
            report = json.load(f)
    except (OSError, ValueError):
        report = {}
        problems.append('no gate report in %s/_gate/report.json: run gate.py first' % built)
    base = {}
    if a.base:
        try:
            with open(a.base, encoding='utf-8') as f:
                base = json.load(f)['sha256']
        except (OSError, ValueError, KeyError):
            problems.append('cannot read the snapshot %s' % a.base)
    gated_assets = {}
    for page, r in report.items():
        if r.get('status') == 'pass':
            for key, digest in (r.get('assets') or {}).items():
                gated_assets.setdefault(key, set()).add(digest)

    changed = []
    for raw in a.changed:
        r = raw.replace('\\', '/')
        if os.path.isabs(raw) or r.startswith('/') or re.match(r'[A-Za-z]:', r):
            problems.append('%s: absolute paths are refused; give paths relative to the built folder' % raw)
            continue
        rel = posixpath.normpath(r)
        if rel.startswith('../') or rel == '..' or '..' in rel.split('/') or rel == '.':
            problems.append('%s: leaves the built folder' % raw)
            continue
        if not inside(os.path.join(built, *rel.split('/')), built):
            problems.append('%s: resolves outside the built folder (link?)' % raw)
            continue
        if rel not in changed:
            changed.append(rel)
    changed_set = set(changed)

    for rel in changed:
        src = os.path.join(built, *rel.split('/'))
        ext = os.path.splitext(rel)[1].lower()
        if never_deployed(rel):
            problems.append('%s: previews, _gate and underscore files are never deployed' % rel)
            continue
        if not os.path.isfile(src):
            problems.append('%s: not a file in the built folder' % rel)
            continue
        if ext in PAGE_EXT:
            r = report.get(rel)
            if not r or r.get('status') != 'pass':
                problems.append('%s: did not pass gate.py' % rel)
            elif r.get('sha256') != gate.sha256(src):
                problems.append('%s: changed after the gate ran (sha256 differs); run gate.py again' % rel)
            raw, s = gate.scan(src)
            page_dir = posixpath.dirname(rel) or '.'
            for ref, tag, attr, _ in s.refs:
                key = gate.ref_key(ref, page_dir)
                if key and key not in changed_set and not os.path.exists(os.path.join(live, *key.split('/'))):
                    problems.append('%s refers to %s, which is neither live nor in the change list' % (rel, ref))
            if rel == 'index.html' and not a.allow_unlink and os.path.isfile(os.path.join(live, 'index.html')):
                old_raw, old = gate.scan(os.path.join(live, 'index.html'))
                pages = lambda sc: {k for k in (gate.ref_key(h) for h, tg, at, _ in sc.refs if tg == 'a')
                                    if k and k.lower().endswith(PAGE_EXT)}
                dropped = sorted(pages(old) - pages(s))
                if dropped:
                    problems.append('index.html would drop live pages (other sessions\' work?): %s; '
                                    'rebuild with them or pass --allow-unlink' % ', '.join(dropped))
        elif ext in ASSET_EXT or rel in HOST_FILES:
            old = os.path.join(live, *rel.split('/'))
            if os.path.isfile(old) and sha1(old) != sha1(src):
                problems.append('%s: a live file with this name has other content; give the changed file a new name' % rel)
            if rel in HOST_FILES:
                print('WARNING: host file %s is not checked by the gate; read it before you deploy' % rel)
            elif gate.sha256(src) not in gated_assets.get(rel, set()):
                problems.append('%s: not used by a page that passed gate.py, or changed after the gate' % rel)
        else:
            problems.append('%s: unknown file type, refused (pages: %s)' % (rel, ', '.join(PAGE_EXT)))

    final_index = os.path.join(built if 'index.html' in changed_set else live, 'index.html')
    if os.path.isfile(final_index):
        _, idx = gate.scan(final_index)
        linked = {k for k in (gate.ref_key(h) for h, tg, at, _ in idx.refs if tg == 'a') if k}
        for rel in changed:
            if rel.lower().endswith(PAGE_EXT) and rel != 'index.html' and rel not in linked:
                problems.append('%s is not linked from the index the deploy folder will have; '
                                'change index.html too' % rel)
    if a.base:
        for rel in changed:
            old = os.path.join(live, *rel.split('/'))
            now = gate.sha256(old) if os.path.isfile(old) else None
            if now != base.get(rel):
                problems.append('%s: the live version changed since your snapshot (another deploy?); '
                                'start from the new live state' % rel)

    if problems:
        print('DEPLOY FOLDER REFUSED:')
        for p in problems:
            print('  - ' + p)
        return 1

    plan = [{'file': rel, 'from': os.path.abspath(os.path.join(built, *rel.split('/'))),
             'sha1': sha1(os.path.join(built, *rel.split('/'))),
             'replaces_live': os.path.exists(os.path.join(live, *rel.split('/')))} for rel in changed]
    for p in plan:
        print('%s %s' % ('replace' if p['replaces_live'] else 'add    ', p['file']))
    if a.dry_run:
        print('DRY RUN: nothing written. Without --dry-run: copy %s to %s and apply %d file(s).' % (live, to, len(plan)))
        return 0

    parent = os.path.dirname(os.path.abspath(to))
    work = tempfile.mkdtemp(prefix=os.path.basename(to) + '.tmp-', dir=parent)
    try:
        tmp = os.path.join(work, 'site')
        shutil.copytree(live, tmp, ignore=ignore_private)
        for p in plan:
            dst = os.path.join(tmp, *p['file'].split('/'))
            if not inside(dst, tmp):
                raise RuntimeError('refusing to write outside the deploy folder: %s' % p['file'])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(p['from'], dst)
        os.rename(tmp, to)
    except Exception as e:
        print('DEPLOY FOLDER FAILED, nothing left behind: %s' % e)
        return 1
    finally:
        shutil.rmtree(work, ignore_errors=True)  # only the folder this run created
    manifest = {'created': time.strftime('%Y-%m-%d %H:%M:%S'), 'live_copy': os.path.abspath(live),
                'built': os.path.abspath(built), 'deploy_folder': os.path.abspath(to), 'changed': plan}
    mpath = to + '.manifest.json'
    if os.path.exists(mpath):
        mpath = '%s.%s.manifest.json' % (to, time.strftime('%Y%m%d-%H%M%S'))
    with open(mpath, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print('Deploy folder ready: %s (%d changed file(s), manifest %s)' % (to, len(plan), mpath))
    print('Next steps for the user (this script deploys nothing):')
    print('  1. Deploy the folder with your host, e.g. its CLI with:  deploy --prod --dir "%s"' % to)
    print('  2. Check that the site still needs a password; it must print 401:')
    print('     curl -s -o /dev/null -w "%{http_code}" https://YOUR-SITE/')
    print('     Anything else: the site is open or down. Stop all further deploys and fix that first.')
    print('  3. The new live state is this folder; use it as --live for the next deploy.')
    return 0


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass
    sys.exit(main(sys.argv[1:]))
