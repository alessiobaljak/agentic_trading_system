"""Controlli dei dati e controllo a mano di tre operazioni (seme 52), prima del calcolo intero. Stampa a schermo, non salva niente."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_052 import motore as m

t = m.segnali()
print("cambi fissati 2016-2024:", len(t), "| D mancante:", int(t.D.isna().sum()), "| s mancante:", int(t.s.isna().sum()))
print("segnali B per anno:", t[t.segno_v != 0].groupby(t[t.segno_v != 0].index.year).size().tolist())
print("segnali A per anno:", t[t.segno_s != 0].groupby(t[t.segno_s != 0].index.year).size().tolist())
rng = np.random.default_rng(52)
att = t[t.segno_s != 0]
scelte = []
# un acquisto di AUDUSD, una vendita di NZDUSD e una terza a caso
for coppia, segno in (("AUDUSD", -1), ("NZDUSD", 1), (m.GRUPPO[int(rng.integers(2))], None)):
    pool = att if segno is None else att[att.segno_s == segno]
    scelte.append((coppia, pool.index[int(rng.integers(len(pool)))]))
for coppia, g in scelte:
    d = dati.minuti(coppia)
    e, _ = m.operazioni(coppia, d, t.loc[[g]], "A")
    r = e.iloc[0]
    a = d.loc[g + pd.Timedelta("01:20:00"): g + pd.Timedelta("01:25:00")].iloc[0]
    u = d.loc[g + pd.Timedelta("08:30:00"):].iloc[0]
    ta = d.loc[g + pd.Timedelta("01:20:00"):].index[0]
    tu = d.loc[g + pd.Timedelta("08:30:00"):].index[0]
    lato = -1 if t.loc[g, "s"] > 0 else 1
    tc = ta if lato > 0 else tu
    diff = float(spese.differenza(coppia, [tc], m.forti([tc]))[0])
    sc = spese.scarto(coppia) * sum(3 if m.forti([x])[0] else 1 for x in (ta, tu))
    netto = lato * (u.o / a.o - 1) - diff - sc
    ny = lambda x: x.tz_localize("UTC").tz_convert(m.NY).strftime("%d %H:%M")
    lon = tu.tz_localize("UTC").tz_convert("Europe/London").strftime("%H:%M")
    print(f"{coppia} {g.date()} lato {lato:+d} | {ta} -> {tu} (NY {ny(ta)} -> {ny(tu)}, Londra uscita {lon})")
    print(f"  prezzi {a.o:.5f} {u.o:.5f} | diff {diff:.6f} scarto {sc:.6f} forti {m.forti([ta, tu]).tolist()} | notte {r.notte:.6f} | netto a mano {netto:.6f} motore {r.netto:.6f}")
g = pd.Timestamp("2019-03-13")
tas = spese.tassi().loc[g]
print("controllo notte AUDUSD mercoledì comprata:", round(float(spese.notte("AUDUSD", [g], 1)[0]), 8), "a mano:", round(float((tas.AUD - tas.USD - 0.0075) / 360 * 3), 8))
print("notte EURAUD venduta:", round(float(spese.notte("EURAUD", [g], -1)[0]), 8), "a mano:", round(float((-(tas.EUR - tas.AUD) - 0.0075) / 360 * 3), 8))
