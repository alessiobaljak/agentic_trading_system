"""Nomi Fortune senza riscontro nella lista Great Place to Work dello stesso anno, e viceversa."""
from nomi import R, n

for a in range(2016, 2025):
    f = {r['nome']: r['posto'] for r in R if r['anno'] == str(a) and r['fonte'] == 'fortune'}
    g = {r['nome']: r['posto'] for r in R if r['anno'] == str(a) and r['fonte'] == 'gptw'}
    sf = [f'{x}#{p}' for x, p in f.items() if not any(n(x) & n(y) for y in g)]
    sg = [f'{y}#{p}' for y, p in g.items() if not any(n(x) & n(y) for x in f)]
    print(a, 'solo F:', '; '.join(sf), '| solo G:', '; '.join(sg))
