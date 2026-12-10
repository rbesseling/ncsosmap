"""List every translatable data string in the English map. Usage: python3 -I tools/extract_strings.py"""
import re, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = {'S': [0, 1, 6, 7], 'B': [0, 1, 6, 7], 'K': [0, 1, 6, 7], 'A': [0, 1, 6, 7], 'R': [0, 1, 5, 6]}
def load():
    return open(os.path.join(ROOT, 'nc-2024-damage-map.html'), encoding='utf-8').read()
def arr(s, n):
    return json.loads('[' + re.search(r'const %s = \[\n(.*?)\n\];' % n, s, re.S).group(1) + ']')
def line(s, n):
    return json.loads(re.search(r'const %s = (.*?);\n' % n, s).group(1))
def strings(s):
    out = []
    for n, cols in COLS.items():
        for r in arr(s, n):
            out += [r[c] for c in cols if isinstance(r[c], str) and r[c]]
    for g in line(s, 'SRC'):
        out += [g[0], g[1]]
        if g[0] == 'Books': out += [l[0] for l in g[2]]
    out += [c[0] for c in line(s, 'COST')]
    seen = set(); return [x for x in out if not (x in seen or seen.add(x))]
if __name__ == '__main__':
    st = strings(load()); print(len(st), sum(map(len, st)))
