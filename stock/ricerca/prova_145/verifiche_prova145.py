"""Verifiche sul dato GEX e sui conti. Prima: scarica_copie, scarica_archivi, controlla_copie, scarica, prova.
Lancio: python3 -W ignore -m stock.ricerca.prova_145.verifiche_prova145"""
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_145 import prova as p

QUI = Path(__file__).resolve().parent
t = pd.read_csv(QUI / "confronto_copie.csv")
oggi = pd.read_csv(QUI.parent / "prova_116" / "dati" / "DIX_raw.csv", parse_dates=["date"]).set_index("date")
segni = t.path.str.endswith("data/DIX.csv") & t.repo.str.startswith("Segoy1")

d = p.giorni()
c = p.contanti_giornalieri(d.index)
q = p.quote(d)
x = {v: p.rendimenti(d, q[v], c, v == "V5") for v in q}
salvati = pd.read_csv(QUI / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
minuti = p._ny(QUI / "dati" / "spy_minuti_raw.csv.gz")


def a_mano(giorno):
    """Un giorno rifatto dai file: conto da 100 $ che cambia quota all'apertura delle 15:30 e torna al 100% in asta."""
    r = d.loc[giorno]
    o = float(minuti.Open[pd.Timestamp(f"{giorno.date()} 15:30", tz="America/New_York")])
    valore = 100 * (1 + r.r_cc) * o / r.chiusura                 # conto alle 15:30
    quota = q["V1"][giorno]
    costo = valore * p.COSTO * abs(quota - 1)
    az = quota * valore / o
    cassa = valore - az * o - costo
    finale = cassa + az * r.chiusura
    costo_sec = p.SEC * (max(1 - quota, 0) * valore + max(quota - 1, 0) * valore * r.chiusura / o)
    return (finale - costo_sec) / 100 - 1


campione = [q["V1"][q["V1"] == 2].index[10], q["V1"][q["V1"] == 0].index[10], pd.Timestamp("2020-03-13")]
corto = d.loc[:"2020-12-31"]
neutro = p.rendimenti(d, pd.Series(1.0, index=d.index), c, False)
# soglia del 20% rifatta a mano su un giorno: solo valori di GEX fino a t-1
g = campione[0]
storia = oggi.gex[oggi.index < g].iloc[-252:]

prove = {
    "21 copie confrontate": len(t) == 21,
    "copie (tolta quella senza segno): nessun valore GEX cambiato": int(t[~segni]["gex_diversi_oltre_1e-6"].sum()) == 0,
    "copie (tolta quella senza segno): nessun giorno di segnale V1 diverso": int(t[~segni]["segnale_V1_diversi"].sum()) == 0,
    "la copia diversa: tanti valori diversi quanti segni diversi": bool((t[segni]["gex_diversi_oltre_1e-6"] == t[segni].segno_diverso).all()),
    "nessuna copia anteriore al dicembre 2020 (2016-2020 NON dimostrato)": not (t.ultima < "2020-12-01").any(),
    "giorni mancanti meno di 20": int(d.mancante.sum()) < 20,
    "nessun giorno oltre il 31/12/2024": salvati.index.max() <= pd.Timestamp("2024-12-31"),
    "quota sempre 1: identica allo SPY": bool(np.allclose(neutro, d.r_cc)),
    "tre giorni rifatti a mano (conto, azioni, cassa)": all(abs(a_mano(k) - x["V1"][k]) < 2e-6 for k in campione),
    "soglia e segnale usano solo la GEX fino a t-1": bool(np.isclose(np.quantile(storia, 0.2), d.q20_prec[g]) and d.gex_prec[g] == storia.iloc[-1]),
    "tagliando il futuro le quote del passato non cambiano": bool((p.quote(corto)["V1"] == q["V1"].loc[:"2020-12-31"]).all()),
    "quote fra 0 e 2 (V5 fra -1 e 1)": all(q[v].between(-1, 1).all() if v == "V5" else q[v].between(0, 2).all() for v in q),
    "serie salvate uguali a quelle rifatte": all(np.allclose(salvati[v], x[v], atol=1e-8) for v in x),
    "rendimenti contanti presenti": float(c.loc["2023"].sum()) > 0.04,
}
for nome, ok in prove.items():
    print("OK " if ok else "NO ", nome)
svil = oggi.loc["2016":"2024"]
prima = int((svil.index <= t.ultima.min()).sum())
print(f"giorni di sviluppo 2016-2024: {len(svil)}; fino alla prima copia: {prima} ({prima / len(svil):.0%})")
raise SystemExit(0 if all(prove.values()) else 1)
