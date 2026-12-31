"""Seconda fonte per un giorno sospetto: il file di Alpaca per titolo (tutta la barra) e, se risponde, la pagina pubblica dei prezzi di Yahoo (solo controllo, non entra nel calcolo)."""
import sys, pandas as pd, requests, datetime as dt
D = '/home/user/agentic_trading_system/stock/ricerca/dati/'
s, g = sys.argv[1], sys.argv[2]
p = pd.read_csv(D + f'alpaca_{s}_1Day_2015-01-01_2024-12-31_raw.csv.gz')
k = p.index[p.ora.astype(str).str[:10] == g]
print(p.loc[k[0] - 1:k[0] + 1].to_string(index=False) if len(k) else 'assente')
t = int(pd.Timestamp(g, tz='UTC').timestamp())
r = requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={t-5*86400}&period2={t+4*86400}&interval=1d', headers={'User-Agent': 'ricerca-azioni contatto@example.com'}, timeout=30)
print('yahoo', r.status_code)
if r.ok:
    d = r.json()['chart']['result'][0]; q = d['indicators']['quote'][0]
    for i, x in enumerate(d['timestamp']):
        print(dt.datetime.utcfromtimestamp(x).date(), round(q['open'][i], 2), round(q['high'][i], 2), round(q['low'][i], 2), round(q['close'][i], 2), q['volume'][i])
