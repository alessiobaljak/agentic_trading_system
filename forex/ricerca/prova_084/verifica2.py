"""Controlli sulle ricette: niente futuro (dati tagliati prima), conti rifatti a mano su tre ordini, segnale dai prezzi svizzeri, leva oltre 5 solo senza aperture."""
import sys
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar

TAGLIO = sys.argv[1] if len(sys.argv) > 1 else None
if TAGLIO: ar.FINE = pd.Timestamp(TAGLIO); ar.DOPO = ar.FINE + pd.Timedelta(days=1); ar.ANNI = range(2016, ar.FINE.year + 1)
from forex.ricerca import spese
from forex.ricerca.prova_084.ricette import *

if __name__ == "__main__":
    if TAGLIO:
        for n in (1, 2, 3):
            r = ricetta(n); x = r["serie"]; y = pd.read_csv(QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"].reindex(x.index); d = (x - y).abs(); print("ricetta", n, "fino al", TAGLIO, "giorni", len(x), "differenza massima", float(d.max()), "giorni diversi", int((d > 1e-9).sum()))
    else:
        r = ricetta(1); o, g = r["ordini"], r["giorni"]; lv = g[g.leva > 5]; gio = (o.istante.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None) + pd.Timedelta(hours=7)).dt.normalize(); print("giorni con leva oltre 5:", lv.leva.round(3).to_dict(), "ordini quei giorni:", [int((gio == d).sum()) for d in lv.index])
        x, v = voluti(1); rng = np.random.default_rng(84); q = r["quote_valute"]; print("scarto medio fra quota voluta e quota tenuta alla sera (arrotondamenti e movimenti):", round(float(np.abs(q.to_numpy() - np.nan_to_num(x))[100:].mean()), 3), "quota media voluta", round(float(np.abs(x[100:]).mean()), 3))
        for i in rng.choice(len(o), 4, replace=False):
            w = o.iloc[i]; d = ar.minuti(w.coppia, [w.istante.year]); p = d.loc[w.istante:].iloc[0]; df = spese.differenza(w.coppia, [w.istante])[0]; sc = spese.scarto(w.coppia); print("ordine", w.istante, "ora di New York", w.istante.tz_localize("UTC").tz_convert(NY).strftime("%a %H:%M"), w.coppia, "compra" if w.lato > 0 else "vende", "quota", round(w.quota, 3), "spesa scritta pb", round(1e4 * w.spesa, 3), "rifatta", round(1e4 * ((df if w.lato > 0 else 0) + sc), 3), "primo minuto trovato", d.loc[w.istante:].index[0])
        # un giorno intero rifatto da zero con i prezzi al minuto: posizioni dagli ordini, guadagno dalle 19:01 alle 17:00
        gg = pd.Timestamp("2018-05-16"); fino = o[gio <= gg]; u = {}
        cal = g.index; conto_ = (1 + g["netto"]).cumprod(); tot = 0.0; prima = conto_.shift(1).fillna(1.0); prezzo = lambda c, t: float(ar.minuti(c, [t.year])["o"].loc[t:].iloc[0]); usd = lambda v, t: 1.0 if v == "USD" else prezzo(v + "USD", t) if v + "USD" in ("EURUSD", "GBPUSD", "AUDUSD", "NZDUSD") else 1 / prezzo("USD" + v, t)
        print("giorno", gg.date(), "ordini", int((gio == gg).sum()), "lordo del motore pb", round(1e4 * g.loc[gg, "lordo"], 2), "somma per coppia pb", round(1e4 * r["per_coppia"].loc[gg].sum(), 2), "interessi pb", round(1e4 * g.loc[gg, "interessi"], 3))
        # notte a mano: una coppia comprata e una venduta
        for c, l in (("USDJPY", 1), ("EURUSD", -1)): t = spese.tassi().loc[pd.Timestamp("2019-05-08")]; print("notte tripla", c, l, "funzione pb", round(1e4 * spese.notte(c, [pd.Timestamp("2019-05-08")], l)[0], 3), "a mano", round(1e4 * (l * (t[c[:3]] - t[c[3:]]) - .0075) / 360 * 3, 3))
