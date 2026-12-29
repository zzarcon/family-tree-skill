#!/usr/bin/env python3
"""Family tree toolbox. Python 3.8+, standard library only.

  tree.py init DIR --name "Full Name" [--lang en]   create a private family folder
  tree.py status DIR                                what is known, missing and next (read at every session start)
  tree.py add DIR FILE.json                         merge people, leads, searches... then check and build ("-" reads stdin)
  tree.py check DIR                                 broken links, impossible dates, weak links, dropped names
  tree.py build DIR                                 write tree.html (private, everything)
  tree.py build DIR --share                         write tree-share.html (living people hidden, working notes left out)

tree.json is the only source of truth. The format is in references/data-format.md.
"""
import argparse, collections, datetime, json, os, re, sys, tempfile, unicodedata

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTS = ('people', 'leads', 'places', 'tree_authors', 'questions', 'searches', 'next')
STATUS = ('proven', 'family', 'maybe', 'implied')
RESULTS = ('found', 'empty', 'blocked', 'partial')
THIS_YEAR = datetime.date.today().year


def plain(s):
    s = unicodedata.normalize('NFD', str(s).lower())
    return ''.join(c for c in s if not unicodedata.combining(c))


def slug(s):
    return re.sub(r'[\W_]+', '-', plain(s)).strip('-') or 'x'


def year(event):
    """First year written in a date. Ranges like 1884..1886 give the first one."""
    text = event.get('date', '') if isinstance(event, dict) else event or ''
    m = re.search(r'(?<!\d)(1\d{3}|20\d\d)(?!\d)', str(text))
    return int(m[1]) if m else None


def load(folder):
    if not os.path.exists(os.path.join(folder, 'tree.json')):
        sys.exit('No tree.json in %s. Check the folder, or create one with "init".' % os.path.abspath(folder))
    with open(os.path.join(folder, 'tree.json'), encoding='utf8') as f:
        tree = json.load(f)
    for k in LISTS:
        tree.setdefault(k, [])
    return tree


def write(path, text):
    """Write to a temporary file first, so an interruption never leaves half a tree."""
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)), suffix='.tmp')
    with os.fdopen(fd, 'w', encoding='utf8') as f:
        f.write(text)
    os.replace(tmp, path)


def save(folder, tree):
    tree['meta']['updated'] = datetime.date.today().isoformat()
    write(os.path.join(folder, 'tree.json'), json.dumps(tree, ensure_ascii=False, indent=1) + '\n')


def generations(tree):
    """Direct ancestors of the root person: {id: generation}, root = 0."""
    by, out = {p['id']: p for p in tree['people']}, {}
    todo = [(tree['meta']['root'], 0)]
    while todo:
        i, g = todo.pop(0)
        if i in by and i not in out:
            out[i] = g
            todo += [(by[i].get(k), g + 1) for k in ('father', 'mother')]
    return out


def children(tree):
    kids = collections.defaultdict(list)
    for p in tree['people']:
        for k in ('father', 'mother'):
            if p.get(k):
                kids[p[k]].append(p)
    return kids


def estimates(tree):
    """Rough birth years where none is known. Always shown as calculated, never stored as a fact."""
    by, kids = {p['id']: p for p in tree['people']}, children(tree)
    est = {p['id']: year(p.get('born')) for p in tree['people']}
    known = {i for i, y in est.items() if y}
    for _ in range(40):
        changed = False
        for i, p in by.items():
            if est[i]:
                continue
            from_kids = [est[c['id']] for c in kids[i] if est[c['id']]]
            from_parents = [est[p[k]] for k in ('father', 'mother') if est.get(p.get(k))]
            peers = [est[x] for x in p.get('partners', []) + [p.get('sibling_of')] if est.get(x)]
            y = min(from_kids) - 28 if from_kids else max(from_parents) + 30 if from_parents else peers[0] if peers else None
            if y:
                est[i], changed = y, True
        if not changed:
            break
    return {i: y for i, y in est.items() if y and i not in known}


def is_living(p, gens, est):
    """When in doubt, a person counts as living."""
    if 'living' in p:
        return bool(p['living'])
    if p.get('died'):
        return False
    y = year(p.get('born')) or est.get(p['id'])
    return y > THIS_YEAR - 110 if y else gens.get(p['id'], 0) <= 4


