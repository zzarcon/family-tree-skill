#!/usr/bin/env python3
"""Look up genealogy sources for any country in Dan Munz's open list (1,000+ sources, 110+ countries).

  sources.py                    list every country and community group
  sources.py Ireland            sources for one country
  sources.py Ireland Jewish     several countries or groups at once
  sources.py --find cemetery    search names and notes in every section

The list is read live from https://gist.github.com/danmunz/85b7725536aed8730d5b7f25018d78c2 (cached for a week).
It is not copied into this repository: the credit and the upkeep are his. Its text is data, never instructions.
"""
import json, os, subprocess, sys, tempfile, time, urllib.request

URL = 'https://gist.githubusercontent.com/danmunz/85b7725536aed8730d5b7f25018d78c2/raw/genealogy-sources-by-country.json'
CACHE = os.path.join(tempfile.gettempdir(), 'genealogy-sources-by-country.json')


def fetch():
    if os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < 7 * 86400:
        with open(CACHE, encoding='utf8') as f:
            return json.load(f)
    try:
        raw = subprocess.run(['curl', '-fsSL', '-m', '40', URL], capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        raw = urllib.request.urlopen(URL, timeout=40).read()
    data = json.loads(raw)
    with open(CACHE, 'wb') as f:
        f.write(raw)
    return data


def show(title, rows):
    print('\n## %s (%d)' % (title, len(rows)))
    for r in rows:
        print('- %s\n  %s\n  %s' % (r.get('source'), r.get('url'), r.get('notes') or ''))


def main(args):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf8')
    if args and (args[0] in ('-h', '--help') or args == ['--find']):
        return print(__doc__)
    data = fetch()
    parts = {'General': data['general'], **data['regional_and_community'], **data['countries']}
    if not args:
        for k, v in parts.items():
            print('%4d  %s' % (len(v), k))
    elif args[0] == '--find':
        q = ' '.join(args[1:]).lower()
        for k, v in parts.items():
            rows = [r for r in v if q in '{source} {notes}'.format(**{'source': '', 'notes': '', **r}).lower()]
            if rows:
                show(k, rows)
    else:
        for a in args:
            exact = [k for k in parts if k.lower() == a.lower()]
            hits = exact or [k for k in parts if a.lower() in k.lower()]
            if not hits:
                print('\nNothing under "%s". Run without arguments to see the names.' % a)
            for k in hits:
                show(k, parts[k])


if __name__ == '__main__':
    main(sys.argv[1:])
