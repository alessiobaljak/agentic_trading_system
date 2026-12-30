"""Prezzo di SPY e QQQ alle 15:50 contro la chiusura e alle 9:35 contro l'apertura (barre da un minuto già scaricate, fino al 31/12/2024)."""
import sys, glob, re, pandas as pd
from concurrent.futures import ProcessPoolExecutor
D = '/home/user/agentic_trading_system/stock/ricerca/dati/'
MEZZE = set('2016-11-25 2017-07-03 2017-11-24 2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24'.split())
def leggi(f):
    d = pd.read_csv(f); t = pd.to_datetime(d.iloc[:, 0].astype(str).str[:19]); o = [c for c in d.columns if c.lower() == 'open'][0]; k = [c for c in d.columns if c.lower() == 'close'][0]
    d = pd.DataFrame({'t': t, 'o': d[o], 'c': d[k]}); d = d[d.t < '2025-01-01']; d['g'] = d.t.dt.strftime('%Y-%m-%d'); d['m'] = d.t.dt.strftime('%H:%M'); r = []
    for g, x in d.groupby('g'):
        x = x.set_index('m'); fine, prima = ('12:59', '12:50') if g in MEZZE else ('15:59', '15:50')
        a, b = x.loc['09:30':fine], x.loc[prima:fine]; e = x.loc['09:35':fine]
        if len(a) and len(b) and len(e) and a.index[0] <= '09:33': r.append((g, b.o.iloc[0] / a.c.iloc[-1], e.o.iloc[0] / a.o.iloc[0]))
    return pd.DataFrame(r, columns=['g', 'prima_della_chiusura', 'dopo_l_apertura'])
if __name__ == '__main__':
    s = sys.argv[1]; F = [f for f in sorted(glob.glob(D + f'alpaca_{s}_1Min_*_all.csv.gz')) if re.search(r'_20\d\d-(01|04|07|10)-01_20\d\d-(01|04|07|10)-01_', f) and '1Min_2025' not in f and '1Min_2026' not in f]
    with ProcessPoolExecutor(4) as ex: R = pd.concat(ex.map(leggi, F)).drop_duplicates('g').set_index('g').sort_index()
    R.to_csv(sys.argv[2]); print(s, len(F), len(R), R.index[0], R.index[-1], R.describe().round(5).to_string())