# ---------------------------------------------------------------- init

FOLDER_GUIDE = """# Family tree of {name}

This folder is a family history project worked on with the `family-tree` skill.

- At the start of every session, load the `family-tree` skill (or read `{skill}/SKILL.md`), then run
  `python3 "{skill}/scripts/tree.py" status .`
- `tree.json` is the source of truth. `tree.html` is generated from it: never edit it by hand.
- `documents/` holds scans and photos, `reports/` one note per research run, `letters/` drafts of requests.
- Speak to the user in: {lang}
- **This folder is private.** It names living people. Never push it to a public repository or publish it.
"""


def init(folder, name, lang):
    if os.path.exists(os.path.join(folder, 'tree.json')):
        sys.exit('There is already a tree in ' + folder + '. Nothing was changed.')
    for d in ('documents', 'reports', 'letters'):
        os.makedirs(os.path.join(folder, d), exist_ok=True)
    tree = {'meta': {'title': 'Family of ' + name, 'root': 'me', 'language': lang},
            'people': [{'id': 'me', 'name': name, 'living': True, 'status': 'family'}]}
    tree.update({k: [] for k in LISTS[1:]})
    save(folder, tree)
    guide = os.path.join(folder, 'CLAUDE.md')
    if not os.path.exists(guide):
        write(guide, FOLDER_GUIDE.format(name=name, lang=lang, skill=HERE))
    ignore = os.path.join(folder, '.gitignore')
    if not os.path.exists(ignore):
        write(ignore, '# Letters carry ID numbers and addresses\nletters/\n.DS_Store\n')
    build(folder)


# ---------------------------------------------------------------- add

def label(kind, x):
    if kind == 'searches':
        return '-'.join(str(x.get(k, '')) for k in ('date', 'where', 'query'))
    return x.get('name') or x.get('title') or x.get('text') or ''


def merge(old, new):
    """New values win. Lists grow without repeating. null removes a field."""
    for k, v in new.items():
        if v is None:
            old.pop(k, None)
        elif isinstance(v, list) and isinstance(old.get(k), list):
            old[k] += [x for x in v if x not in old[k]]
        elif isinstance(v, dict) and isinstance(old.get(k), dict):
            merge(old[k], v)
        else:
            old[k] = v


def add(folder, source):
    if source == '-':
        new = json.load(sys.stdin)
    else:
        with open(source, encoding='utf8') as f:
            new = json.load(f)
    unknown = set(new) - set(LISTS) - {'meta'}
    if unknown:
        sys.exit('Unknown sections: ' + ', '.join(sorted(unknown)) + '. Use: ' + ', '.join(LISTS))
    for kind in LISTS:
        if not isinstance(new.get(kind, []), list) or not all(isinstance(x, dict) for x in new.get(kind, [])):
            sys.exit('NOT SAVED. %s must be a list of objects' % kind)
    tree = load(folder)
    merge(tree['meta'], new.get('meta', {}))
    for kind in LISTS:
        have, made, changed = {x['id']: x for x in tree[kind]}, 0, 0
        for x in new.get(kind, []):
            if x.get('id') in have:
                merge(have[x['id']], x)
                changed += 1
                continue
            if not x.get('id'):
                base = i = slug(label(kind, x))[:60].strip('-')
                n = 2
                while i in have:       # same name is not same person: never merge by name
                    i, n = '%s-%d' % (base, n), n + 1
                x = {'id': i, **x}
            tree[kind].append(x)
            have[x['id']] = x
            made += 1
        if made or changed:
            print('%s: %d new, %d updated' % (kind, made, changed))
    errors = problems(tree)[0]
    if errors:
        print('NOT SAVED. Fix these first:')
        sys.exit('\n'.join('  ' + e for e in errors))
    save(folder, tree)
    check(folder)
    build(folder)


# ---------------------------------------------------------------- check

