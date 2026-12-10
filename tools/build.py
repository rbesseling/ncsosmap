"""Rebuild the generated pages from the English map (the master file).

    python3 -I tools/build.py

Inputs
  nc-2024-damage-map.html          English map, edited by hand; holds all the data
  tools/map.shell.fr.html          French interface of the map, data replaced by /*@NAME@*/ placeholders
  tools/map.shell.en.html          English interface at the time the French one was made (drift check only)
  tools/timeline.template.html     English timeline template
  tools/timeline.template.fr.html  French timeline template
  tools/i18n/fr.json               English data string -> French

Outputs
  nc-2024-timeline.html, nc-2024-damage-map.fr.html, nc-2024-timeline.fr.html
"""
import re, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_strings import ROOT, COLS, arr, line, strings

def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, t): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(t)
BLOCKS = ['S', 'D', 'A', 'K', 'R', 'B']; LINES = ['MEDIA', 'SRC', 'COST']

def shell_of(s):
    for n in BLOCKS: s = re.sub(r'const %s = \[\n.*?\n\];' % n, lambda m: '/*@%s@*/' % n, s, count=1, flags=re.S)
    for n in LINES: s = re.sub(r'const %s = .*?;\n' % n, lambda m: '/*@%s@*/\n' % n, s, count=1)
    return s
def dump_block(n, rows): return 'const %s = [\n%s\n];' % (n, ',\n'.join(' ' + json.dumps(r, ensure_ascii=False) for r in rows))
def dump_line(n, v): return 'const %s = %s;' % (n, json.dumps(v, ensure_ascii=False))

# ---------- timeline data
Z = [('Ducos / Kaméré', -22.237, 166.440), ('Rivière-Salée / 6e km', -22.240, 166.466), ('Normandie / Tina', -22.228, 166.483), ('Montravel / Vallée-du-Tir', -22.256, 166.450), ('Magenta / Portes-de-Fer', -22.265, 166.466), ('Central & south Nouméa', -22.285, 166.447), ('Nouville', -22.264, 166.410), ('Koutio / Auteuil (Dumbéa)', -22.213, 166.471), ('Dumbéa-sur-Mer / north Dumbéa', -22.190, 166.445), ('Païta', -22.132, 166.365), ('Mont-Dore: Yahoué / Pont-des-Français', -22.215, 166.505), ('Mont-Dore: Boulari / Saint-Louis', -22.232, 166.535), ('Mont-Dore south (La Coulée, Plum)', -22.265, 166.60)]
ZT, ZR = 'Tontouta / La Tontouta', 'Rest of the territory (bush and islands)'
PH = [('13–14 May', '2024-05-13', '2024-05-14'), ('15 May', '2024-05-15', '2024-05-15'), ('16–17 May', '2024-05-16', '2024-05-17'), ('18–31 May', '2024-05-18', '2024-05-31'), ('June', '2024-06-01', '2024-06-30'), ('July', '2024-07-01', '2024-07-31'), ('Aug–Sep', '2024-08-01', '2024-12-31')]
TL_FR = {'Central & south Nouméa': 'Centre et sud de Nouméa', 'Dumbéa-sur-Mer / north Dumbéa': 'Dumbéa-sur-Mer / nord de Dumbéa', 'Mont-Dore: Yahoué / Pont-des-Français': 'Mont-Dore : Yahoué / Pont-des-Français', 'Mont-Dore: Boulari / Saint-Louis': 'Mont-Dore : Boulari / Saint-Louis', 'Mont-Dore south (La Coulée, Plum)': 'Sud du Mont-Dore (La Coulée, Plum)', ZR: 'Reste du territoire (Brousse et îles)',
         '13–14 May': '13-14 mai', '15 May': '15 mai', '16–17 May': '16-17 mai', '18–31 May': '18-31 mai', 'June': 'Juin', 'July': 'Juillet', 'Aug–Sep': 'Août-sept.'}
def zone(la, lo):
    best = min(Z, key=lambda z: math.hypot((la - z[1]) * 111, (lo - z[2]) * 103))
    d = math.hypot((la - best[1]) * 111, (lo - best[2]) * 103)
    return best[0] if d < 6 else (ZT if -22.1 < la < -21.9 else ZR)
