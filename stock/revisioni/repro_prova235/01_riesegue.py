"""Revisione prova 235, passo 1: riesegue prova.py com'e' (stesso codice, stesso seme) scrivendo in una cartella a parte e confronta con i file consegnati.
Uso: PYTHONDONTWRITEBYTECODE=1 python3 stock/revisioni/repro_prova235/01_riesegue.py <cartella di appoggio>"""
import sys, time, json
from pathlib import Path
sys.path.insert(0, "/home/user/agentic_trading_system"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from stock.ricerca.prova_235 import prova as P
vera = P.QUI; fuori = Path(sys.argv[1]); fuori.mkdir(parents=True, exist_ok=True)
(fuori / "segnale.csv").write_bytes((vera / "segnale.csv").read_bytes())
P.QUI = fuori; P.impronta_codice = lambda: "revisione"
t = time.time(); P.main(); print("secondi", round(time.time() - t, 1))
for f in ("serie_giornaliere.csv", "rimescolati.csv"):
    a, b = pd.read_csv(vera / f), pd.read_csv(fuori / f)
    n = a.select_dtypes(["number", "bool"]).columns
    print(f, a.shape == b.shape, "differenza massima", float(np.nanmax(np.abs(a[n].astype(float).to_numpy() - b[n].astype(float).to_numpy()))))
a, b = json.loads((vera / "risultati.json").read_text()), json.loads((fuori / "risultati.json").read_text())
a.pop("codice"); b.pop("codice"); print("risultati.json uguale", a == b)
