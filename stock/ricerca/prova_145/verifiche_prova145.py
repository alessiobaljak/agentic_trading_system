"""Verifiche sul dato GEX (nessun rendimento calcolato). Prima: scarica_copie, scarica_archivi, controlla_copie.
Lancio: python3 -W ignore -m stock.ricerca.prova_145.verifiche_prova145"""
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
t = pd.read_csv(QUI / "confronto_copie.csv")
oggi = pd.read_csv(QUI.parent / "prova_116" / "dati" / "DIX_raw.csv", parse_dates=["date"])
segni = t.path.str.endswith("data/DIX.csv") & t.repo.str.startswith("Segoy1")

prove = {
    "21 copie confrontate": len(t) == 21,
    "copie (tolta quella senza segno): nessun valore GEX cambiato": int(t[~segni]["gex_diversi_oltre_1e-6"].sum()) == 0,
    "copie (tolta quella senza segno): nessun giorno di segnale V1 diverso": int(t[~segni]["segnale_V1_diversi"].sum()) == 0,
    "la copia diversa: tanti valori diversi quanti segni diversi": bool((t[segni]["gex_diversi_oltre_1e-6"] == t[segni].segno_diverso).all()),
    "la copia piu' vecchia finisce il 3/12/2020": t.ultima.min() == "2020-12-03",
    "nessuna copia anteriore al dicembre 2020 (2016-2020 NON dimostrato)": not (t.ultima < "2020-12-01").any(),
}
svil = oggi[(oggi.date >= "2016-01-01") & (oggi.date <= "2024-12-31")]
prima = int((svil.date <= t.ultima.min()).sum())
for nome, ok in prove.items():
    print("OK " if ok else "NO ", nome)
print(f"giorni di sviluppo 2016-2024: {len(svil)}; fino alla prima copia: {prima} ({prima / len(svil):.0%})")
raise SystemExit(0 if all(prove.values()) else 1)
