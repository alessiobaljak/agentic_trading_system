"""Unisce classifiche e legami a mano, controlla che ogni societa' data per quotata abbia barre il giorno dell'annuncio, scrive legami.csv e date_annuncio.csv. Nessun rendimento."""
import csv, datetime as dt, re, json, sys, collections
import pandas as pd
sys.path.insert(0, '/home/user/agentic_trading_system')
from stock.ricerca import serie_complete as S

QUI = '/home/user/agentic_trading_system/stock/ricerca/prova_277/'
from classifiche import fortune, F

C = [r for r in csv.DictReader(open(QUI + 'classifiche.csv')) if r['fonte'] == 'fortune']
M = collections.defaultdict(list)
for r in csv.DictReader(open(QUI + 'legami_a_mano.csv'), delimiter=';'):
    M[r['nome']].append(r)

# date di annuncio dai metadati della pagina di Fortune (ora universale)
D = {}
for a in range(2015, 2025):
    f, _ = __import__('scarica').scarica(F.format(a))
    s = re.search(r'"publishDate"\W{1,4}?(\d{10})', f.read_text(errors='ignore')).group(1)
    D[a] = dt.datetime.utcfromtimestamp(int(s))
with open(QUI + 'date_annuncio.csv', 'w') as fh:
    fh.write('anno,annuncio_utc,indirizzo\n' + ''.join(f'{a},{d:%Y-%m-%d %H:%M},{F.format(a)}\n' for a, d in D.items()))

p = S.barre(['col', 'simbolo', 'data', 'dollari'])
p = p[p.simbolo.isin({r['simbolo'] for v in M.values() for r in v if r['simbolo']})]
out, manca = [], []
for r in C:
    a = int(r['anno'])
    reg = [x for x in M.get(r['nome'], []) if x['anni'] == 'tutti' or str(a) in x['anni'].split(',')]
    if len(reg) != 1:
        manca.append((a, r['nome'], len(reg))); continue
    s, motivo = reg[0]['simbolo'], reg[0]['motivo_se_fuori']
    col = ''
    if s and a >= 2016:
        g = pd.Timestamp(D[a].date())
        x = p[(p.simbolo == s) & (p.data <= g) & (p.data >= g - pd.Timedelta(days=10))]
        cols = sorted(x.col.unique())
        if len(cols) == 1: col = cols[0]
        elif not cols: motivo = 'SENZA BARRE alla data di annuncio'
        else: col = max(cols, key=lambda c: x[x.col == c].dollari.mean()); motivo = 'piu serie: ' + ' '.join(cols)
    out.append(dict(anno=a, data_annuncio=f'{D[a]:%Y-%m-%d}', nome=r['nome'], simbolo=s, col=col, nota=motivo, fonte=r['url']))
with open(QUI + 'legami.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print('senza legame:', sorted({(n, k) for _, n, k in manca}))
print('note sulle quotate:', [(o['anno'], o['simbolo'], o['nota']) for o in out if o['simbolo'] and o['nota']])
for a in range(2016, 2025):
    q = [o for o in out if o['anno'] == a]
    print(a, D[a].date(), 'nomi', len(q), 'quotate con serie', len({o['col'] for o in q if o['col']}), 'fuori', sum(not o['col'] for o in q))
