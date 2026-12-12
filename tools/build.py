"""Build the four pages and the GeoJSON files from the dataset in data/.

    python3 -I tools/build.py

Inputs
  data/*.csv                       the dataset (see data/README.md); edit these
  tools/media.json                 photo index for the map (site only, not part of the dataset)
  tools/map.shell.en.html          English interface of the map, data replaced by /*@NAME@*/ placeholders
  tools/map.shell.fr.html          French interface of the map; repeat any change made to the English one
  tools/timeline.template.html     English timeline template
  tools/timeline.template.fr.html  French timeline template
  tools/i18n/fr.json               English data string -> French

Outputs
  nc-2024-damage-map.html, nc-2024-timeline.html, nc-2024-damage-map.fr.html, nc-2024-timeline.fr.html
  data/geojson/*.geojson           one file per layer, with English and French text
"""
import re, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_strings import ROOT, COLS, strings
import datastore, frame as site

def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def wr(p, t):
    p = os.path.join(ROOT, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)
def page(name, lang, text):
    """Write a finished page to its folder, inside the site frame."""
    title = re.search(r'<title>(.*?)</title>', text).group(1)
    text = text.replace('@@N@@', str(len(datastore.read_table('S'))))
    wr(site.PAGES[name][lang] + '/index.html', site.frame(text, name, lang, title))
BLOCKS = ['S', 'D', 'A', 'K', 'R', 'B']; LINES = ['MEDIA', 'MORE', 'SRC', 'COST']

def fill(shell, d):
    for n in BLOCKS + LINES:
        ph = '/*@%s@*/' % n; assert shell.count(ph) == 1, ph
        shell = shell.replace(ph, dump_block(n, d[n]) if n in BLOCKS else dump_line(n, d[n]))
    return shell
def dump_block(n, rows): return 'const %s = [\n%s\n];' % (n, ',\n'.join(' ' + json.dumps(r, ensure_ascii=False) for r in rows))
def dump_line(n, v): return 'const %s = %s;' % (n, json.dumps(v, ensure_ascii=False))

# ---------- timeline data
Z = [('Ducos / Kaméré', -22.237, 166.440), ('Rivière-Salée / 6e km', -22.240, 166.466), ('Normandie / Tina', -22.228, 166.483), ('Montravel / Vallée-du-Tir', -22.256, 166.450), ('Magenta / Portes-de-Fer', -22.265, 166.466), ('Central & south Nouméa', -22.285, 166.447), ('Nouville', -22.264, 166.410), ('Koutio / Auteuil (Dumbéa)', -22.213, 166.471), ('Dumbéa-sur-Mer / north Dumbéa', -22.190, 166.445), ('Païta', -22.132, 166.365), ('Mont-Dore: Yahoué / Pont-des-Français', -22.215, 166.505), ('Mont-Dore: Boulari / Saint-Louis', -22.232, 166.535), ('Mont-Dore south (La Coulée, Plum)', -22.265, 166.60)]
ZT, ZR = 'Tontouta / La Tontouta', 'Rest of the territory (bush and islands)'
PH = [('13–14 May', '2024-05-13', '2024-05-14'), ('15 May', '2024-05-15', '2024-05-15'), ('16–17 May', '2024-05-16', '2024-05-17'), ('18–31 May', '2024-05-18', '2024-05-31'), ('June', '2024-06-01', '2024-06-30'), ('July', '2024-07-01', '2024-07-31'), ('Aug–Oct', '2024-08-01', '2024-12-31')]
TL_FR = {'Central & south Nouméa': 'Centre et sud de Nouméa', 'Dumbéa-sur-Mer / north Dumbéa': 'Dumbéa-sur-Mer / nord de Dumbéa', 'Mont-Dore: Yahoué / Pont-des-Français': 'Mont-Dore : Yahoué / Pont-des-Français', 'Mont-Dore: Boulari / Saint-Louis': 'Mont-Dore : Boulari / Saint-Louis', 'Mont-Dore south (La Coulée, Plum)': 'Sud du Mont-Dore (La Coulée, Plum)', ZR: 'Reste du territoire (Brousse et îles)',
         '13–14 May': '13-14 mai', '15 May': '15 mai', '16–17 May': '16-17 mai', '18–31 May': '18-31 mai', 'June': 'Juin', 'July': 'Juillet', 'Aug–Oct': 'Août-oct.'}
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

