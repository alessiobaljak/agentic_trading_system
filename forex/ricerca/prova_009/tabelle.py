"""Prova 009: stampa le tabelle dai file salvati (rilanciare dopo calcola.py; servono i file di passaggio)."""
import numpy as np
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.coppie import TUTTE, LEGATE
from forex.ricerca.prova_009.calcola import G28, G20, QUI, leggi, serie, giornaliere

GRUPPI = [("A28", "A", G28), ("B28", "B", G28), ("C", "C", ["GBPUSD"]), ("A20", "A", G20)]
righe, anni = [], {}
for nome, v, coppie in GRUPPI:
    o = leggi(v, coppie); s = giornaliere(v, coppie).mean(axis=1); r = esame.esame(s, [0.0]); n = len(coppie)
    anni[nome] = {a: 100 * x for a, x in r["per_anno"].items()}
    anni[nome + " lordo"] = {a: 100 * x for a, x in (o.groupby(o.giorno.dt.year).lordo.sum() / n).items()}
    anni[nome + " ops"] = o.groupby(o.giorno.dt.year).size().to_dict()
    ev = pd.concat([pd.Series(o.leva.values / n, index=o.entrata_utc), pd.Series(-o.leva.values / n, index=o.uscita_utc + pd.Timedelta(seconds=30))]).sort_index()
    top = s.sort_values(ascending=False)
    righe.append(dict(g=nome, ops=len(o), ops_anno=len(o) / 9, rend=100 * r["rendimento_annuo"], disc=100 * r["discesa_max"], sharpe=r["sharpe"], t=r["t_robusto"],
        totale=100 * s.sum(), lordo=100 * o.lordo.sum() / n, differenza=100 * o.differenza.sum() / n, scarto=100 * o.scarto.sum() / n,
        int_pag=100 * o.interessi.clip(upper=0).sum() / n, int_inc=100 * o.interessi.clip(lower=0).sum() / n,
        lordo_op=1e4 * o.lordo.mean(), netto_op=1e4 * o.netto.mean(), lordo_R=o.lordo_R.mean(), netto_R=o.netto_R.mean(),
        vinte=100 * (o.netto > 0).mean(), stop_min_entrata=100 * (o.entrata_utc == o.uscita_utc).mean(), notti=int(o.notte.sum()),
        leva_media=o.leva.mean(), al_tetto=100 * (o.leva >= 3.999).mean(), leva_max_insieme=ev.cumsum().max(),
        acquisti=100 * o[o.lato > 0].netto.sum() / n, vendite=100 * o[o.lato < 0].netto.sum() / n,
        d0710=100 * s.get(pd.Timestamp("2016-10-07"), 0), d0301=100 * s.get(pd.Timestamp("2019-01-03"), 0), d0508=100 * s.get(pd.Timestamp("2024-08-05"), 0),
        ref=100 * s.loc["2016-06-23":"2016-06-24"].sum(), primi10=100 * top.head(10).sum(), senza10=100 * (s.sum() - top.head(10).sum())))
    val = {}
    for c in coppie:
        x = 100 * o[o.coppia == c].netto.sum() / n
        for k in (c[:3], c[3:]): val[k] = val.get(k, 0) + x
    print(nome, "per valuta (somma % del conto):", {k: round(v, 2) for k, v in sorted(val.items(), key=lambda z: z[1])})
for nome, coppie in (("A28", G28), ("B28", G28), ("C", ["GBPUSD"]), ("A20", G20)):
    v = nome[0]
    s = giornaliere(v + "_doppia", coppie).mean(axis=1) if not (nome == "A20") else giornaliere("A_doppia", coppie).mean(axis=1)
    r = esame.esame(s, [0.0]); print(nome, "differenza doppia: rend %.2f disc %.1f sharpe %.2f anni neg %d" % (100 * r["rendimento_annuo"], 100 * r["discesa_max"], r["sharpe"], len(r["anni_in_perdita"])))
for nome, coppie in (("A28", G28), ("A20", G20)):
    r = esame.esame(giornaliere("A_banche", coppie).mean(axis=1), [0.0]); print(nome, "spesa per 3 anche alle banche centrali: rend %.2f sharpe %.2f" % (100 * r["rendimento_annuo"], r["sharpe"]))
d = pd.DataFrame(righe).set_index("g").T
print(d.to_string(float_format=lambda x: f"{x:.3f}"))
print(pd.DataFrame(anni).T.to_string(float_format=lambda x: f"{x:.2f}"))
