"""Raggruppa per causa i giorni di G1 e le settimane di F5 in perdita (legge perdite_periodi_*.csv, scritti da perdite_g1_f5.py).

Regole delle famiglie (fissate prima di guardare i numeri). Per ogni periodo con netto < 0 si prende la voce piu' negativa fra:
prezzo del lato comprato, prezzo del lato venduto, funding (comprato + venduto), spese.
 - prezzo venduto, e la moneta venduta peggiore fa da sola almeno meta' della perdita di prezzo del lato venduto  -> A «rialzo forte di una moneta venduta»
 - prezzo venduto, altrimenti, mercato (media delle 100) > 0                                                     -> B «rimbalzo del mercato, lato venduto piu' forte»
 - prezzo venduto, altrimenti, mercato <= 0                                                                       -> C «monete vendute salgono contro il mercato»
 - prezzo comprato, mercato (media delle 100) < 0                                                                 -> D «calo del mercato, lato comprato»
 - prezzo comprato, mercato >= 0                                                                                  -> E «lato comprato peggio del mercato»
 - funding                                                                                                        -> F «funding contro»
 - spese                                                                                                          -> G «spese»
Uso: python3 -m research.programma7.misure_g1.perdite_famiglie [fino|tutto]   (fino = solo 2021-2023, per scegliere le correzioni)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
NOMI = {"A": "rialzo forte di una moneta venduta", "B": "rimbalzo del mercato, lato venduto piu' forte",
        "C": "monete vendute salgono contro il mercato", "D": "calo del mercato, lato comprato",
        "E": "lato comprato peggio del mercato", "F": "funding contro", "G": "spese"}


def famiglia(r) -> str:
    voci = {"pc": r.prezzo_comprato, "pv": r.prezzo_venduto, "fu": r.funding_comprato + r.funding_venduto, "sp": -r.spese}
    d = min(voci, key=voci.get)
    if d == "pv":
        if r.prezzo_venduto < 0 and r.peggiore_venduta_prezzo <= 0.5 * r.prezzo_venduto:
            return "A"
        return "B" if r.mercato_100 > 0 else "C"
    if d == "pc":
        return "D" if r.mercato_100 < 0 else "E"
    return "F" if d == "fu" else "G"


def tabella(df: pd.DataFrame) -> dict:
    p = df[df.netto < 0].copy()
    p["fam"] = p.apply(famiglia, axis=1)
    tot = -p.netto.sum()
    out = {"periodi": int(len(df)), "in_perdita": int(len(p)), "perdita_totale_pt": float(tot * 100),
           "guadagno_totale_pt": float(df[df.netto > 0].netto.sum() * 100), "famiglie": {}}
    for k in NOMI:
        q = p[p.fam == k]
        out["famiglie"][k] = {"nome": NOMI[k], "periodi": int(len(q)), "perdita_pt": float(-q.netto.sum() * 100),
                              "quota_perdite": float(-q.netto.sum() / tot) if tot else 0.0,
                              "perdita_media_pt": float(-q.netto.mean() * 100) if len(q) else 0.0,
                              "prezzo_venduto_pt": float(q.prezzo_venduto.sum() * 100), "prezzo_comprato_pt": float(q.prezzo_comprato.sum() * 100),
                              "funding_pt": float((q.funding_comprato + q.funding_venduto).sum() * 100), "spese_pt": float(-q.spese.sum() * 100),
                              "mercato_medio_pct": float(q.mercato_100.mean() * 100) if len(q) else 0.0,
                              "btc_medio_pct": float(q.btc.mean() * 100) if len(q) else 0.0}
    # somma per componente su tutte le perdite (additiva)
    out["componenti_su_tutte_le_perdite_pt"] = {"prezzo_comprato": float(p.prezzo_comprato.sum() * 100), "prezzo_venduto": float(p.prezzo_venduto.sum() * 100),
                                                "funding": float((p.funding_comprato + p.funding_venduto).sum() * 100), "spese": float(-p.spese.sum() * 100)}
    return out


def main() -> int:
    modo = sys.argv[1] if len(sys.argv) > 1 else "fino"
    res = {}
    for nome in ("G1", "F5"):
        df = pd.read_csv(QUI / f"perdite_periodi_{nome}.csv")
        df["anno"] = df.data.str[:4].astype(int)
        parti = {"2021-2023": df[df.anno <= 2023]}
        if modo == "tutto":
            parti.update({"2024-oggi": df[df.anno >= 2024], "tutto": df})
        res[nome] = {k: tabella(v) for k, v in parti.items()}
    f = QUI / ("perdite_famiglie_fino2023.json" if modo == "fino" else "perdite_famiglie.json")
    f.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for nome in res:
        for k, t in res[nome].items():
            print(f"{nome} {k}: periodi {t['periodi']}, in perdita {t['in_perdita']}, perdita {t['perdita_totale_pt']:.1f} pt (guadagni {t['guadagno_totale_pt']:.1f})")
            print("  " + " | ".join(f"{c} {v['quota_perdite'] * 100:.0f}% ({v['periodi']})" for c, v in t["famiglie"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
