"""Save a private copy of every photo the site links to.

    python3 -I tools/backup_photos.py "<destination folder>"

The photos belong to their publishers, so the copies go to a folder outside
this repository and are never published. Run it again at any time: photos
already saved are kept and only new or missing ones are fetched. index.csv in
the destination records, for each photo, the record it illustrates, the page it
was published on, the credit, the date saved and a checksum.
"""
import csv, datetime, hashlib, json, os, plistlib, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import datastore

UA = 'map-research-script/1.0'
KINDS = {b'\xff\xd8\xff': 'jpg', b'\x89PNG': 'png', b'GIF8': 'gif', b'RIFF': 'webp'}
COLS = ['file', 'record_ids', 'names', 'credit', 'publisher', 'published_on', 'description', 'source_page', 'image_url', 'saved_on', 'bytes', 'sha256', 'status']


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:60]


def kind(b):
    for magic, ext in KINDS.items():
        if b.startswith(magic) and (ext != 'webp' or b[8:12] == b'WEBP'): return ext
    if b[4:12] in (b'ftypavif', b'ftypavis'): return 'avif'
    return None


def main(dest):
    os.makedirs(dest, exist_ok=True)
    media = json.load(open(os.path.join(HERE, 'media.json'), encoding='utf-8'))
    ids = {}
    for key in ('S', 'K', 'B', 'R', 'A', 'D'):  # buildings first: a shared name takes the building's ID
        rows, rid = datastore.read_table(key, with_ids=True)
        for r, i in zip(rows, rid): ids.setdefault(str(r[0]), i)
    photos = {}  # image URL -> entry; one file per distinct image
    for name, (img, _cap, credit, page, _k) in media.items():
        if not img: continue
        p = photos.setdefault(img, {'ids': [], 'names': [], 'credit': credit, 'page': page, 'publisher': urllib.parse.urlparse(page).netloc, 'published': '', 'desc': _cap})
        p['ids'].append(ids.get(name, '')); p['names'].append(name)
    names = {i: n for n, i in ids.items()}
    extra = json.load(open(os.path.join(HERE, 'site_extra.json'), encoding='utf-8'))
    for rid, x in extra.items():  # the further photos shown in the Photos page's detail view
        for q in x.get('photos', []):
            p = photos.setdefault(q['image_url'], {'ids': [], 'names': [], 'credit': q['credit'], 'page': q['page_url'], 'publisher': q.get('publisher', ''), 'published': q.get('published', ''), 'desc': q.get('shows_en', '')})
            if rid not in p['ids']: p['ids'].append(rid); p['names'].append(names.get(rid, rid))
    idx = os.path.join(dest, 'index.csv'); old = {}
    if os.path.exists(idx):
        with open(idx, encoding='utf-8-sig', newline='') as f:
            old = {r['image_url']: r for r in csv.DictReader(f)}
    today = datetime.date.today().isoformat(); out = []; got = kept = failed = 0
    for img, p in sorted(photos.items(), key=lambda kv: sorted(kv[1]['ids'])[0]):
        row = {'record_ids': ' '.join(p['ids']), 'names': ' | '.join(p['names']), 'credit': p['credit'], 'publisher': p['publisher'], 'published_on': p['published'], 'description': p['desc'], 'source_page': p['page'], 'image_url': img}
        o = old.get(img)
        if o and o.get('file') and os.path.exists(os.path.join(dest, o['file'])):
            row.update({k: o[k] for k in ('file', 'saved_on', 'bytes', 'sha256')}, status='saved'); kept += 1; out.append(row); continue
        try:
            with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(img, safe=":/?&=%()+,;@~!*'$#[]"), headers={'User-Agent': UA}), timeout=40) as r:
                b = r.read(40 * 1024 * 1024)
            ext = kind(b)
            if not ext: raise ValueError('not an image (%d bytes)' % len(b))
            h = hashlib.sha256(b).hexdigest()
            fn = '%s_%s_%s.%s' % (sorted(p['ids'])[0] or 'X', slug(p['names'][0]), h[:6], ext)
            with open(os.path.join(dest, fn), 'wb') as f: f.write(b)
            row.update(file=fn, saved_on=today, bytes=len(b), sha256=h, status='saved'); got += 1
        except Exception as e:
            row.update(file='', saved_on='', bytes='', sha256='', status='FAILED: %s' % str(e)[:120]); failed += 1
        out.append(row); time.sleep(0.4)
    for img, o in old.items():  # a photo the site no longer uses stays in the archive, and in the index
        if img not in photos and o.get('file') and os.path.exists(os.path.join(dest, o['file'])):
            out.append({**{c: o.get(c, '') for c in COLS}, 'status': 'saved; no longer shown on the site'})
    for r in out:  # the same details on the file itself: Finder's Get Info shows "Where from" and the comment
        if r['file'] and sys.platform == 'darwin':
            fp = os.path.join(dest, r['file'])
            note = '%s. %s Credit: %s. Published %s by %s. Record %s.' % (r['names'], r['description'], r['credit'], r['published_on'] or 'date not recorded', r['publisher'], r['record_ids'])
            for key, val in (('kMDItemWhereFroms', [r['image_url'], r['source_page']]), ('kMDItemComment', note), ('kMDItemCopyright', r['credit']), ('kMDItemDescription', r['description'])):
                subprocess.run(['xattr', '-wx', 'com.apple.metadata:' + key, plistlib.dumps(val, fmt=plistlib.FMT_BINARY).hex(), fp], check=False)
    with open(idx, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(out)
    with open(os.path.join(dest, 'README.txt'), 'w', encoding='utf-8') as f:
        f.write('Private backup of the press photos linked from "NC 2024 : la carte".\n\n'
                'These photos belong to their publishers and photographers (see the credit\n'
                'column of index.csv). They are kept here only so the record is not lost if\n'
                'the originals go offline. Do not republish them without permission.\n\n'
                'index.csv lists every photo: the record it illustrates, the credit, the\n'
                'publisher, the publication date where known, a description, the page it was\n'
                'published on, the date saved and a SHA-256 checksum. On a Mac the same\n'
                'details are also attached to each file (Finder > Get Info).\n'
                'Last run: %s.\n' % today)
    print('photos %d | new %d | already saved %d | failed %d' % (len(out), got, kept, failed))
    for r in out:
        if not r['status'].startswith('saved'): print(' ', r['status'], r['image_url'])


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