def misshapen(tree):
    """Wrong types, told apart before anything else reads them."""
    out = []
    for kind in LISTS:
        if not isinstance(tree[kind], list) or not all(isinstance(x, dict) for x in tree[kind]):
            out.append('%s must be a list of objects' % kind)
    if out:
        return out
    texts = lambda v: isinstance(v, list) and all(isinstance(x, str) for x in v)
    for p in tree['people']:
        who = p.get('name') or p.get('id')
        for k in ('born', 'died'):
            if k in p and not (isinstance(p[k], dict) and all(isinstance(v, str) for v in p[k].values())):
                out.append('%s: %s must look like {"date": "1935", "place": "..."}' % (who, k))
        for k in ('partners', 'for', 'against'):
            if k in p and not texts(p[k]):
                out.append('%s: %s must be a list of texts' % (who, k))
        for k in ('evidence', 'decisions'):
            if k in p and not (isinstance(p[k], list) and all(isinstance(x, dict) for x in p[k])):
                out.append('%s: %s must be a list of objects' % (who, k))
        for k in ('id', 'name', 'father', 'mother', 'sibling_of'):
            if k in p and not isinstance(p[k], str):
                out.append('%s: %s must be text' % (who, k))
        if 'living' in p and not isinstance(p['living'], bool):
            out.append('%s: living must be true or false' % who)
        if 'probability' in p and not (isinstance(p['probability'], (int, float)) and 0 <= p['probability'] <= 100):
            out.append('%s: probability must be a number from 0 to 100' % who)
    return out


def problems(tree):
    errors, warnings = misshapen(tree), []
    if errors:
        return errors, warnings
    ids = collections.Counter(p.get('id') for p in tree['people'])
    by, kids = {p['id']: p for p in tree['people']}, children(tree)
    errors += ['repeated id: %s' % i for i, n in ids.items() if n > 1]
    if tree['meta'].get('root') not in by:
        errors.append('meta.root is not a person')
    for p in tree['people']:
        who = p.get('name') or p['id']
        if not p.get('name'):
            errors.append('%s has no name (write "?" if unknown)' % p['id'])
        if p.get('status') not in STATUS:
            errors.append('%s: status must be one of %s' % (who, ', '.join(STATUS)))
        for i in [p.get('father'), p.get('mother'), p.get('sibling_of')] + p.get('partners', []):
            if i and i not in by:
                errors.append('%s points to a person who is not in the tree: %s' % (who, i))
        if p.get('status') == 'proven' and not any(e.get('source') for e in p.get('evidence', [])):
            errors.append('%s is "proven" with no evidence naming its source' % who)
        if p.get('status') == 'maybe' and not (p.get('for') and p.get('against') and p.get('settle')):
            warnings.append('%s is a maybe: write for, against and settle (what would prove it)' % who)
        seen, up = set(), [p.get('father'), p.get('mother')]
        while up:
            i = up.pop()
            if i == p['id']:
                errors.append('%s is their own ancestor' % who)
                break
            if i in by and i not in seen:
                seen.add(i)
                up += [by[i].get('father'), by[i].get('mother')]
        b, d = year(p.get('born')), year(p.get('died'))
        if b and d and not 0 <= d - b <= 105:
            warnings.append('DATES %s: %d years of life' % (who, d - b))
        for k, top in (('father', 75), ('mother', 50)):
            q = by.get(p.get(k))
            if not q:
                continue
            qb, qd = year(q.get('born')), year(q.get('died'))
            if b and qb and not 14 <= b - qb <= top:
                warnings.append('DATES %s was %d when %s was born' % (q['name'], b - qb, who))
            if b and qd and b > qd + (k == 'father'):
                warnings.append('DATES %s was born after %s died' % (who, q['name']))
    for x in tree['leads']:
        if not x.get('source'):
            warnings.append('lead with no source: %s' % x.get('name'))
        if x.get('near') and x['near'] not in by:
            errors.append('lead %s hangs from a person who is not in the tree: %s' % (x.get('name'), x['near']))
        if x.get('state') == 'closed' and not x.get('reason'):
            warnings.append('lead closed with no reason: %s' % x.get('name'))
    for s in tree['searches']:
        if s.get('result') not in RESULTS:
            errors.append('search "%s": result must be one of %s' % (s.get('query'), ', '.join(RESULTS)))
        elif s['result'] == 'empty' and not s.get('control'):
            warnings.append('empty search with no control: %s, "%s". It proves nothing yet' % (s.get('where'), s.get('query')))
    return errors, warnings


