"""SPY e QQQ: prezzi a diverse ore contro chiusura e apertura delle stesse barre al minuto (un processo solo). Uso: 02_minuti.py SPY"""
import sys, glob, re, pandas as pd
D = '/home/user/agentic_trading_system/stock/ricerca/dati/'
MEZZE = set('2016-11-25 2017-07-03 2017-11-24 2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24'.split())
s = sys.argv[1]; F = [f for f in sorted(glob.glob(D + f'alpaca_{s}_1Min_*_all.csv.gz')) if re.search(r'_20\d\d-(01|04|07|10)-01_20\d\d-(01|04|07|10)-01_', f) and not re.search('1Min_202[56]', f)]
R = []
for f in F:
    d = pd.read_csv(f); k = {c.lower(): c for c in d.columns}; t = pd.to_datetime(d.iloc[:, 0].astype(str).str[:19]); d = pd.DataFrame({'t': t, 'o': d[k['open']], 'c': d[k['close']]}); d = d[d.t < '2025-01-01']
    d['g'] = d.t.dt.strftime('%Y-%m-%d'); d['m'] = d.t.dt.strftime('%H:%M')
    for g, x in d.groupby('g'):
        x = x.set_index('m'); mz = g in MEZZE; fine = '12:59' if mz else '15:59'; a = x.loc['09:30':fine]
        if not len(a) or a.index[0] > '09:33': continue
        r = {'g': g, 'ap': a.o.iloc[0], 'ch': a.c.iloc[-1]}
        for n, h in (('0931', '09:31'), ('0935', '09:35'), ('0940', '09:40'), ('1000', '10:00')): z = x.loc[h:fine]; r[n] = z.o.iloc[0] / r['ap'] if len(z) else None
        for n, h in (('1545', '12:45' if mz else '15:45'), ('1550', '12:50' if mz else '15:50'), ('1555', '12:55' if mz else '15:55')): z = x.loc[h:fine]; r[n] = z.o.iloc[0] / r['ch'] if len(z) else None
        r['1605'] = None; R.append(r)
R = pd.DataFrame(R).drop_duplicates('g').set_index('g').sort_index(); R.to_csv(D + f'rev374/min_{s}.csv'); print(s, len(F), len(R), R.index[0], R.index[-1]); print(R[['0935', '1550']].describe().round(5).to_string())
