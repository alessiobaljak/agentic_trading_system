"""Prova 154: controlli dei dati (nessun rendimento di strategia).

    python3 -W ignore -m stock.ricerca.prova_154.verifica_dati
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_154.scarica import DATI, FONDI, YAHOO

QUI = Path(__file__).resolve().parent


def main() -> None:
    cal = pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0, parse_dates=True).index
    splits = json.loads((DATI / "splits.json").read_text())
    pre = pd.read_csv(DATI / "prestabili.csv").set_index("simbolo")
    righe, salti, scarti = [], [], []
    for s in FONDI:
        q = pd.read_csv(DATI / f"quote_{s}.csv", index_col=0, parse_dates=True)
        p = pd.read_csv(DATI / f"yahoo_{YAHOO.get(s, s)}.csv", index_col=0, parse_dates=True)
        f = pd.Series(1.0, q.index)
        for g, r in splits.get(s, {}).items():
            f[q.index < pd.Timestamp(g)] *= r
        qa = q["quote"] * f
        rq, rn = qa / qa.shift(1) - 1, q["nav"] / q["nav"].shift(1) - 1
        grezzo = q["quote"] / q["quote"].shift(1) - 1
        for g in rq.index[(rq.abs() > 0.5) | (grezzo.abs() > 0.5) | (rn.abs() > 0.3)]:
            salti.append((s, g.date(), grezzo[g], rq[g], rn[g], splits.get(s, {}).get(str(g.date()), "")))
        # prezzo Yahoo (rettificato per i frazionamenti) contro il valore per quota rettificato
        com = q.index.intersection(p.index)
        rap = (p.loc[com, "Close"] / (q.loc[com, "nav"] / f.loc[com])).replace([np.inf, -np.inf], np.nan).dropna()
        lontani = rap[(rap - 1).abs() > 0.05]
        if len(lontani):
            scarti.append((s, len(lontani), str(lontani.index.min().date()), str(lontani.index.max().date()), float(lontani.median())))
        interni = cal[(cal >= q.index.min()) & (cal <= q.index.max())]
        ip = cal[(cal >= p.index.min()) & (cal <= p.index.max())]
        righe.append({"fondo": s, "quote_da": str(q.index.min().date()), "quote_a": str(q.index.max().date()),
                      "giorni_borsa_senza_quote": len(interni.difference(q.index)),
                      "giorni_fuori_borsa": len(q.index.difference(cal[cal >= q.index.min()])),
                      "quote_vuote_o_zero": int((~(q["quote"] > 0)).sum()),
                      "quote_ferme_oltre_63_giorni": int((q["quote"].groupby((q["quote"].diff() != 0).cumsum()).transform("size") > 63).sum()),
                      "prezzi_da": str(p.index.min().date()), "prezzi_a": str(p.index.max().date()),
                      "giorni_senza_prezzo": len(ip.difference(p.index)),
                      "frazionamenti": "; ".join(f"{k}:{v:g}" for k, v in splits.get(s, {}).items()),
                      "scarto_patrimonio_oltre_1pct": int(((q["nav"] * q["quote"] / q["patrimonio"] - 1).abs() > 0.01).sum()),
                      "prestabile": bool(pre.loc[s, "easy_to_borrow"])})
    t = pd.DataFrame(righe)
    t.to_csv(QUI / "risultati" / "controllo_dati.csv", index=False)
    pd.DataFrame(salti, columns=["fondo", "giorno", "salto_quote_grezzo", "salto_quote_rettificato", "salto_nav",
                                 "frazionamento_yahoo"]).to_csv(QUI / "risultati" / "salti.csv", index=False)
    pd.DataFrame(scarti, columns=["fondo", "giorni_oltre_5pct", "da", "a", "mediana_rapporto"]).to_csv(
        QUI / "risultati" / "prezzo_contro_nav.csv", index=False)
    ultimo = max(pd.read_csv(f, usecols=[0]).iloc[:, 0].dropna().astype(str).max() for f in DATI.glob("*.csv")
                 if f.name.startswith(("quote_", "yahoo_")) and f.stat().st_size > 200)
    print("ultima data salvata:", ultimo, "| salti:", len(salti), "| fondi con prezzo/nav lontani:", len(scarti))
    print("non prestabili:", [s for s in FONDI if not pre.loc[s, "easy_to_borrow"]])


if __name__ == "__main__":
    main()
