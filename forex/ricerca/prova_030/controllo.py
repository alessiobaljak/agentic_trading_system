"""Controllo a mano di tre operazioni del gruppo a caso (seme 30): i conti rifatti dai file grezzi, senza le funzioni di calcolo."""
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import spese
from forex.ricerca.dati import calendario, giorni, in_dollari, minuti
from forex.ricerca.prova_030 import calcolo
from forex.ricerca.prova_030.segnale import GRUPPO, DATI, segnali

R = Path(__file__).parents[1]
rng = np.random.default_rng(30)
tutti = [(c, k) for c in GRUPPO for k in range(108)]
scelte = []
for nome, lato_voluto in (("A", 1), ("A", -1), ("C", None)):
    while True:
        c, k = tutti[rng.integers(len(tutti))]; r = segnali(c).iloc[k]
        lato = int(r.lato3 if nome == "C" else r.lato)
        if lato and (lato_voluto is None or lato == lato_voluto): break
    scelte.append((nome, c, r, lato))

for nome, c, r, lato in scelte:
    g_in, g_out = (r.t3 if nome == "C" else r.t), r.t
    print(f"\n== {nome} {c} {'compra' if lato > 0 else 'vende'} entrata {g_in.date()} uscita {g_out.date()}")
    ritorni = {}
    for v in (c[:3], c[3:]):
        x = pd.read_csv(DATI / f"indice_{v}.csv", index_col=0, parse_dates=True)["c"]
        a = x[x.index < g_in].iloc[-1:]; b = x[x.index < g_in.replace(day=1)].iloc[-1:]
        ritorni[v] = a.iloc[0] / b.iloc[0] - 1
        print(f"indice {v}: {b.index[0].date()} {b.iloc[0]:.2f} -> {a.index[0].date()} {a.iloc[0]:.2f} r={ritorni[v]:+.5f}")
    print(f"S = r({c[3:]}) - r({c[:3]}) = {ritorni[c[3:]] - ritorni[c[:3]]:+.5f}")
    d = pd.concat([pd.read_parquet(f) for f in sorted((R / "dati" / "minuti").glob(f"{c}_{g_out.year}*.parquet"))]).sort_index()
    te = pd.Timestamp(f"{g_in.date()} 08:00", tz="Europe/London"); tu = pd.Timestamp(f"{g_out.date()} 16:00", tz="Europe/London")
    a = d[d.index >= te.tz_convert("UTC").tz_localize(None)].iloc[0]; b = d[d.index >= tu.tz_convert("UTC").tz_localize(None)].iloc[0]
    for et, w, riga in (("entrata", te, a), ("uscita", tu, b)):
        u = riga.name.tz_localize("UTC")
        print(f"{et}: {u.strftime('%H:%M')} Greenwich, {u.tz_convert('Europe/London').strftime('%H:%M')} Londra, {u.tz_convert('America/New_York').strftime('%H:%M')} New York, apertura {riga.o:.5f}")
    compra = a.name if lato > 0 else b.name
    dif = float(spese.differenza(c, [compra])[0]); sc = spese.scarto(c)
    me, mu = calcolo.moltiplicatore(c, a.name), calcolo.moltiplicatore(c, b.name)
    if lato > 0: pe, pu = a.o * (1 + dif * me) * (1 + sc * me), b.o * (1 - sc * mu)
    else: pe, pu = a.o * (1 - sc * me), b.o * (1 + dif * mu) * (1 + sc * mu)
    q = c[3:]
    def val(g):
        if q == "USD": return 1.0
        s = in_dollari(q); return float(s[s.index < g].iloc[-1])
    rap = val(g_out) / val(g_in)
    netto = lato * (pu / pe - 1) * rap
    print(f"differenza {dif:.6f} all'ora in cui si compra, scarto {sc:.5f}, moltiplicatori {me} e {mu}, cambio in dollari {rap:.6f}")
    ta = pd.read_csv(R / "tassi.csv", index_col=0, parse_dates=True)
    notte = 0.0
    for g in pd.bdate_range(g_in, g_out)[:-1]:
        t = ta[ta.index < g].iloc[-1] / 100
        m = max(spese.MARGINE.get(c[:3], .0075), spese.MARGINE.get(c[3:], .0075))
        n = (3 if g.dayofweek == (3 if c in ("USDCAD", "USDTRY") else 2) else 1)
        v = (lato * (t[c[:3]] - t[c[3:]]) - m) / 360 * n; notte += v
        print(f"notte {g.date()}: tasso {c[:3]} {t[c[:3]]:.4f}, {c[3:]} {t[c[3:]]:.4f}, margine {m}, notti {n} -> {v:+.7f}")
    lordo = lato * (b.o / a.o - 1) * rap
    print(f"a mano: lordo {lordo:+.6f} spese {lordo - netto:.6f} notte {notte:+.7f} netto {netto + notte:+.6f}")
    fx = pd.Series(1.0, index=pd.bdate_range("2015-12-31", "2024-12-31")) if q == "USD" else in_dollari(q)
    op = calcolo.operazione(c, minuti(c), g_in, g_out, lato, fx, giorni(c)["c"])
    print(f"programma: lordo {op['lordo']:+.6f} spese {op['differenza'] + op['scarto']:.6f} notte {op['notte']:+.7f} netto {op['netto']:+.6f}")
    print("per giorno:", {str(k.date()): round(v, 6) for k, v in op["giorni"].items()})
