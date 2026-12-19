"""Turn a GEDCOM export (MyHeritage, Ancestry, Gramps ...) into the "tree" block of site.json.

Usage:
    python -I web/builder/gedcom_tree.py FILE.ged ROOT_ID [--generations 4] [--out tree.json]

ROOT_ID is the GEDCOM id of the person the tree starts from (e.g. @I123@ or I123): usually
the owner of the tree or one of their parents. The script walks up through father and mother,
generation by generation, and writes one couple per pair of parents, father's side first.

Who is left out: anyone without a death or burial in the file who was born less than
110 years ago or has no usable birth year (a range counts by its latest year, "after 1910"
counts as unknown). A shared ancestor (cousins who married) appears once. The root's own
parents get side "family" and are drawn as the trunk under the two columns. The tree shows deceased ancestors only; the
builder skips living entries anyway, but this keeps their names out of your data folder.
Check the result by hand: a GEDCOM can miss a death that you know of (add "deceased": true).

The output is a starting point. Add badges, slugs of finished pages and side titles yourself.
Python 3 standard library only. The GEDCOM stays on your computer; never commit it.
"""
import argparse
import datetime
import json
import os
import re
import sys

YEAR = re.compile(r'(\d{4})')


def parse(path):
    people, fams, cur, sub = {}, {}, None, None
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        for line in f:
            m = re.match(r'\s*(\d+)\s+(@[^@]+@)?\s*(\w+)\s?(.*)$', line.rstrip('\r\n'))
            if not m:
                continue
            level, xref, tag, val = int(m.group(1)), m.group(2), m.group(3), m.group(4).strip()
            if level == 0:
                sub = None
                if tag == 'INDI':
                    cur = people.setdefault(xref, {'id': xref, 'name': '', 'sex': '', 'birt': '', 'deat': '', 'famc': []})
                elif tag == 'FAM':
                    cur = fams.setdefault(xref, {'husb': None, 'wife': None})
                else:
                    cur = None
                continue
            if cur is None:
                continue
            if level == 1:
                sub = tag
                if tag == 'NAME' and not cur.get('name'):
                    cur['name'] = re.sub(r'\s+', ' ', val.replace('/', ' ')).strip()
                elif tag == 'SEX':
                    cur['sex'] = val[:1].lower()
                elif tag == 'FAMC':
                    cur['famc'].append(val)
                elif tag in ('HUSB', 'WIFE'):
                    cur[tag.lower()] = val
                elif tag in ('DEAT', 'BURI') and 'deat' in cur and val.upper() != 'N':
                    cur['deat'] = cur['deat'] or 'Y'
            elif level == 2 and tag == 'DATE' and 'birt' in cur:
                if sub == 'BIRT':
                    cur['birt'] = val
                elif sub in ('DEAT', 'BURI'):
                    cur['deat'] = val if cur['deat'] in ('', 'Y') else cur['deat']
    return people, fams


def year(date, latest=False):
    """Year of a GEDCOM date. Exact or approximate (ABT, EST, CAL) gives the year; a range or an
    open date (BET, FROM, AFT, BEF, TO) gives the latest year in it when latest=True, else None."""
    d = (date or '').upper()
    years = [int(y) for y in YEAR.findall(d)]
    if not years:
        return None
    if re.search(r'\b(BET|FROM|TO|AFT|BEF)\b', d):
        if latest and not re.search(r'\bAFT\b', d):
            return max(years)
        return None
    return years[0]


def deceased(p, this_year):
    if p['deat']:
        return True
    b = year(p['birt'], latest=True)   # a range counts by its latest year; "after 1910" counts as unknown
    return b is not None and this_year - b >= 110


def years(p):
    b, d = year(p['birt']), year(p['deat'] if p['deat'] != 'Y' else '')
    if b and d:
        return '%d-%d' % (b, d)
    if d:
        return '?-%d' % d
    return '%d-?' % b if b else '?-?'


def entry(p, this_year):
    if not deceased(p, this_year):
        return None
    e = {'name': p['name'] or '?', 'years': years(p), 'sex': 'f' if p['sex'] == 'f' else 'm'}
    if not year(p['deat']):
        e['deceased'] = True
    return e


def parents(people, fams, pid):
    for fid in people.get(pid, {}).get('famc', []):
        f = fams.get(fid)
        if f:
            return f.get('husb'), f.get('wife')
    return None, None


def build_tree(people, fams, root, generations):
    this_year = datetime.date.today().year
    labels = ['Parents', 'Grandparents', 'Great-grandparents', 'Great-great-grandparents',
              '3x great-grandparents', '4x great-grandparents', '5x great-grandparents']
    level = [(root, None)]   # (person, side of the tree: father / mother; the root itself has none)
    out, seen = [], {root}
    for g in range(generations):
        couples, nxt = [], []
        for child, side in level:
            if child is None:
                continue
            fa, mo = parents(people, fams, child)
            fa, mo = [x if x not in seen else None for x in (fa, mo)]   # loops and shared ancestors: once only
            seen.update(x for x in (fa, mo) if x)
            ppl = [e for e in (entry(people[x], this_year) if x in people else None for x in (fa, mo)) if e]
            if ppl:
                first = people.get(child, {}).get('name', '').split(' ')[0]
                couples.append({'side': side or 'family', 'label': 'Parents of %s' % first if first else '', 'people': ppl})
            nxt += [(x, s) for x, s in ((fa, side or 'father'), (mo, side or 'mother')) if x]
        if couples:
            out.append({'label': labels[g] if g < len(labels) else '%d generations up' % (g + 1), 'couples': couples})
        level = nxt
    return {'label': 'Direct ancestors on both sides', 'title': 'Family tree',
            'sides': {'father': {'title': "Father's side", 'places': ''}, 'mother': {'title': "Mother's side", 'places': ''}},
            'generations': list(reversed(out))}


def main(argv):
    ap = argparse.ArgumentParser(description='GEDCOM to the "tree" block of site.json (deceased ancestors only).')
    ap.add_argument('gedcom')
    ap.add_argument('root', help='GEDCOM id of the start person, e.g. @I123@')
    ap.add_argument('--generations', type=int, default=4)
    ap.add_argument('--out')
    a = ap.parse_args(argv)
    root = a.root if a.root.startswith('@') else '@%s@' % a.root
    try:
        people, fams = parse(a.gedcom)
    except OSError as e:
        print('cannot read %s (%s)' % (a.gedcom, e.__class__.__name__))
        return 2
    if root not in people:
        print('no person %s in the file' % root)
        return 2
    tree = build_tree(people, fams, root, a.generations)
    text = json.dumps(tree, ensure_ascii=False, indent=1)
    if a.out:
        if os.path.dirname(a.out):
            os.makedirs(os.path.dirname(a.out), exist_ok=True)
        with open(a.out, 'w', encoding='utf-8') as f:
            f.write(text + '\n')
        print('wrote %s: %d generation(s)' % (a.out, len(tree['generations'])))
    else:
        print(text)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