def weak_links(tree):
    """Parent-child links where no shared document backs the pair, nearest the root first."""
    by, gens, out = {p['id']: p for p in tree['people']}, generations(tree), []

    def docs(p):
        return {e['source'] for e in p.get('evidence', []) if e.get('source') and not e.get('told_by')}

    def behind(i, seen):
        if i in by and i not in seen:
            seen.add(i)
            behind(by[i].get('father'), seen)
            behind(by[i].get('mother'), seen)
        return len(seen)
    for i, g in sorted(gens.items(), key=lambda x: x[1]):
        for k in ('father', 'mother'):
            q = by.get(by[i].get(k))
            if q and q.get('status') != 'implied' and not docs(by[i]) & docs(q):
                out.append((g, by[i]['name'], q['name'], behind(q['id'], set())))
    return out


def dropped_names(folder, tree):
    """Names in reports/*.md with a family surname that appear nowhere in tree.json."""
    surnames = {w for p in tree['people'] for w in re.findall(r"[^\W\d_]{3,}", p['name'])[1:] if w[0].isupper()}
    if not surnames:
        return {}
    page = plain(json.dumps({k: tree[k] for k in LISTS if k != 'searches'}, ensure_ascii=False))
    skip_file = os.path.join(folder, 'reports', 'not-leads.txt')
    skip = set()
    if os.path.exists(skip_file):
        with open(skip_file, encoding='utf8') as f:
            skip = {plain(l.strip()) for l in f if l.strip()}
    word = r"[^\W\d_a-z][\w'’-]+"
    rx, out = re.compile(r'\b%s(?: (?:(?:de|del|la|van|von|di|da|bin|al) )*%s){1,4}' % (word, word)), {}
    reports = os.path.join(folder, 'reports')
    for f in sorted(os.listdir(reports)) if os.path.isdir(reports) else []:
        if f.endswith('.md'):
            with open(os.path.join(reports, f), encoding='utf8') as h:
                for name in rx.findall(h.read()):
                    words = name.split()
                    # A sentence may start right before the name: "Also Rosa Example"
                    known = [plain(name)] + ([plain(' '.join(words[1:]))] if len(words) > 2 else [])
                    if set(words[1:]) & surnames and not any(k in page or k in skip for k in known):
                        out.setdefault(name, f)
    return out


def check(folder):
    tree = load(folder)
    errors, warnings = problems(tree)
    weak, lost = ([], {}) if errors else (weak_links(tree), dropped_names(folder, tree))
    print('%d errors, %d warnings' % (len(errors), len(warnings)))
    for x in errors:
        print('  ERROR', x)
    for x in warnings:
        print('  ', x)
    if weak:
        print('%d parent links with no shared document, nearest first:' % len(weak))
        for g, child, parent, n in weak[:15]:
            print('   generation %d: %s <- %s (rests on it: %d)' % (g + 1, child, parent, n))
    if lost:
        print('%d names in reports/ that may be dropped leads (add the real ones; list the rest in reports/not-leads.txt):' % len(lost))
        for n, f in list(lost.items())[:40]:
            print('  ', n, '|', f)
    return not errors


# ---------------------------------------------------------------- status

def status(folder):
    tree = load(folder)
    gens, est = generations(tree), estimates(tree)
    by = {p['id']: p for p in tree['people']}
    print('%s. %d people, %d generations of direct ancestors. Updated %s.' % (
        tree['meta'].get('title'), len(by), max(gens.values(), default=0), tree['meta'].get('updated')))
    print('\nDirect line, oldest first, with what is missing:')
    for i, g in sorted(gens.items(), key=lambda x: -x[1]):
        p = by[i]
        living = is_living(p, gens, est)
        gaps = [k for k in ('father', 'mother') if not p.get(k)]
        gaps += [k for k in ('born', 'died') if not p.get(k) and not (living and k == 'died')]
        gaps += [k + ' place' for k in ('born', 'died') if p.get(k) and not p[k].get('place')]
        about = ' about %d (calculated)' % est[i] if i in est else ''
        print('  gen %d  %s (id %s) [%s%s]%s  missing: %s' % (g, p['name'], i, p['status'], ', living' if living else '', about, ', '.join(gaps) or 'nothing'))
    todo = sorted((x for x in tree['next'] if x.get('state', 'open') != 'done'), key=lambda x: x.get('priority', 9))
    print('\nNext steps, by priority (%d open):' % len(todo))
    for x in todo[:12]:
        print('  P%s [%s, %s] %s (id %s)' % (x.get('priority', '?'), x.get('who', 'claude'), x.get('state', 'open'), x['title'], x['id']))
    asks = [q for q in tree['questions'] if not q.get('answer')]
    print('\nQuestions still open for the family (%d):' % len(asks))
    for q in asks[:12]:
        print('  %s: %s (id %s)' % (q.get('for', 'anyone'), q['text'], q['id']))
    print('\n%d leads open, %d places, %d searches logged.' % (
        sum(x.get('state') != 'closed' for x in tree['leads']), len(tree['places']), len(tree['searches'])))
    retry = [s for s in tree['searches'] if s.get('result') in ('blocked', 'partial')]
    for s in retry[-8:]:
        print('  %s on %s: %s, "%s"' % (s['result'], s.get('date'), s.get('where'), s.get('query')))


