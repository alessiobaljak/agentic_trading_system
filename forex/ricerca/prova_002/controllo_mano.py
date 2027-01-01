"""Rifà tre operazioni di A a mano (lettura diretta dei file, senza le funzioni di prova.py) e le confronta. Dettaglio con i prezzi in dati/p002/."""
import random
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca.prova_002 import prova as P

R = Path(__file__).parents[1]; NY = "America/New_York"
tab = pd.read_csv(R / "differenze.csv"); tas = pd.read_csv(R / "tassi.csv", index_col=0, parse_dates=True) / 100

def grezzo(c, a):
    m = pd.concat([pd.read_parquet(R / "dati" / "minuti" / f"{c}_{x}.parquet") for x in (a - 1, a, a + 1) if 2016 <= x <= 2024]).sort_index()
    m.index = m.index.tz_localize("UTC").tz_convert(NY); return m

def diff(c, t):
    g = tab[(tab.coppia == c) & (tab.giorno == t.dayofweek) & (tab.ora == t.hour)].set_index("anno")["media"]
    return max(g.get(t.year, np.nan), g.median()) + 0.0001 if t.year in g.index else g.median() + 0.0001

def fine_giorno(m, d):
    return m[(m.index < d.tz_localize(NY) + pd.Timedelta(hours=17)) & (m.index >= d.tz_localize(NY) - pd.Timedelta(hours=7))]["c"].iloc[-1]

def fx(c, d, mm):
    q = c[3:]; par = q + "USD" if q in ("NZD", "GBP") else "USD" + q
    v = fine_giorno(mm.setdefault(par, grezzo(par, d.year)), d); return v if q in ("NZD", "GBP") else 1 / v

tutte = [o for c in P.COPPIE for o in P.operazioni(c, "A")[0] if o["out_t"] is not None]
scelte = random.Random(2).sample(tutte, 3); testo = []; breve = []
for o in scelte:
    c, L = o["coppia"], o["lato"]; ti = o["in_t"].tz_localize("UTC").tz_convert(NY); tu = o["out_t"].tz_localize("UTC").tz_convert(NY)
    m = grezzo(c, ti.year); d0 = ti.tz_localize(None).normalize()
    ps, d = [], d0
    while len(ps) < 21 and d >= pd.Timestamp("2016-01-01"):
        if d in P.CAL:
            x = m[(m.index >= d.tz_localize(NY) + pd.Timedelta("10:50:00")) & (m.index < d.tz_localize(NY) + pd.Timedelta("11:00:00"))]["c"]
            if len(x): ps.append(x.iloc[-1])
        d -= pd.Timedelta(days=1)
    z = (ps[0] - np.mean(ps[1:21])) / np.std(ps[1:21], ddof=1)
    e = m[m.index >= d0.tz_localize(NY) + pd.Timedelta("11:01:00")]["o"].iloc[0]
    x = m[m.index >= tu.normalize() + pd.Timedelta("11:01:00")]["o"].iloc[0]
    mm = {}; d1 = tu.tz_localize(None).normalize(); f0 = fx(c, d0, mm); f1 = fx(c, d1, mm)
    lordo = L * (x / e - 1) * f1 / f0
    di, du = diff(c, ti), diff(c, tu); valx = (x / e) * f1 / f0; s = 0.00002
    spesa = di / 2 + s + valx * (du / 2 + s)
    interessi, righe = 0.0, []
    for g in pd.bdate_range(d0, d1 - pd.Timedelta(days=1)):
        prima = tas[tas.index < g].iloc[-1]
        tasso = (L * (prima[c[:3]] - prima[c[3:]]) - 0.0075) / 360 * (3 if g.dayofweek == 2 else 1)
        val = fine_giorno(m, g) / e * fx(c, g, mm) / f0; interessi += tasso * val
        righe.append(f"  notte {g.date()} {g.day_name()}: {c[:3]} {prima[c[:3]]:.4%} {c[3:]} {prima[c[3:]]:.4%} -> {tasso:+.6%} x valore {val:.4f}")
    netto = lordo - spesa + interessi
    q = dict(o); q["i"] = int(P.CAL.searchsorted(d0)); P.conto([q])
    testo.append(f"{c} lato {L:+d} | segnale z={z:.3f} | entrata {ti} a {e} | uscita {tu} a {x} ({o['motivo']})\n  dollari per {c[3:]}: {f0:.5f} -> {f1:.5f}; differenza entrata {di:.6%}, uscita {du:.6%}; scarto {s:.3%} per ordine\n" + "\n".join(righe) + f"\n  lordo {lordo:+.6%} spese {spesa:.6%} interessi {interessi:+.6%} netto {netto:+.6%} | programma netto {q['netto']:+.6%}\n")
    breve.append(f"| {c} | {'comprata' if L > 0 else 'venduta'} | {ti:%Y-%m-%d %H:%M} | {tu:%Y-%m-%d %H:%M} ({o['motivo']}) | {z:.2f} | {x / e - 1:+.4%} | {lordo:+.4%} | {di:.4%} + {du:.4%} | {s:.3%} x 2 | {len(righe)} / {interessi:+.4%} | {netto:+.4%} | {q['netto']:+.4%} |")
(R / "dati" / "p002" / "controllo_a_mano.txt").write_text("\n".join(testo))
(Path(__file__).parent / "controllo_mano.md").write_text("\n".join(breve) + "\n")
print("\n".join(breve))
