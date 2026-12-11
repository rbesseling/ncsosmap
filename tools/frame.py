"""Site frame shared by every page: addresses, top bar, footer, head tags, and the home / data / about pages."""
import os, json, html, subprocess, datetime, posixpath
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://rbesseling.github.io/ncsosmap/'
REPO = 'https://github.com/rbesseling/ncsosmap'
PAGES = {  # page -> language -> folder (each holds an index.html)
    'home': {'fr': 'fr', 'en': 'en'},
    'map': {'fr': 'fr/carte', 'en': 'en/map'},
    'timeline': {'fr': 'fr/chronologie', 'en': 'en/timeline'},
    'sites': {'fr': 'fr/photos', 'en': 'en/photos'},
    'data': {'fr': 'fr/donnees', 'en': 'en/data'},
    'about': {'fr': 'fr/a-propos', 'en': 'en/about'},
}
OLD = {'nc-2024-damage-map.html': ('map', 'en'), 'nc-2024-damage-map.fr.html': ('map', 'fr'),
       'nc-2024-timeline.html': ('timeline', 'en'), 'nc-2024-timeline.fr.html': ('timeline', 'fr')}
T = {
 'fr': dict(brand='NC 2024\u00a0: la carte', tag='Nouvelle-Calédonie, émeutes de 2024', map='Carte', timeline='Chronologie', sites='Photos', data='Données', about='À propos', home='Accueil',
            other='English', me='Français', nav='Navigation principale',
            foot1="Recherche indépendante en sources ouvertes sur les émeutes qui ont débuté en Nouvelle-Calédonie le 13 mai 2024. Ce n’est pas un document officiel ; il peut comporter des erreurs ou des lacunes.",
            pages='Pages', more='Données et contact', lic='Données sous licence ODbL 1.0', fix='Signaler une erreur', code='Code et données sur GitHub', upd='Dernière mise à jour des données : ',
            desc="Carte et chronologie des bâtiments endommagés, des barrages et des morts pendant les émeutes de 2024 en Nouvelle-Calédonie, établies à partir de sources publiques. Données ouvertes."),
 'en': dict(brand='NC 2024: the map', tag='New Caledonia, 2024 unrest', map='Map', timeline='Timeline', sites='Photos', data='Data', about='About', home='Home',
            other='Français', me='English', nav='Main navigation',
            foot1='Independent open-source research on the unrest that began in New Caledonia on 13 May 2024. It is not an official record and may contain errors or gaps.',
            pages='Pages', more='Data and contact', lic='Data licensed under ODbL 1.0', fix='Report an error', code='Code and data on GitHub', upd='Data last updated: ',
            desc='A map and timeline of the buildings damaged, the barricades and the deaths during the 2024 unrest in New Caledonia, compiled from public sources. Open data.'),
}
MONTHS = {'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(),
          'en': 'January February March April May June July August September October November December'.split()}
MARK = '<svg width="20" height="20" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="24" fill="none" stroke="#f0883e" stroke-width="7"/><circle cx="32" cy="32" r="11" fill="#e5484d"/></svg>'

def rel(frm, to):
    """Relative address from the page folder `frm` to the folder or file `to` (both relative to the site root)."""
    r = posixpath.relpath(to or '.', frm or '.')
    return r if posixpath.splitext(to)[1] else ('./' if r == '.' else r + '/')
def url(page, lang, frm): return rel(frm, PAGES[page][lang])

