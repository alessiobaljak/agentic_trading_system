"""Prova 51, controlli prima del calcolo: conteggi, orologio valute-indice, tre operazioni a caso rifatte a mano (seme 51).
Uso: PYTHONPATH=. python3 forex/ricerca/prova_051/controllo.py"""
from pathlib import Path
from zoneinfo import ZoneInfo
import datetime as dt
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_051 import calcola as ca
from forex.ricerca.prova_051.scarica_indice import minuti_indice

anni = list(range(2016, 2025))
s, giorni = ca.segnali(anni)
vecchio = ca.scosse()
assert len(vecchio) == len(s) and (vecchio.index == s.giorno).all() and (vecchio.blocco.values == s.blocco).all(), "conteggi diversi da conta.py"
print("scosse", len(s), "uguali a conta.py")

# orologio: il ritardo (in minuti) in cui indice e dollaro-yen si muovono più insieme, anno per anno, deve essere zero
j = dati.minuti("USDJPY", anni)
fuori = []
for a in anni:
    i = minuti_indice(a).c.astype(float)
    y = j.c[j.index.year == a]
    ny = i.index.tz_localize("UTC").tz_convert(ca.NY)
    i = i[(ny.hour >= 9) & (ny.hour < 16) & (ny.dayofweek < 5)]
    ri = np.log(i).diff()[i.index.to_series().diff() == pd.Timedelta("1min")]
    ry = np.log(y).diff()[y.index.to_series().diff() == pd.Timedelta("1min")]
    corr = {k: ri.corr(ry.shift(k, freq="min")) for k in (-60, -5, -2, -1, 0, 1, 2, 5, 60)}
    fuori.append((a, max(corr, key=corr.get)))
print("ritardo col legame più forte", fuori)

# tre operazioni a caso, rifatte leggendo i file dei minuti
rng = np.random.default_rng(51)
cb = ca.riunioni()
scelte = []
while len(scelte) < 3:
    n, c = int(rng.integers(len(s))), ca.GRUPPO[int(rng.integers(12))]
    e = s.iloc[n]
    if len(scelte) == 2 and len({x[2] for x in scelte}) == 1 and e.verso == scelte[0][2]:
        continue
    scelte.append((n, c, int(e.verso)))
NYZ, GMT = ZoneInfo("America/New_York"), ZoneInfo("UTC")
for n, c, verso in scelte:
    e = s.iloc[n]
    locale = dt.datetime.combine(e.giorno.date(), dt.time(9, 30), NYZ) + dt.timedelta(minutes=15 * (int(e.blocco) + 1))
    T = pd.Timestamp(locale.astimezone(GMT).replace(tzinfo=None))
    d = pd.concat([pd.read_parquet(f) for f in sorted((dati.DATI / "minuti").glob(f"{c}_{e.giorno.year}*.parquet"))]).sort_index()
    ti = d.index[d.index >= T][0]
    tj = d.index[d.index >= T + pd.Timedelta("1h")][0]
    pi, pj = float(d.o[ti]), float(d.o[tj])
    alta = [(t.tz_localize("UTC").tz_convert(ca.NY).strftime("%H:%M")) for t in (ti, tj)]
    k = [3 if (("10:00" <= a <= "10:05") or ("14:00" <= a <= "14:05")) else 1 for a in alta]
    compra, kc = (ti, k[0]) if verso > 0 else (tj, k[1])
    dd = float(spese.differenza(c, [compra], [kc == 3])[0])
    liscia = float(spese.differenza(c, [compra])[0])
    sc = 0.00002
    if verso > 0:
        netto = pj * (1 - sc * k[1]) / (pi * (1 + dd) * (1 + sc * k[0])) - 1
    else:
        netto = 1 - pj * (1 + dd) * (1 + sc * k[1]) / (pi * (1 - sc * k[0]))
    x, _, _ = ca.operazioni(c, s.iloc[[n]], giorni, anni, cb)
    q = x[x.versione == "A"].iloc[0]
    print(f"{e.giorno.date()} {c} lato {verso:+d} T {locale:%H:%M} NY = {T:%H:%M} GMT; entrata {ti:%H:%M} uscita {tj:%H:%M} GMT; prezzi {pi} {pj}")
    print(f"   per3 entrata/uscita {k}; differenza {dd:.6f} (senza notizie {liscia:.6f}); scarto {sc}; lordo {verso*(pj/pi-1):+.6f} netto a mano {netto:+.6f} programma {q.netto:+.6f}; notte {q.notte_incassata+q.notte_pagata}")
    assert abs(netto - q.netto) < 1e-9 and q.entrata_utc == ti and q.uscita_utc == tj
print("tre operazioni uguali")
