"""Prova 023: controllo a mano di un acquisto, una vendita e una notte, con i file grezzi, contro il motore."""
import random
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_023 import segnali, motore

sig = segnali.per_martedi()["A"]
r = random.Random(23)
casi = []
for g in sig.index:
    for c in motore.GRUPPO:
        v = sig.at[g, c[:3]] - sig.at[g, c[3:]]
        if v and not segnali.in_pausa(g):
            casi.append((g, c, int(np.sign(v))))
compra = r.choice([x for x in casi if x[2] > 0 and x[1].endswith("JPY")])
vende = r.choice([x for x in casi if x[2] < 0 and x[1].startswith("USD")])
notte = r.choice([x for x in casi if x[1].endswith("USD") and x[2] > 0 and x[1] != compra[1]])
MARG = {"MXN": 0.02}
tassi = pd.read_csv("forex/ricerca/tassi.csv", index_col=0, parse_dates=True)

for nome, (g, c, lato), giorno_notte in (("acquisto", compra, None), ("vendita", vende, None), ("notte", notte, notte[0] + pd.Timedelta(days=1))):
    grezzo = pd.read_parquet(f"forex/ricerca/dati/minuti/{c}_{g.year}.parquet")
    quando = pd.Timestamp(f"{g.date()} 08:00").tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    riga = grezzo[grezzo.index >= quando].iloc[0]
    reg = []
    res = motore.conto([c], sig[sig.index == g], solo_sola=True, fine=g + pd.Timedelta(days=1), registro=reg)
    ordine = [x for x in reg if x["lato"] != "notte"][0]
    d = float(spese.differenza(c, [quando])[0])
    print(f"--- {nome}: {c} {g.date()} lato {lato:+d}")
    print("ora UTC mano", quando, "motore", ordine["istante"], "| prezzo uguale", bool(np.isclose(riga["o"], ordine["prezzo"])))
    q_mano = lato * 10000 / (riga["o"] * ordine["cambio"])
    costo = (abs(q_mano) * riga["o"] * d * ordine["cambio"] if lato > 0 else 0) / 10000
    print("quantita uguale", bool(np.isclose(q_mano, ordine["quantita"])), "| differenza", round(d, 6), "pagata mano", round(costo, 6), "motore", round(-res["voci"]["differenza"].sum(), 6),
          "| scarto motore", round(-res["voci"]["scarto"].sum(), 6), "atteso", spese.scarto(c))
    if c[3:] != "USD":
        f = pd.read_parquet(f"forex/ricerca/dati/minuti/USD{c[3:]}_{g.year}.parquet")
        fine = pd.Timestamp(f"{(g - pd.Timedelta(days=1)).date()} 17:00").tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
        print("cambio del giorno prima uguale", bool(np.isclose(1 / f[f.index < fine]["c"].iloc[-1], ordine["cambio"])))
    n = [x for x in reg if x["lato"] == "notte"][0]
    gg = pd.Timestamp(n["istante"]).tz_localize("UTC").tz_convert("America/New_York")
    t = tassi[tassi.index < gg.tz_localize(None).normalize()].ffill().iloc[-1]
    notti = 3 if gg.dayofweek == (3 if c in ("USDCAD", "USDTRY") else 2) else 1
    m = max(MARG.get(c[:3], 0.0075), MARG.get(c[3:], 0.0075))
    mano = (lato * (t[c[:3]] - t[c[3:]]) / 100 - m) / 360 * notti
    print("notte alle 17:00 NY del", gg.date(), gg.strftime("%a %H:%M"), "| tassi", c[:3], round(t[c[:3]], 3), c[3:], round(t[c[3:]], 3), "notti", notti, "| mano", round(mano, 7), "motore", round(n["notte"], 7))