def geojson(data, F):
    """One FeatureCollection per layer. Properties carry the CSV columns plus French text as <column>_fr."""
    os.makedirs(os.path.join(ROOT, 'data', 'geojson'), exist_ok=True)
    for key, (fn, pre, dig, cols) in datastore.T.items():
        rows, ids = datastore.read_table(key, with_ids=True)
        names = [c for c, _ in cols]; feats = []
        for i, r, f in zip(ids, rows, F[key]):
            p = {'id': i}
            for j, c in enumerate(names):
                if c in ('lat', 'lon'): continue
                p[c] = r[j]
                if j in COLS.get(key, []) and f[j] != r[j]: p[c + '_fr'] = f[j]
            feats.append({'type': 'Feature', 'id': i, 'geometry': {'type': 'Point', 'coordinates': [r[names.index('lon')], r[names.index('lat')]]}, 'properties': p})
        wr('data/geojson/' + fn.replace('.csv', '.geojson'), json.dumps({'type': 'FeatureCollection', 'features': feats}, ensure_ascii=False, indent=0) + '\n')

FILES = [  # table key, French label, English label
    ('S', 'Bâtiments et sites endommagés', 'Damaged buildings and sites'), ('B', 'Barrages', 'Barricades'), ('K', 'Décès', 'Deaths'),
    ('A', 'Interpellations', 'Arrests'), ('D', 'Décompte par quartier (liste gouvernementale)', 'Counts by neighbourhood (government list)'),
    ('R', 'Sites vérifiés non endommagés', 'Sites checked and not damaged')]
TYPES = [('retail', 'Commerces et centres commerciaux', 'Shops and shopping centres'), ('industry', 'Usines, entrepôts et ateliers', 'Factories, warehouses and workshops'),
         ('public', 'Services publics et santé', 'Public and health services'), ('school', 'Écoles et formation', 'Schools and training'),
         ('culture', 'Vie associative, culture et sport', 'Community, culture and sport'), ('worship', 'Lieux de culte', 'Places of worship'), ('other', 'Autre ou inconnu', 'Other or unknown')]
