"""Controllo dei legami: (1) 20 legami con titolo presi a caso (seme 277) contro i dati della SEC; (2) nomi esclusi cercati nell'elenco SEC dei simboli; (3) cik della serie per tutti i legami."""
import csv, json, sys, random, time, re, pathlib
import pandas as pd, requests
sys.path.insert(0, '/home/user/agentic_trading_system')
from stock.ricerca import serie_complete as S

QUI = pathlib.Path('/home/user/agentic_trading_system/stock/ricerca/prova_277')
DD = pathlib.Path('/home/user/agentic_trading_system/stock/ricerca/dati/p277/sec')
DD.mkdir(parents=True, exist_ok=True)
L = list(csv.DictReader(open(QUI / 'legami.csv')))

def sec(cik):
    f = DD / f'{cik}.json'
    if not f.exists():
        time.sleep(5)
        r =requests.get(f'https://data.sec.gov/submissions/CIK{int(cik):010d}.json', headers={'User-Agent': 'ricerca-azioni contatto@example.com'}, timeout=40)
        r.raise_for_status()
        d = r.json()
        f.write_text(json.dumps({k: d.get(k) for k in ('name', 'formerNames', 'tickers', 'exchanges')}))
    return json.loads(f.read_text())

q = [dict(col=o['col'], data=pd.Timestamp(o['data_annuncio']), nome=o['nome'], simbolo=o['simbolo'], anno=o['anno']) for o in L if o['col']]
q = S.attacca_serie(pd.DataFrame(q))
coppie = q.drop_duplicates(['nome', 'simbolo'])
senza = coppie[coppie.cik.isna()]
print('legami con titolo distinti', len(coppie), 'senza societa nella serie:', list(zip(senza.nome, senza.simbolo, senza.anno)))
q.to_csv(QUI / 'legami_cik.csv', index=False)

random.seed(277)
prova = random.sample(sorted((r.nome, r.simbolo) for r in coppie.itertuples()), 20)
righe = []
for n, s in prova:
    x = q[(q.nome == n) & (q.simbolo == s)].dropna(subset=['cik'])
    if x.empty:
        righe.append((n, s, '', 'nessun cik', '', ''))
        continue
    cik = int(x.cik.iloc[0]); d = sec(cik)
    prima = '; '.join(e['name'] for e in d['formerNames'] or [])
    righe.append((n, s, cik, d['name'], prima, ' '.join(d['tickers'] or [])))
with open(QUI / 'controllo_20_legami.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['nome_in_classifica', 'simbolo', 'cik', 'nome_sec', 'nomi_precedenti', 'simboli_sec', 'indirizzo'])
    w.writerows([(*r, f'https://data.sec.gov/submissions/CIK{int(r[2]):010d}.json' if r[2] != '' else '') for r in righe])
for r in righe:
    print(r[0][:28], '|', r[1], '|', r[3][:34], '|', r[4][:30], '|', r[5][:16])
