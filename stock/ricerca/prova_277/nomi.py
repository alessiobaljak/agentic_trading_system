"""Nomi distinti della classifica Fortune con gli anni; confronto con Great Place to Work."""
import csv, re, sys, collections, pathlib
QUI = pathlib.Path('/home/user/agentic_trading_system/stock/ricerca/prova_277')
R = list(csv.DictReader(open(QUI / 'classifiche.csv')))
anni = collections.defaultdict(list)
for r in R:
    if r['fonte'] == 'fortune':
        anni[r['nome']].append(int(r['anno']))

def n(s):
    s = re.sub(r'[^a-z0-9 ]', ' ', s.lower().replace('&', ' and ').replace("'", ''))
    return {w for w in s.split() if w not in ('inc', 'llc', 'the', 'and', 'co', 'company', 'corporation', 'corp', 'group', 'llp', 'com')}

if __name__ == '__main__':
    if sys.argv[1:] == ['nomi']:
        print('; '.join(f"{k}[{','.join(str(a)[2:] for a in v)}]" for k, v in sorted(anni.items())))
    else:
        for a in range(2016, 2025):
            f = [r['nome'] for r in R if r['anno'] == str(a) and r['fonte'] == 'fortune']
            g = [r['nome'] for r in R if r['anno'] == str(a) and r['fonte'] == 'gptw']
            tr = sum(any(n(x) & n(y) for y in g) for x in f)
            print(a, 'fortune', len(f), 'gptw', len(g), 'ritrovati', tr)
        print('nomi distinti', len(anni))