STATUS = {'b': ('Incendié ou détruit', 'Burned or destroyed'), 'p': ('Partiellement incendié ou endommagé', 'Partly burned or damaged'), 'o': ('Ruine (OpenStreetMap)', 'Ruin (OpenStreetMap)')}
FEATURED = ['Médiathèque de Rivière-Salée', 'Plexus shopping centre', 'Jacarandas / Louise-de-Greslan school complex', 'Église de Saint-Louis']  # English names, must have a photo
MON = {'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(), 'en': 'January February March April May June July August September October November December'.split()}
def photo_sites(data):
    """Rows of the buildings table shown on the Photos page: one per distinct photo, oldest first."""
    seen = set(); pick = []
    for i, r in sorted(enumerate(data['S']), key=lambda x: (x[1][9] or '9999', x[1][0])):
        m = data['MEDIA'].get(r[0])
        if m and m[0] and m[4] == 'photo' and m[0] not in seen: seen.add(m[0]); pick.append(i)
    return pick
def extra(): return json.loads(rd('tools/site_extra.json'))
def more(data, names):
    """For the map popups: site name -> [record id, photos, press reports] for each site with a detail view."""
    ids = datastore.read_table('S', with_ids=True)[1]; x = extra()
    return {names[i][0]: [ids[i], 1 + len(x.get(ids[i], {}).get('photos', [])), len(x.get(ids[i], {}).get('reports', []))] for i in photo_sites(data)}
def exports(data):
    """data/photos.csv and data/press_reports.csv, written from tools/media.json and tools/site_extra.json."""
    import csv, io
    ids = {}
    for key in ('S', 'K', 'B', 'R', 'A', 'D'):
        rows, rid = datastore.read_table(key, with_ids=True)
        for r, i in zip(rows, rid): ids.setdefault(str(r[0]), i)
    names = {i: n for n, i in ids.items()}; x = extra()
    ph = [[ids[n], n, 'main', v[0], v[2], v[3], '', '', ''] for n, v in data['MEDIA'].items() if v[0]]
    ph += [[i, names[i], 'more', p['image_url'], p['credit'], p['page_url'], p.get('published', ''), p['shows_en'], p['shows_fr']] for i, v in x.items() for p in v.get('photos', [])]
    rp = [[i, names[i], q['date'], q['en'], q['fr'], q['source'], q['url']] for i, v in x.items() for q in v.get('reports', [])]
    for fn, head, rows in (('photos.csv', ['record_id', 'name', 'role', 'image_url', 'credit', 'source_page', 'published_on', 'description_en', 'description_fr'], sorted(ph, key=lambda r: (r[0], r[2], r[6], r[3]))),
                           ('press_reports.csv', ['record_id', 'name', 'date', 'report_en', 'report_fr', 'source', 'url'], sorted(rp, key=lambda r: (r[0], r[2], r[6])))):
        o = io.StringIO(); csv.writer(o, lineterminator='\n').writerows([head] + rows)
        with open(os.path.join(ROOT, 'data', fn), 'w', encoding='utf-8-sig', newline='') as f: f.write(o.getvalue())
    return len(ph), len(rp)
def home_parts(data, F, lang):
    """The home page's two small charts and its example sites."""
    import html, urllib.parse, collections
    fr = lang == 'fr'; e = html.escape; S = F['S'] if fr else data['S']; IDS = datastore.read_table('S', with_ids=True)[1]
    EXTRA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site_extra.json'), encoding='utf-8'))
    per = collections.Counter(r[9] for r in data['S'] if r[9]); days = ['2024-05-%02d' % d for d in range(13, 32)]; top = max(per[d] for d in days)
    tip = (lambda d, n: '%d mai : %d' % (int(d[-2:]), n)) if fr else (lambda d, n: '%d May: %d' % (int(d[-2:]), n))
    day = '<div class="daychart" role="img" aria-label="%s">%s</div><div class="dayaxis" aria-hidden="true">%s</div>' % (
        e('; '.join(tip(d, per[d]) for d in days)),
        ''.join('<div style="height:%.1f%%" title="%s">%s</div>' % (100.0 * per[d] / top, tip(d, per[d]), '<span>%d</span>' % per[d] if per[d] else '') for d in days),
        ''.join('<span>%s</span>' % (int(d[-2:]) if int(d[-2:]) % 2 else '') for d in days))
    cnt = collections.Counter(r[8] for r in data['S']); mx = max(cnt.values())
    typ = '<div class="typechart">%s</div>' % ''.join('<div class="r"><span>%s</span><i style="width:%.1f%%"></i><b>%d</b></div>' % (lf if fr else le, 100.0 * cnt[k] / mx, cnt[k])
                                                   for k, lf, le in sorted(TYPES, key=lambda t: (t[0] == 'other', -cnt[t[0]])))
    def when(r):
        if not r[9]: return 'Date non précisée' if fr else 'Date not reported'
        y, mo, d = map(int, r[9].split('-'))
        w = (('vers le ' if r[10] else '') + '%s %s %d' % ('1er' if d == 1 else d, MON['fr'][mo - 1], y)) if fr else (('around ' if r[10] else '') + '%d %s %d' % (d, MON['en'][mo - 1], y))
        return w[0].upper() + w[1:]
    def card(i, note=False):
        r = S[i]; m = data['MEDIA'][data['S'][i][0]]
        more = ''
        if note:  # the detail view opened by clicking the card
            L = (('Ce que l’on sait', 'Sources', 'Photo', 'Lire l’article d’origine', 'Voir sur la carte', 'Identifiant de la fiche', 'emplacement exact', 'emplacement approximatif', 'Photo précédente', 'Photo suivante', 'Ce que la presse a rapporté') if fr else
                 ('What is known', 'Sources', 'Photo', 'Read the original article', 'See on the map', 'Record ID', 'exact location', 'approximate location', 'Previous photo', 'Next photo', 'What the press reported'))
            tname = next((lf if fr else le) for k, lf, le in TYPES if k == r[8])
            x = EXTRA.get(IDS[i], {}); lg = 'fr' if fr else 'en'; col = ' :' if fr else ':'
            def day(d):  # 2024-05-29 or 2024-05 -> 29 May 2024 / May 2024
                p = d.split('-'); mo = MON[lg][int(p[1]) - 1] if len(p) > 1 else ''
                return ' '.join(([('1er' if fr and int(p[2]) == 1 else str(int(p[2])))] if len(p) > 2 else []) + ([mo] if mo else []) + [p[0]])
            fig = lambda img, cap, credit, link: ('<figure><img src="%s" alt="%s" referrerpolicy="no-referrer" onerror="this.closest(\'figure\').remove()"><figcaption>%s<a href="%s" target="_blank" rel="noopener">%s ↗</a></figcaption></figure>'
                                                  % (e(img), e(cap), (e(cap) + ' · ') if cap else '', e(link), e(credit)))
            figs = [fig(m[0], '', m[2], m[3])] + [fig(p['image_url'], ((day(p['published']) + col + ' ') if p.get('published') else '') + p['shows_' + lg], p['credit'], p['page_url']) for p in x.get('photos', [])]
            car = '<div class="car"><div class="track">%s</div>%s</div>' % (''.join(figs), ('<button class="pv" aria-label="%s">‹</button><button class="nx" aria-label="%s">›</button><span class="n">1 / %d</span>' % (L[8], L[9], len(figs))) if len(figs) > 1 else '')
            reps = sorted(x.get('reports', []), key=lambda q: q['date'])
            rep = ('<h3>%s</h3><ul class="rep">%s</ul>' % (L[10], ''.join('<li><b>%s</b> %s <a href="%s" target="_blank" rel="noopener">%s ↗</a></li>' % (day(q['date']), e(q[lg]), e(q['url']), e(q['source'])) for q in reps))) if reps else ''
            more = car + ('<div class="dbody"><p class="kicker">%s</p><h2 id="dtitle">%s</h2>'
                    '<p class="tags"><span class="st %s">%s</span><span>%s</span><span>%s</span><span>%s</span></p><h3>%s</h3><p>%s</p>%s<h3>%s</h3><p>%s</p>'
                    '<p class="muted">%s%s <code>%s</code></p>'
                    '<div class="btns"><a class="btn" href="@MAP@#q=%s">%s</a><a class="btn alt" href="%s" target="_blank" rel="noopener">%s ↗</a></div></div>') % (
                e(r[1]), e(r[0]), r[4], STATUS[r[4]][0 if fr else 1], when(r), tname, L[6] if r[5] else L[7], L[0], e(r[6]) or '—', rep, L[1], e(r[7]),
                L[5], col, IDS[i], urllib.parse.quote(r[0]), L[4], e(m[3]), L[3])
            more = '<template>' + more + '</template>'
        return ('<article class="f"' + (' id="%s"' % IDS[i] if note else '') + ' data-ll="%.5f,%.5f" data-st="%s" data-type="%s"><img src="%s" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()"><div><h3>%s</h3><p>%s</p><p>%s%s</p>%s'
                '<small><a href="%s" target="_blank" rel="noopener">Photo%s %s ↗</a></small><a class="go" href="@MAP@#q=%s">%s</a></div>' + more.replace('%', '%%') + '</article>') % (
            r[2], r[3], r[4], r[8], e(m[0]), e(r[0]), e(r[1]), when(r), (' · ' + STATUS[r[4]][0 if fr else 1]) if note else '', '<p class="n">%s</p>' % e(r[6]) if note and r[6] else '',
            e(m[3]), ' :' if fr else ':', e(m[2]), urllib.parse.quote(r[0]), 'Voir sur la carte →' if fr else 'See on the map →')
    cards = ''.join(card(next(n for n, r in enumerate(data['S']) if r[0] == name)) for name in FEATURED)
    # photo page: every building with a photo, one card per distinct photo, oldest first
    pick = photo_sites(data)
    tc = collections.Counter(data['S'][i][8] for i in pick)
    chips = '<button class="on" data-t="">%s <span>%d</span></button>' % ('Tous' if fr else 'All', len(pick)) + ''.join(
        '<button data-t="%s">%s <span>%d</span></button>' % (k, lf if fr else le, tc[k]) for k, lf, le in TYPES if tc[k])
    later = sum(n for d, n in per.items() if d > '2024-05-31')
    n = len(data['S']); dated = sum(1 for r in data['S'] if r[9]); miss = int(round((2500 - n) / 100.0) * 100)
    return {'GALLERY': ''.join(card(i, True) for i in pick), 'CHIPS': chips, 'N_PHOTOS': str(len(pick)),
            'DAYCHART': day, 'TYPECHART': typ, 'FEATURED': cards, 'N_LATER': str(later), 'PCT': str(round(100.0 * n / 2500)),
            'N_MISS': format(miss, ',').replace(',', '\u202f' if fr else ','), 'N_UNDATED': str(n - dated)}
def docs(data, F):
    """Home, data and about pages, from the fragments in tools/pages/."""
    n_src = sum(len(g[2]) for g in data['SRC'])
    pts = json.dumps([[round(r[2], 4), round(r[3], 4)] for r in data['S']], separators=(',', ':'))
    titles = {'home': {'fr': 'NC 2024 : la carte. Dégâts des émeutes de 2024 en Nouvelle-Calédonie', 'en': 'NC 2024: the map. Damage from the 2024 unrest in New Caledonia'},
              'data': {'fr': 'Données · NC 2024 : la carte', 'en': 'Data · NC 2024: the map'},
              'about': {'fr': 'À propos · NC 2024 : la carte', 'en': 'About · NC 2024: the map'},
              'sites': {'fr': 'Photos · NC 2024 : la carte', 'en': 'Photos · NC 2024: the map'}}
    NX = exports(data)
    for lang in ('fr', 'en'):
        fr = lang == 'fr'; num = (lambda n: format(n, ',').replace(',', '\u202f')) if fr else (lambda n: format(n, ','))
        rows = ''
        for key, lf, le in FILES:
            fn = datastore.T[key][0]
            rows += '<tr><td><b>%s</b><br><code>%s</code></td><td class="n">%s</td><td class="dl"><a class="btn sm" href="@DATADIR@%s" download>CSV</a> <a class="btn sm alt" href="@DATADIR@geojson/%s" download>GeoJSON</a></td></tr>' % (lf if fr else le, fn, num(len(data[key])), fn, fn.replace('.csv', '.geojson'))
        rows += '<tr><td><b>%s</b><br><code>sources.csv</code>, <code>source_groups.csv</code></td><td class="n">%s</td><td class="dl"><a class="btn sm" href="@DATADIR@sources.csv" download>CSV</a> <a class="btn sm alt" href="@DATADIR@source_groups.csv" download>%s</a></td></tr>' % ('Sources consultées' if fr else 'Sources consulted', num(n_src), 'Groupes' if fr else 'Groups')
        for fn, lf, le, n in (('photos.csv', 'Photos de presse : liens et crédits', 'Press photos: links and credits', NX[0]), ('press_reports.csv', 'Ce que la presse a rapporté, site par site', 'What the press reported, site by site', NX[1])):
            rows += '<tr><td><b>%s</b><br><code>%s</code></td><td class="n">%s</td><td class="dl"><a class="btn sm" href="@DATADIR@%s" download>CSV</a></td></tr>' % (lf if fr else le, fn, num(n), fn)
        rows += '<tr><td><b>%s</b><br><code>costs.csv</code></td><td class="n">%s</td><td class="dl"><a class="btn sm" href="@DATADIR@costs.csv" download>CSV</a></td></tr>' % ('Estimations de coût' if fr else 'Cost estimates', len(data['COST']))
        table = '<table><thead><tr><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table>' % ((('Fichier', 'Lignes', 'Télécharger') if fr else ('File', 'Rows', 'Download')) + (rows,))
        for name in ('home', 'data', 'about', 'sites'):
            body = rd('tools/pages/%s.%s.html' % (name, lang))
            for k, v in {**home_parts(data, F, lang), 'N_BLD': num(len(data['S'])), 'N_BAR': num(len(data['B'])), 'N_SRC': num(n_src), 'N_DATED': num(sum(1 for r in data['S'] if r[9])), 'POINTS': pts, 'FILES': table}.items():
                body = body.replace('@@%s@@' % k, v)
            assert '@@' not in body, name
            wr(site.PAGES[name][lang] + '/index.html', site.doc(name, lang, titles[name][lang], body))

def main():
    data = datastore.load(); data['MORE'] = more(data, data['S'])
    en = fill(rd('tools/map.shell.en.html'), data)
    page('map', 'en', en)
    page('timeline', 'en', timeline(rd('tools/timeline.template.html'), data['S'], data['B'], data['K']))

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
    F['MORE'] = more(data, F['S'])
    F['MEDIA'] = {t(k): [v[0], v[1], MEDIA_FR.get(v[2], v[2])] + v[3:] for k, v in data['MEDIA'].items()}
    for r in F['A']: r[5] = r[5].replace(',', '\u202f') if isinstance(r[5], str) else r[5]
    assert len(F['MEDIA']) == len(data['MEDIA'])
    page('map', 'fr', fill(rd('tools/map.shell.fr.html'), F))
    geojson(data, F)
    page('timeline', 'fr', timeline(rd('tools/timeline.template.fr.html'), F['S'], F['B'], F['K'], lambda x: TL_FR.get(x, x)))
    docs(data, F)
    # The four nc-2024-*.html files at the root are the frozen single-file originals (11 Dec 2026). Never written here.
    wr('index.html', site.redirect('fr/'))

    print('buildings', len(data['S']), 'dated', sum(1 for r in data['S'] if r[9]), '| barricades', len(data['B']), '| deaths', len(data['K']))
    if missing:
        print('NOT TRANSLATED (%d strings, shown in English on the French pages): add them to tools/i18n/fr.json' % len(missing))
        for x in missing[:40]: print('  -', x[:110])

if __name__ == '__main__': main()