# ---------------------------------------------------------------- build

def shareable(tree, gens, est):
    """A copy with the living hidden and the working notes left out."""
    living = {p['id'] for p in tree['people'] if is_living(p, gens, est)}
    people = []
    for p in tree['people']:
        if p['id'] in living:
            keep = {k: p[k] for k in ('id', 'sex', 'father', 'mother', 'partners', 'sibling_of') if p.get(k)}
            people.append({**keep, 'name': 'Living person', 'status': 'family', 'living': True})
        else:
            q = {k: v for k, v in p.items() if k != 'decisions'}
            if q.get('evidence'):   # who told it is usually somebody alive
                q['evidence'] = [{**e, 'told_by': 'the family'} if e.get('told_by') else e for e in q['evidence']]
            people.append(q)
    out = {'meta': {**tree['meta'], 'title': tree['meta'].get('share_title', 'Our family tree')}, 'people': people}
    out.update({k: [] for k in LISTS[1:]})
    # Free text is where the living slip through: look for their names, and for their first names, in it
    skip = ('id', 'name', 'father', 'mother', 'partners', 'sibling_of')
    text = plain(json.dumps([out['meta'].get('title')] + [{k: v for k, v in p.items() if k not in skip} for p in people if p['id'] not in living], ensure_ascii=False))
    names = {n for p in tree['people'] if p['id'] in living for n in (p['name'], p['name'].split()[0])}
    # Whoever told us something is usually alive, and may not be in the tree
    names |= {e['told_by'] for p in tree['people'] for e in p.get('evidence', []) if e.get('told_by')}
    names |= {q['for'] for q in tree['questions'] if q.get('for')}
    leaks = {n for n in names if len(n) > 2 and re.search(r'\b%s\b' % re.escape(plain(n)), text)}
    return out, sorted(leaks)


def build(folder, share=False):
    tree = load(folder)
    gens, est = generations(tree), estimates(tree)
    for p in tree['people']:    # the page must agree with "when in doubt, living"
        if is_living(p, gens, est):
            p['living'] = True
    leaks = []
    if share:
        tree, leaks = shareable(tree, gens, est)
        est = {i: y for i, y in est.items() if not next(p for p in tree['people'] if p['id'] == i).get('living')}
    tree['estimates'] = est
    with open(os.path.join(HERE, 'assets', 'tree-template.html'), encoding='utf8') as f:
        page = f.read()
    data = json.dumps(tree, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
    path = os.path.join(folder, 'tree-share.html' if share else 'tree.html')
    write(path, page.replace('/*TREE_DATA*/null', data))
    print('Page written:', os.path.abspath(path))
    if share:
        print('Read it before sending: free text and linked documents can still name living people, also some this check does not know.')
        for n in leaks:
            print('  A living person\'s name appears in a text (or somebody dead shares it):', n)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest='cmd', required=True)
    for c in ('init', 'status', 'add', 'check', 'build'):
        p = s.add_parser(c)
        p.add_argument('folder')
        if c == 'init':
            p.add_argument('--name', required=True)
            p.add_argument('--lang', default='en')
        if c == 'add':
            p.add_argument('file')
        if c == 'build':
            p.add_argument('--share', action='store_true')
    o = a.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf8')
    if o.cmd == 'init':
        init(o.folder, o.name, o.lang)
    elif o.cmd == 'add':
        add(o.folder, o.file)
    elif o.cmd == 'check':
        sys.exit(0 if check(o.folder) else 1)
    elif o.cmd == 'build':
        build(o.folder, o.share)
    else:
        status(o.folder)


if __name__ == '__main__':
    main()
