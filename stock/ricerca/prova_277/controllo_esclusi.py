"""Cerca ogni nome escluso nell'elenco SEC dei simboli (gia' scaricato): stampa le somiglianze da guardare a mano."""
import csv, json, re, sys
sys.path.insert(0, '/home/user/agentic_trading_system/stock/ricerca/prova_277')
QUI = '/home/user/agentic_trading_system/stock/ricerca/prova_277/'
E = json.load(open('/home/user/agentic_trading_system/stock/ricerca/dati/sec_company_tickers.json')).values()

def n(s):
    s = re.sub(r'[^a-z0-9 ]', ' ', s.lower().replace('&', ' and ').replace("'", ''))
    return [w for w in s.split() if w not in ('inc', 'llc', 'the', 'and', 'co', 'company', 'corporation', 'corp', 'group', 'llp', 'com', 'holdings', 'de', 'ltd', 'plc')]

fuori = sorted({r['nome'] for r in csv.DictReader(open(QUI + 'legami.csv')) if not r['simbolo']})
titoli = {}
for e in E:
    titoli.setdefault(' '.join(n(e['title'])), e['ticker'])
for f in fuori:
    w = n(f)
    pref = ' '.join(w[:2])
    s = [f'{t}={k}' for k, t in titoli.items() if pref and (k == pref or k.startswith(pref + ' ') or (len(w) == 1 and k.split()[:1] == w))]
    if s:
        print(f, '->', s[:3])
print('nomi esclusi', len(fuori))
