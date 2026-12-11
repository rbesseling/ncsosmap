"""Ask the Internet Archive (web.archive.org) to save the articles the photos come from.

    python3 -I tools/archive_pages.py "<folder for the log>"

Writes snapshots.csv in that folder: one row per article with the address of
its archived copy. Run it again at any time: articles that already have a
snapshot in the log are skipped. It is slow on purpose (the Archive limits how
often an anonymous visitor may ask for a save).
"""
import csv, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = 'map-research-script/1.0'
COLS = ['page', 'snapshot', 'requested_on', 'status']


def pages():
    out = []
    for v in json.load(open(os.path.join(HERE, 'media.json'), encoding='utf-8')).values():
        if v[3]: out.append(v[3])
    for x in json.load(open(os.path.join(HERE, 'site_extra.json'), encoding='utf-8')).values():
        out += [p['page_url'] for p in x.get('photos', [])] + [r['url'] for r in x.get('reports', [])]
    return list(dict.fromkeys(u for u in out if u.startswith('http')))


def fetch(u, timeout):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=timeout)


def latest(page):
    """Newest existing snapshot of a page, or ''."""
    try:
        with fetch('https://archive.org/wayback/available?url=' + urllib.parse.quote(page, safe=''), 40) as r:
            c = json.load(r).get('archived_snapshots', {}).get('closest') or {}
        return c.get('url', '').replace('http://', 'https://', 1) if c.get('available') else ''
    except Exception:
        return ''


def save(page):
    for attempt in range(3):
        try:
            with fetch('https://web.archive.org/save/' + page, 180) as r:
                if re.search(r'/web/\d{14}', r.geturl()): return r.geturl(), 'saved now'
                loc = r.headers.get('Content-Location', '')
                if loc: return 'https://web.archive.org' + loc, 'saved now'
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(70); continue
            err = 'HTTP %d' % e.code
        except Exception as e:
            err = str(e)[:80]
        else:
            err = 'no snapshot address returned'
        time.sleep(20)
    old = latest(page)
    return (old, 'save failed (%s); older snapshot exists' % err) if old else ('', 'FAILED: %s' % err)


def main(dest):
    os.makedirs(dest, exist_ok=True); log = os.path.join(dest, 'snapshots.csv'); done = {}
    if os.path.exists(log):
        with open(log, encoding='utf-8-sig', newline='') as f:
            done = {r['page']: r for r in csv.DictReader(f)}
    todo = pages(); today = datetime.date.today().isoformat()
    for n, page in enumerate(todo, 1):
        if done.get(page, {}).get('status') == 'saved now': continue
        snap, status = save(page)
        done[page] = {'page': page, 'snapshot': snap, 'requested_on': today, 'status': status}
        print('%d/%d %s | %s' % (n, len(todo), status, page[-70:]), flush=True)
        with open(log, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(done[p] for p in todo if p in done)
        time.sleep(15)
    ok = sum(1 for p in todo if done[p]['status'] == 'saved now')
    print('articles %d | saved now %d | other %d' % (len(todo), ok, len(todo) - ok))


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