MEDIA_FR = {'NC la 1ère, the 14 people killed': 'NC la 1ère, les 14 personnes tuées'}  # English photo/article credits
GRP = {'retail': 0, 'industry': 0, 'public': 1, 'school': 1, 'culture': 2, 'worship': 3, 'other': 4}

def timeline(template, S, B, K, zt=lambda x: x):
    """S, B, K are rows from the map (already translated for the French page); zone is computed from coordinates."""
    pts = [[r[0], r[1], round(r[2], 5), round(r[3], 5), GRP[r[8]], r[9], r[10], r[5], zt(zone(r[2], r[3])), r[6][:220]] for r in S]
    bar = [[r[0], r[1], round(r[2], 5), round(r[3], 5), r[4], r[8], r[9]] for r in B]
    dth = [[r[0], r[1], round(r[2], 5), round(r[3], 5), r[8], r[6][:240]] for r in K]
    data = dict(P=pts, B=bar, K=dth, PH=[[zt(p[0]), p[1], p[2]] for p in PH], Z=[zt(z[0]) for z in Z] + [zt(ZT), zt(ZR)])
    assert template.count('/*DATA*/') == 1
    return template.replace('/*DATA*/', 'const DATA=' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + ';')

def main():
    en = rd('nc-2024-damage-map.html')
    data = {n: arr(en, n) for n in BLOCKS}; data.update({n: line(en, n) for n in LINES})
    wr('nc-2024-timeline.html', timeline(rd('tools/timeline.template.html'), data['S'], data['B'], data['K']))

    fr = json.loads(rd('tools/i18n/fr.json'))
    missing = [x for x in strings(en) if x not in fr]
    t = lambda x: fr.get(x, x)
    F = {n: [list(r) for r in data[n]] for n in BLOCKS}
    for n, cols in COLS.items():
        for r in F[n]:
            for c in cols:
                if isinstance(r[c], str) and r[c]: r[c] = t(r[c])
    F['SRC'] = [[t(g[0]), t(g[1]), [[t(l[0]) if g[0] == 'Books' else l[0], l[1]] for l in g[2]]] for g in data['SRC']]
    F['COST'] = [[t(c[0])] + c[1:] for c in data['COST']]
    F['MEDIA'] = {t(k): [v[0], v[1], MEDIA_FR.get(v[2], v[2])] + v[3:] for k, v in data['MEDIA'].items()}
    for r in F['A']: r[5] = r[5].replace(',', '\u202f') if isinstance(r[5], str) else r[5]
    assert len(F['MEDIA']) == len(data['MEDIA'])
    sh = rd('tools/map.shell.fr.html')
    for n in BLOCKS + LINES:
        ph = '/*@%s@*/' % n; assert sh.count(ph) == 1, ph
        sh = sh.replace(ph, dump_block(n, F[n]) if n in BLOCKS else dump_line(n, F[n]))
    wr('nc-2024-damage-map.fr.html', sh)
    wr('nc-2024-timeline.fr.html', timeline(rd('tools/timeline.template.fr.html'), F['S'], F['B'], F['K'], lambda x: TL_FR.get(x, x)))

    print('buildings', len(data['S']), 'dated', sum(1 for r in data['S'] if r[9]), '| barricades', len(data['B']), '| deaths', len(data['K']))
    if missing:
        print('NOT TRANSLATED (%d strings, shown in English on the French pages): add them to tools/i18n/fr.json' % len(missing))
        for x in missing[:40]: print('  -', x[:110])
    if shell_of(en) != rd('tools/map.shell.en.html'):
        print('WARNING: the English map interface changed since the French shell was made.')
        print('         Apply the same change to tools/map.shell.fr.html, then refresh tools/map.shell.en.html with: python3 -I tools/build.py --accept-shell')
    if '--accept-shell' in sys.argv: wr('tools/map.shell.en.html', shell_of(en)); print('English shell snapshot refreshed.')

if __name__ == '__main__': main()