def updated(lang):
    """Date of the last change to data/: today if there are uncommitted changes, else the last commit that touched it."""
    try:
        dirty = subprocess.run(['git', 'status', '--porcelain', 'data'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        d = datetime.date.today().isoformat() if dirty else subprocess.run(['git', 'log', '-1', '--format=%cs', '--', 'data'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        y, m, dd = map(int, d.split('-'))
    except Exception:
        t = datetime.date.today(); y, m, dd = t.year, t.month, t.day
    return ('%d %s %d' % (dd, MONTHS[lang][m - 1], y)) if lang == 'en' else ('%s %s %d' % ('1er' if dd == 1 else dd, MONTHS[lang][m - 1], y))

def head(page, lang, title):
    frm = PAGES[page][lang]; t = T[lang]; o = 'en' if lang == 'fr' else 'fr'; e = html.escape
    here = BASE + frm + '/'
    return '\n'.join([
        '<link rel="stylesheet" href="%s?v=%s">' % (rel(frm, 'assets/site.css'), __import__('hashlib').md5(open(os.path.join(ROOT, 'assets/site.css'), 'rb').read()).hexdigest()[:8]),
        '<link rel="icon" type="image/svg+xml" href="%s">' % rel(frm, 'assets/favicon.svg'),
        '<meta name="description" content="%s">' % e(t['desc']),
        '<link rel="canonical" href="%s">' % here,
        '<link rel="alternate" hreflang="%s" href="%s">' % (lang, here),
        '<link rel="alternate" hreflang="%s" href="%s">' % (o, BASE + PAGES[page][o] + '/'),
        '<meta property="og:type" content="website">', '<meta property="og:site_name" content="%s">' % e(t['brand']),
        '<meta property="og:title" content="%s">' % e(title), '<meta property="og:description" content="%s">' % e(t['desc']),
        '<meta property="og:url" content="%s">' % here, '<meta property="og:image" content="%sassets/share.png">' % BASE,
        '<meta name="twitter:card" content="summary_large_image">'])

def nav(page, lang):
    frm = PAGES[page][lang]; t = T[lang]; o = 'en' if lang == 'fr' else 'fr'
    links = ''.join('<a href="%s"%s>%s</a>' % (url(p, lang, frm), ' class="on" aria-current="page"' if p == page else '', t[p]) for p in ('map', 'timeline', 'sites', 'data', 'about'))
    lg = ('<b>FR</b><a href="%s" lang="en" hreflang="en" title="English">EN</a>' if lang == 'fr' else '<a href="%s" lang="fr" hreflang="fr" title="Français">FR</a><b>EN</b>') % url(page, o, frm)
    return '<nav class="site" aria-label="%s"><a class="brand" href="%s">%s<span>%s <small>%s</small></span></a><div class="links">%s</div><div class="lg">%s</div></nav>' % (
        t['nav'], url('home', lang, frm), MARK, t['brand'], t['tag'], links, lg)

def foot(page, lang):
    frm = PAGES[page][lang]; t = T[lang]
    li = ''.join('<li><a href="%s">%s</a></li>' % (url(p, lang, frm), t[p]) for p in ('home', 'map', 'timeline', 'sites', 'data', 'about'))
    return ('<footer class="sitefoot"><div class="in"><div><b>%s</b><p>%s</p><p>%s%s</p></div><div><b>%s</b><ul>%s</ul></div>'
            '<div><b>%s</b><ul><li><a href="%s">%s</a></li><li><a href="%s/issues">%s</a></li><li><a href="%s">%s</a></li></ul></div></div></footer>') % (
        t['brand'], t['foot1'], t['upd'], updated(lang), t['pages'], li, t['more'],
        REPO + '/blob/main/data/LICENSE.md', t['lic'], REPO, t['fix'], REPO, t['code'])

def links(s, page, lang):
    """Fill the @MAP@-style address tokens and the frame markers in a template."""
    frm = PAGES[page][lang]
    for p in PAGES: s = s.replace('@%s@' % p.upper(), url(p, lang, frm))
    s = s.replace('@DATADIR@', rel(frm, 'data')).replace('@REPO@', REPO).replace('@UPDATED@', updated(lang))
    return s
def frame(s, page, lang, title):
    s = s.replace('<!--@HEAD@-->', head(page, lang, title)).replace('<!--@NAV@-->', nav(page, lang)).replace('<!--@FOOT@-->', foot(page, lang))
    return links(s, page, lang)

def doc(page, lang, title, body):
    """A home / data / about page: the body fragment from tools/pages/ wrapped in the site frame."""
    return frame('<!DOCTYPE html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>%s</title>\n<!--@HEAD@-->\n</head>\n<body class="doc">\n<!--@NAV@-->\n<main>\n%s\n</main>\n<!--@FOOT@-->\n</body>\n</html>\n' % (lang, html.escape(title), body), page, lang, title)

def redirect(target, lang='fr'):
    return ('<!DOCTYPE html>\n<html lang="%s"><head><meta charset="utf-8">\n<title>NC 2024 : la carte</title>\n<meta http-equiv="refresh" content="0; url=%s">\n'
            '<link rel="canonical" href="%s">\n</head><body><p><a href="%s">%s</a></p></body></html>\n') % (lang, target, BASE + target, target, 'Continuer' if lang == 'fr' else 'Continue')
