"""Prova 62, solo informazione: ampiezza (mai il verso) dei 15 minuti dopo l'ora ufficiale, contro la stessa ora nei 5 giorni prima e dopo."""
import json
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, '/home/user/agentic_trading_system')
from forex.ricerca import dati

CH = json.load(open('/home/user/agentic_trading_system/forex/ricerca/dati/p062/enti/ch6.json'))['data']
ORE = {x['bfs']['embargo'][:10]: x['bfs']['embargo'] for x in CH if x['bfs'].get('embargo')}
LISTA = [(cp, g, f, o) for cp, f, o, giorni in (
    ('USDCAD', 'America/New_York', '08:30', '2018-11-23 2019-12-18 2020-10-21 2016-03-18 2017-06-23 2020-07-22 2023-12-19 2021-07-28 2017-11-17'),
    ('EURUSD', 'Europe/Berlin', '11:00', '2017-04-28 2020-04-30 2021-02-03 2019-06-28'),
    ('GBPUSD', 'Europe/London', '09:30', '2016-04-12 2018-04-18'),
    ('USDCHF', 'UTC', '', '2022-10-03 2018-02-12 2022-02-11 2024-02-13 2019-12-03')) for g in giorni.split()]

for cp in ('USDCAD', 'EURUSD', 'GBPUSD', 'USDCHF'):
    m = dati.minuti(cp)
    out = []
    for c, g, fuso, ora in LISTA:
        if c != cp:
            continue
        if c == 'USDCHF':
            t0 = pd.Timestamp(ORE[g]).tz_convert('Europe/Zurich')
            fuso, ora = 'Europe/Zurich', t0.strftime('%H:%M')
        amp = {}
        for k in range(-5, 6):
            d = pd.Timestamp(g) + pd.offsets.BDay(k)
            a = pd.Timestamp(f'{d.date()} {ora}').tz_localize(fuso).tz_convert('UTC').tz_localize(None)
            x = m.loc[a:a + pd.Timedelta(minutes=14)]
            if len(x) >= 10:
                amp[k] = x.h.max() / x.l.min() - 1
        vicini = [v for k, v in amp.items() if k]
        out.append((g, ora, round(float(amp.get(0, np.nan) / np.median(vicini)), 2)))
    print(cp, out)
