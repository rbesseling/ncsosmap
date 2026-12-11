"""Read the dataset in data/*.csv into the row lists the pages use.

Each table has a permanent `id` column. IDs are never reused or renumbered: a new row gets the next number,
a removed row leaves a gap. Files are UTF-8 with a byte-order mark so that Excel shows accents correctly.
"""
import csv, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
# table -> (file, id prefix, id digits, columns after id, with a type each)
#   s text ('' allowed) | f decimal number | i whole number | d ISO date or empty | l list joined by ' | '
T = {
 'S': ('buildings.csv', 'BLD', 4, [('name', 's'), ('place', 's'), ('lat', 'f'), ('lon', 'f'), ('status', 's'), ('exact', 'i'), ('note', 's'), ('source', 's'), ('type', 's'), ('date', 'd'), ('date_approx', 'i')]),
 'D': ('neighbourhood_counts.csv', 'NBH', 2, [('neighbourhood', 's'), ('commune', 's'), ('lat', 'f'), ('lon', 'f'), ('n_75_100', 'i'), ('n_50_75', 'i'), ('establishments', 'l'), ('n_sole_traders', 'i')]),
 'A': ('arrests.csv', 'ARR', 2, [('name', 's'), ('place', 's'), ('lat', 'f'), ('lon', 'f'), ('kind', 's'), ('count', 's'), ('note', 's'), ('source', 's'), ('date', 'd')]),
 'K': ('deaths.csv', 'DTH', 2, [('name', 's'), ('place', 's'), ('lat', 'f'), ('lon', 'f'), ('kind', 's'), ('exact', 'i'), ('note', 's'), ('source', 's'), ('date', 'd')]),
 'R': ('undamaged_sites.csv', 'UND', 2, [('name', 's'), ('place', 's'), ('lat', 'f'), ('lon', 'f'), ('exact', 'i'), ('note', 's'), ('source', 's')]),
 'B': ('barricades.csv', 'BAR', 3, [('name', 's'), ('place', 's'), ('lat', 'f'), ('lon', 'f'), ('holder', 's'), ('exact', 'i'), ('note', 's'), ('source', 's'), ('first_reported', 'd'), ('last_reported', 'd')]),
}
SEP = ' | '
def _out(v, t):
    if t == 'd': return v or ''
    if t == 'l': return SEP.join(v)
    if t == 'f': return json.dumps(v)
    return str(v)
def _in(v, t):
    if t == 'd': return v or None
    if t == 'l': return v.split(SEP) if v else []
    if t == 'f': return float(v)
    if t == 'i': return int(v)
    return v
def _open(name, mode): return open(os.path.join(DATA, name), mode, encoding='utf-8-sig', newline='')

def write_table(key, rows, ids=None):
    fn, pre, dig, cols = T[key]
    with _open(fn, 'w') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['id'] + [c for c, _ in cols])
        for n, r in enumerate(rows):
            w.writerow([ids[n] if ids else '%s-%0*d' % (pre, dig, n + 1)] + [_out(v, t) for v, (_, t) in zip(r, cols)])
def read_table(key, with_ids=False):
    fn, pre, dig, cols = T[key]
    with _open(fn, 'r') as f:
        rd = csv.reader(f); head = next(rd)
        assert head == ['id'] + [c for c, _ in cols], '%s: unexpected columns %s' % (fn, head)
        rows, ids = [], []
        for ln, r in enumerate(rd, 2):
            if not any(r): continue
            assert len(r) == len(head), '%s line %d: %d cells, expected %d' % (fn, ln, len(r), len(head))
            ids.append(r[0]); rows.append([_in(v, t) for v, (_, t) in zip(r[1:], cols)])
    assert len(set(ids)) == len(ids) and all(i.startswith(pre + '-') for i in ids), '%s: duplicate or malformed id' % fn
    return (rows, ids) if with_ids else rows

def write_sources(src):
    with _open('source_groups.csv', 'w') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['group', 'description'])
        for g, desc, links in src: w.writerow([g, desc])
    with _open('sources.csv', 'w') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['group', 'label', 'url'])
        for g, desc, links in src:
            for lab, url in links: w.writerow([g, lab, url])
def read_sources():
    with _open('source_groups.csv', 'r') as f:
        rd = csv.reader(f); next(rd); out = [[g, desc, []] for g, desc in rd]
    by = {g[0]: g[2] for g in out}
    with _open('sources.csv', 'r') as f:
        rd = csv.reader(f); next(rd)
        for g, lab, url in rd:
            assert g in by, 'sources.csv: group not in source_groups.csv: ' + g
            by[g].append([lab, url])
    return out
def _num(v): return float(v) if '.' in v else int(v)
def write_costs(c):
    with _open('costs.csv', 'w') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['label', 'billion_xpf', 'colour']); w.writerows(c)
def read_costs():
    with _open('costs.csv', 'r') as f:
        rd = csv.reader(f); next(rd); return [[a, _num(b), c] for a, b, c in rd]
def load():
    """Everything the pages need: the six tables, sources, costs, and the photo index (site only, not part of the dataset)."""
    d = {k: read_table(k) for k in T}
    d['SRC'] = read_sources(); d['COST'] = read_costs()
    d['MEDIA'] = json.load(open(os.path.join(ROOT, 'tools', 'media.json'), encoding='utf-8'))
    return d
