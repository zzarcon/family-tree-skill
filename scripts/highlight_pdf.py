#!/usr/bin/env python3
"""Turn a PDF page into an image with the family name highlighted, so a gazette page can be shown as proof.

  highlight_pdf.py FILE.pdf OUT.png "Name To Find" ["Another Name" ...] [--page N] [--crop]

Needs poppler (pdftotext, pdftoppm) and Pillow (pip install pillow), and a PDF with a text layer.
Names are matched without accents, spaces or punctuation, because scanned text often splits a surname in two.
"""
import argparse, html, os, re, subprocess, sys, tempfile, unicodedata

DPI = 170


def plain(s):
    s = ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
    return re.sub(r'[\W_]', '', s)


def pages(pdf):
    xml = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, check=True).stdout.decode('utf8', 'replace')
    for m in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', xml, re.S):
        words = re.findall(r'<word xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*?)</word>', m[3], re.S)
        yield float(m[1]), float(m[2]), [(*map(float, w[:4]), plain(html.unescape(w[4]))) for w in words if plain(html.unescape(w[4]))]


def rows(words):
    """Tables: the text layer may run by columns, so rebuild the lines by height."""
    out = []
    for w in sorted(words, key=lambda w: w[1] + w[3]):
        mid = (w[1] + w[3]) / 2
        if out and abs(out[-1][0] - mid) < 4:
            out[-1][1].append(w)
        else:
            out.append((mid, [w]))
    return [w for _, line in out for w in sorted(line)]


def find(words, phrase):
    joined, key = ''.join(w[4] for w in words), plain(phrase)
    boxes, start = [], joined.find(key)
    while key and start >= 0:
        pos, line = 0, None
        for w in words:
            if pos < start + len(key) and pos + len(w[4]) > start:
                if line and abs(line[1] - w[1]) < 4:
                    line[0], line[1], line[2], line[3] = min(line[0], w[0]), min(line[1], w[1]), max(line[2], w[2]), max(line[3], w[3])
                else:
                    line = list(w[:4])
                    boxes.append(line)
            pos += len(w[4])
        start = joined.find(key, start + len(key))
    return boxes


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('pdf'), a.add_argument('out'), a.add_argument('names', nargs='+')
    a.add_argument('--page', type=int), a.add_argument('--crop', action='store_true')
    o = a.parse_args()
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        sys.exit('Pillow is missing: python3 -m pip install pillow')
    best = None
    for n, (w, h, words) in enumerate(pages(o.pdf), 1):
        if o.page and o.page != n:
            continue
        hits = [find(words, x) or find(rows(words), x) for x in o.names]
        score = sum(bool(x) for x in hits)
        if score and (not best or score > best[0]):
            best = score, n, w, h, [b for x in hits for b in x]
    if not best:
        sys.exit('Not found in the text layer. That is not proof of absence: read the scan too.')
    _, n, w, h, boxes = best
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, 'page')
        subprocess.run(['pdftoppm', '-r', str(DPI), '-f', str(n), '-l', str(n), '-singlefile', '-png', o.pdf, base], check=True)
        im = Image.open(base + '.png').convert('RGB')
    s = im.width / w
    layer = Image.new('RGB', im.size, 'white')
    draw = ImageDraw.Draw(layer)
    for b in boxes:
        draw.rectangle([(b[0] - 2) * s, (b[1] - 1.5) * s, (b[2] + 2) * s, (b[3] + 1.5) * s], fill=(255, 226, 90))
    from PIL import ImageChops
    im = ImageChops.multiply(im, layer)
    if o.crop:
        im = im.crop((0, int(max(0, min(b[1] for b in boxes) - 45) * s), im.width, int(min(h, max(b[3] for b in boxes) + 45) * s)))
    im.save(o.out)
    print('%s: page %d, %d marks' % (o.out, n, len(boxes)))


if __name__ == '__main__':
    main()
