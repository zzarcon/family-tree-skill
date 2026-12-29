#!/usr/bin/env python3
"""Archdiocese of València (Spain) parish index: one query at a time, with a cache.

  valencia_parish_index.py CACHE_DIR JOBS.json

JOBS.json is a list: [{"k": "label", "q": {"a1": "Blasco", "llocevento": "Val"}, "max": 5}]
  k    your own label; a finished label is never asked again
  q    nom a1 a2 (person), nompa a2p (father), nomma a2m (mother), nomcon cognomcj (spouse),
       llocevento (place), principio_evento final_evento (years)
  max  pages to read; each page is one record
Text matches from the start: "Mart" finds Martí, Martin and Martínez. Search spelling families that way.
Output: CACHE_DIR/results.jsonl, one line per job, and CACHE_DIR/<id>.html, one card per record.
Baptisms are published after 110 years and other records after 100, so every January opens a new year.
`kind` is the site's own code for the record type; LB, LM and LD in `book` are baptisms, marriages and deaths,
QL a book that mixes them. It is an index, not an image of the book. Never run two copies at once: the site chokes.
"""
import html, json, os, re, subprocess, sys, time, urllib.parse

URL = 'https://www.arxparrvalencia.org/listados_genealogia_nou1.php'
KIN = {'Interesado/a': 'person', 'Cónyuge': 'spouse', 'Padre': 'father', 'Madre': 'mother',
       'Abuelo Paterno': 'father_of_father', 'Abuela Paterna': 'mother_of_father',
       'Abuelo Materno': 'father_of_mother', 'Abuela Materna': 'mother_of_mother'}


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def text(body):
    return clean(re.sub(r'(?s)<(script|style).*?</\1>', '', body))


def between(t, a, b):
    m = re.search(re.escape(a) + r'\s*(.*?)\s*' + re.escape(b), t)
    return m[1] if m else ''


def relatives(body):
    out = {}
    for es, en in KIN.items():
        m = re.search(r'<td[^>]*>\s*' + re.escape(es) + r'\s*</td>(.*?)</tr>', body, re.S)
        if m:
            out[en] = [clean(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', m[1], re.S)]
    return out


def get(q):
    url = URL + '?' + urllib.parse.urlencode(q)
    for attempt in range(2):
        body = subprocess.run(['curl', '-sL', '-m', '120', url], capture_output=True).stdout.decode('utf8', 'replace')
        if 'No hemos encontrado' in body or re.search(r'página \d+ de', text(body)):
            return url, body
        time.sleep(4 * (attempt + 1))
    return url, None


def record(url, t, body):
    return {'id': between(t, 'IDENTIFICADOR', 'LIBRO'), 'url': url, 'kind': between(t, 'SACRAMENTO', 'IDENTIFICADOR'),
            'book': between(t, 'LIBRO', 'FOLIO'), 'folio': between(t, 'FOLIO', 'APUNTE'), 'entry': between(t, 'APUNTE', 'SEXO'),
            'born': between(t, 'Fecha Nacimiento:', 'Fecha Sacramento:'), 'date': between(t, 'Fecha Sacramento:', 'Lugar Sacramento:'),
            'place': between(t, 'Lugar Sacramento:', 'Inscrito'), 'notes': between(t, 'Notas:', 'Detalles'),
            'job': between(t, 'Profesión:', 'Profesión del Padre:'), 'cause_of_death': between(t, 'Causa muerte:', 'Domicilio:'),
            'relatives': relatives(body)}


def main(folder, jobs):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, 'results.jsonl')
    done = set()
    if os.path.exists(path):
        with open(path, encoding='utf8') as f:
            # A job cut half way is asked again
            done = {r['k'] for r in map(json.loads, f) if not r['error']}
    with open(path, 'a', encoding='utf8') as out:
        for job in jobs:
            if job['k'] in done:
                continue
            records, page, pages, error = [], 1, 1, ''
            while page <= min(pages, job.get('max', 40)):
                url, body = get({'filtre': 'P', **job['q'], 'pagina': page})
                if body is None:
                    error = 'no answer on page %d: blocked, not empty' % page
                    break
                t = text(body)
                m = re.search(r'página \d+ de (\d+)', t)
                if not m:
                    pages = 0
                    break
                pages = int(m[1])
                r = record(url, t, body)
                if re.fullmatch(r'\d+', r['id']):
                    with open(os.path.join(folder, r['id'] + '.html'), 'w', encoding='utf8') as f:
                        f.write(body)
                records.append(r)
                page += 1
                time.sleep(.5)
            out.write(json.dumps({'k': job['k'], 'q': job['q'], 'total': pages, 'error': error, 'records': records}, ensure_ascii=False) + '\n')
            out.flush()
            print(job['k'], '|', error or '%d records, %d read' % (pages, len(records)))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[2], encoding='utf8') as f:
        main(sys.argv[1], json.load(f))
