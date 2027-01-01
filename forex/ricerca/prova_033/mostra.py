"""Prova 033: stampa i numeri del riassunto salvato."""
import json, sys
import pandas as pd
from forex.ricerca.prova_033 import motore as m

R = json.loads((m.TMP / "riassunto.json").read_text())
for n, a in R.items():
    print("==", n, a["scritta"])
    print(" anni", {k: round(v * 100, 2) for k, v in a["per_anno"].items()}, "somma", round(a["somma_giorni"] * 100, 2), "eff", a["giorni_efficaci"])
    d = a["doppia"]
    print(" doppia sh", round(d["sharpe"], 2), "annuo", round(d["rendimento_annuo"] * 100, 2), "anni neg", len(d["anni_in_perdita"]))
    if "medie" not in a: continue
    print(" ops", a["operazioni"], {k: round(v * 100, 4) for k, v in a["medie"].items()}, "giorni", round(a["giorni_medi"], 1), a["giorni_mediani"], a["motivi_uscita"])
    print(" annuo%", {k: round(v * 100, 3) for k, v in a["annuo"].items()}, "lordo/op in prezzo")
    print(" salti", a["salti"], "lordo max", round(a["max_lordo"], 2), round(a["max_apertura"], 2), "dentro", round(a["peggiore_dentro"] * 100, 2), a["giorno_peggiore"])
    print(" date", {k: [round(x * 100, 2) for x in v] for k, v in a["date"].items()})
    print(" netta max", a["max_netta"])
    print(" valuta $", a["per_valuta_dollari"], "fine", round(a["fine"]))
    print(" coppia %", {k: round(v * 100, 2) for k, v in a["per_coppia_frazione"].items()})
    print(" per anno ops", a["operazioni_per_anno"], "lati", {k: (v["size"], round(v["mean"] * 100, 3)) for k, v in a["lati_valuta"].items()})
