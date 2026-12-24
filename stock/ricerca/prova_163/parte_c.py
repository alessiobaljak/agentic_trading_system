"""Prova 163, parte C (aggiunta il 24/12/2026 dopo la 175): la stessa riga regolarita'-guadagno con il modello di notte (T5, 25 per lato) al posto della 13. Il 2025-2026 e' gia' visto.
Uso: python3 -m stock.ricerca.prova_163.parte_c"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_163.parte_b import fonti, combina, riga
RIS = Path(__file__).with_name("risultati"); S = Path(__file__).resolve().parents[1] / "prova_175" / "risultati"
X, c, spy = fonti(); t = pd.concat([pd.read_csv(S / f"serie_{e}.csv", index_col=0, parse_dates=True)["T5|25"] for e in ("sviluppo", "chiuso")]); t = t[~t.index.duplicated()]
b = pd.concat([pd.read_csv(S.parents[1] / "prova_176" / "risultati" / f"serie_{e}.csv", index_col=0, parse_dates=True)["T5|25"] for e in ("sviluppo", "chiuso")]); b = b[~b.index.duplicated()]
if len(__import__("sys").argv) > 1: t = ((t + b) / 2).reindex(t.index).fillna(t / 2)          # con un argomento qualunque: meta' titoli grandi (175) e meta' medi (176)
cal = X.index; X["T5"] = t.reindex(cal).shift(1)                       # il guadagno della notte si vede all'apertura del giorno dopo
T = {}
for nome, col in {"solo T5": ["T5"], "T5 e le altre": ["T5", 20, 50, 88, 96, 116], "T5, 88 e 96": ["T5", 88, 96]}.items():
    for tr in (.0025, .005, .01, .02, .04, .08, .12):
        x, W = combina(X[col], c, tr, ini="2019-01-02")
        for et, (i, f) in {"2019-2024": ("2019", "2024"), "2025-2026": ("2025", "2026")}.items(): T[(et, nome, f"{100*tr:g}%")] = {**riga(x.loc[i:f], c.loc[x.index].loc[i:f], spy), "peso_T5": W["T5"].loc[i:f].mean()}
for et, (i, f) in {"2019-2024": ("2019", "2024"), "2025-2026": ("2025", "2026")}.items(): T[(et, "SPY", "-")] = riga(spy.loc[i:f], c.loc[i:f], spy)
T = pd.DataFrame(T).T.sort_index(); T.to_csv(RIS / ("tabella_c.csv" if len(__import__("sys").argv) == 1 else "tabella_c_unione.csv")); print(T.round(2).to_string())
