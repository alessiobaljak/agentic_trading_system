"""Revisione 028/029: quanto pesano eventi, anni, valute; tutti gli anni in fila; fino a quale spesa reggono le tre condizioni; perdita peggiore con massimi e minimi."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import math, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from forex.revisioni.repro.p028_conti import R, T, COPPIE, mio, grezzi, utc
from forex.revisioni.repro.p028_esami import cal, netti, t_nw, serie_evento, media16
N = {n: pd.read_parquet(T / f"netti_{a}.parquet") for n, a in (("2000-2012", 2000), ("2013-2015", 2013), ("2016-2024", 2016))}
E = {n: (m.groupby("data").netto.sum() / 3) for n, m in N.items()}; tutto = pd.concat(E.values()); E["2014-2024 (dopo lo studio)"] = tutto[tutto.index.year >= 2014]; E["2000-2024"] = tutto; E["2000-2024 senza 2008-2009"] = tutto[~tutto.index.year.isin([2008, 2009])]; E["2009-06 in poi"] = tutto[tutto.index >= "2009-06-01"]
for n, e in E.items():
    a, b = e.index[0].year, e.index[-1].year; s = serie_evento(e, cal(a, b)); s = s[~s.index.year.isin([2008, 2009])] if "senza" in n else s; c = (1 + s).cumprod(); an = (1 + s).groupby(s.index.year).prod() - 1; o = e.sort_values(ascending=False); k = an.size
    rng = np.random.default_rng(3); boot = np.array([rng.choice(e.to_numpy(), len(e)).sum() for _ in range(20000)])
    print(f"{n}: eventi {len(e)}, somma {e.sum()*100:.1f}%, annuo {100*(c.iloc[-1]**(1/k)-1):.2f}%, t {t_nw(s)[0]:.2f}, discesa {100*(c/c.cummax().clip(lower=1)-1).min():.1f}%, anni in perdita {(an<=0).sum()} su {k}; migliori 3/5/10 {o.head(3).sum()*100:.1f}/{o.head(5).sum()*100:.1f}/{o.head(10).sum()*100:.1f}; peggiori 5 {o.tail(5).sum()*100:.1f}; senza i 5 migliori {(e.sum()-o.head(5).sum())*100:.1f}; senza 5 e 5 {(e.sum()-o.head(5).sum()-o.tail(5).sum())*100:.1f}; mediana evento {e.median()*100:.3f}%, in guadagno {100*(e>0).mean():.0f}/100; somma sotto zero ricampionando {100*(boot<=0).mean():.1f}/100")
    if len(e) < 110: print("     migliori", {str(d.date()): round(v * 100, 2) for d, v in o.head(5).items()}, "peggiori", {str(d.date()): round(v * 100, 2) for d, v in o.tail(5).items()})
    m3 = s.groupby(s.index.to_period("M")).sum().sort_values(ascending=False).head(3); print("     tre mesi migliori", round(m3.sum() * 100, 1))
# togliendo un anno alla volta
for n in ("2000-2012", "2013-2015", "2016-2024"):
    e = E[n]; y = e.groupby(e.index.year).sum(); print(n, "peso di ogni anno sul guadagno (punti %)", (y * 100).round(1).to_dict())
# una coppia in meno
for n in ("2000-2012", "2016-2024"):
    m = N[n]; r = {}
    for c in COPPIE: k = m[m.coppia != c]; e = k.groupby("data").netto.sum() * 3 / 8; a = (1 + e).groupby(e.index.year).prod() - 1; r[c] = (round(e.sum() * 100, 1), int((a <= 0).sum()))
    print(n, "senza una coppia, quote a 3 volte sulle altre (somma, anni in perdita):", r)
# fino a quale spesa
print("029, volte la misura -> somma, anni in perdita"); x = N["2000-2012"]
for v in (1, 2, 2.5, 3, 3.5, 4, 5, 6, 7):
    e = pd.Series(netti(x, "029", v), index=x.index).groupby(x.data).sum() / 3; a = (1 + e).groupby(e.index.year).prod() - 1; print("  ", v, round(e.sum() * 100, 1), [int(y) for y in a.index if a[y] <= 0])
x = N["2016-2024"]
for v in (1, 2, 3, 4, 5): e = pd.Series(netti(x, "028", v), index=x.index).groupby(x.data).sum() / 3; a = (1 + e).groupby(e.index.year).prod() - 1; print("  028", v, round(e.sum() * 100, 1), [int(y) for y in a.index if a[y] <= 0])
# perdita peggiore con il massimo e il minimo di ogni minuto, tutte le coppie insieme
pegg = []
P = {c: grezzi(c) for c in COPPIE}
for n, m in N.items():
    for d, g in m.groupby("data"):
        v = []
        for r in g.itertuples():
            z = P[r.coppia].loc[r.t1:r.t2]; p = z.o.iloc[0]; v.append(((z.l / p - 1) if r.lato == 1 else -(z.h / p - 1)).rename(r.coppia))
        w = pd.concat(v, axis=1).ffill().fillna(0).sum(axis=1) / 3; pegg.append((w.min(), d, n))
for n in N: print(n, "perdita peggiore dall'entrata, minuto per minuto sugli estremi:", [(str(d.date()), round(v * 100, 1)) for v, d, k in sorted(pegg) if k == n][:3])
# tutti i giorni, non solo eventi: la stessa posizione di 24 ore nel giorno peggiore
o = pd.read_parquet(T / "altri_giorni.parquet"); z = o.groupby("data").lordo.sum() / 3; print("giorno peggiore fra tutti gli altri, stesse ore:", [(str(d.date()), round(v * 100, 1)) for d, v in z.sort_values().head(3).items()])
