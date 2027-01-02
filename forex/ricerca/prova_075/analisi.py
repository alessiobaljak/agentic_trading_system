"""Confronto con il controllo a mano, controlli di coerenza, tabelle, perdita peggiore dentro il giorno. Scrive analisi.json."""
import json
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import dati, esame as es
from forex.ricerca.prova_075 import motore as mo
from forex.ricerca.prova_075 import segnali as sg

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_075")
out = {}
mano = pd.read_csv(QUI / "controllo_mano.csv", parse_dates=["entrata_utc", "uscita_utc"])
ops = pd.read_csv(QUI / "operazioni_A.csv.gz", parse_dates=["entrata_utc", "uscita_utc"])
conf = []
for _, m in mano.iterrows():
    o = ops[(ops.coppia == m.coppia) & (ops.entrata_utc == m.entrata_utc)].iloc[0]
    conf.append({"coppia": m.coppia, "uscita_uguale": bool(o.uscita_utc == m.uscita_utc), "lato_uguale": bool(o.lato == m.lato),
                 "scarto_lordo": float(o.lordo - m.lordo), "scarto_spese": float(o.differenza + o.scarto - m.spese),
                 "scarto_interessi": float(o.tassi + o.margine - m.interessi_e_margine), "scarto_netto": float(o.netto - m.netto)})
out["confronto_mano"] = conf

for v in ("A", "B", "C", "A_altre20"):
    s = pd.read_csv(sg.FUORI / f"componenti_{v}.csv", index_col=0, parse_dates=True)
    x = s["netto"]
    o = pd.read_csv(QUI / f"operazioni_{v}.csv.gz", parse_dates=["entrata_utc", "uscita_utc"])
    somma = s.groupby(s.index.year).sum()
    comp = (1 + x).groupby(x.index.year).prod() - 1
    lordo = s["lordo"]
    e_lordo = es.esame(lordo, [es.sharpe(lordo)])
    g = pd.read_csv(sg.FUORI / f"gruppo_coppie_{v}.csv.gz", index_col=0, parse_dates=True)
    tot = g.sum()
    val = {q: float(tot[[c for c in tot.index if q in (c[:3], c[3:])]].sum()) for q in sorted({c[:3] for c in tot.index} | {c[3:] for c in tot.index})}
    giorni = {}
    for d in ("2016-10-07", "2019-01-03", "2024-08-05"):
        giorni[d] = float(x.get(pd.Timestamp(d), 0.0))
    peggiori = x.nsmallest(3)
    out[v] = {"per_anno": {int(a): float(c) for a, c in comp.items()}, "componenti_anno": {k: float(s[k].sum() / 9) for k in s.columns},
              "componenti_per_anno": {int(a): {k: float(r[k]) for k in s.columns} for a, r in somma.iterrows()},
              "lordo_composto": e_lordo["rendimento_annuo"], "lordo_sharpe": e_lordo["sharpe"], "lordo_anni_in_perdita": e_lordo["anni_in_perdita"],
              "ops": len(o), "ops_anno": len(o) / 9, "lordo_op": float(o.lordo.mean()), "spese_op": float((o.differenza + o.scarto).mean()),
              "tassi_op": float(o.tassi.mean()), "margine_op": float(o.margine.mean()), "netto_op": float(o.netto.mean()),
              "netto_mediano": float(o.netto.median()), "in_guadagno_pct": float(100 * (o.netto > 0).mean()), "lordo_in_guadagno_pct": float(100 * (o.lordo > 0).mean()),
              "compre_lordo": float(o[o.lato > 0].lordo.mean()), "vendite_lordo": float(o[o.lato < 0].lordo.mean()),
              "notti_pagate_op": int((o.tassi + o.margine < 0).sum()), "valute": val, "netto_somma": float(tot.sum()), "giorni": giorni,
              "peggiori": {str(k.date()): float(a) for k, a in peggiori.items()}, "fine_chiuse": int(o.chiusa_a_fine_2024.sum())}
    out[v]["coerenza_serie_coppie"] = float((g.sum(axis=1) - x).abs().max())

# interessi incassati e pagati, giorno per giorno e posizione per posizione: dai totali delle operazioni
for v in ("A", "B", "C", "A_altre20"):
    o = pd.read_csv(QUI / f"operazioni_{v}.csv.gz")
    t = o.tassi + o.margine
    peso = {"A": 3 / 28, "B": 0.75, "C": 3 / 28, "A_altre20": 3 / 20}[v]
    out[v]["interessi_incassati_anno"] = float(t[t > 0].sum() * peso / 9)
    out[v]["interessi_pagati_anno"] = float(t[t < 0].sum() * peso / 9)

# perdita peggiore dentro il giorno, minuto per minuto (chiusure dei minuti; cambio in dollari della sera prima)
stati = pickle.load(open(sg.FUORI / "stati.pkl", "rb"))
d = mo.Dati()
NY = "America/New_York"
tot = {v: np.zeros((len(mo.GIORNI), 1440)) for v in "ABC"}
G = mo.GIORNI.as_unit("ns").asi8
for c in sg.GRUPPO:
    m = dati.minuti(c, range(2016, 2025))["c"]
    ny = (m.index.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7))
    giorno = ny.normalize()
    i = mo.GIORNI.get_indexer(giorno)
    k = np.asarray(ny.hour * 60 + ny.minute)
    M = np.full((len(mo.GIORNI), 1440), np.nan)
    M[i[i >= 0], k[i >= 0]] = m.to_numpy()[i >= 0]
    chiusura = np.concatenate([[np.nan], d.c17[c][:-1]])
    pieno = pd.DataFrame(np.concatenate([chiusura[:, None], M], axis=1)).ffill(axis=1).to_numpy()[:, 1:]
    del M
    u = np.concatenate([[d.u17[c[3:]][0]], d.u17[c[3:]][:-1]])
    for v in "ABC":
        for (gi, cc, prima, eseguita, dopo, E) in stati[v]:
            if cc != c:
                continue
            riga = np.zeros(1440)
            base = 0.0
            if prima is not None:
                n, peff, prec = prima
                riga = n * (pieno[gi] - peff) * u[gi] - prec
                base = prec
            if eseguita is not None:
                ns, realizzato = eseguita
                t = pd.Timestamp(ns).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
                q = t.hour * 60 + t.minute
                nuovo = 0.0 if dopo is None else dopo[0] * (pieno[gi, q:] - dopo[1]) * u[gi]
                riga[q:] = (realizzato - base if prima is not None else 0.0) + nuovo
            tot[v][gi] += np.nan_to_num(riga) / E
    del pieno
for v in "ABC":
    i, k = np.unravel_index(np.argmin(tot[v]), tot[v].shape)
    out[v]["peggiore_dentro_il_giorno"] = float(tot[v][i, k])
    out[v]["giorno_peggiore_dentro"] = str(mo.GIORNI[i].date())
(QUI / "analisi.json").write_text(json.dumps(out, indent=1))
print("fatto")
