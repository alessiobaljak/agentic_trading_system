"""Prova 66: nessun nuovo scarico. Elenca i file di dati/ (simboli con prezzi non aggiustati «raw» e aggiustati «all», 2015-2024) con prima e ultima data.
    python3 -m stock.ricerca.prova_066.scarica      # scrive risultati/elenco_dati.csv (nessun rendimento)
"""
from __future__ import annotations
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI

SUFFISSO = "_1Day_2015-01-01_2024-12-31"
QUI = __import__("pathlib").Path(__file__).parent


def simboli() -> list[str]:
    raw = {p.name[len("alpaca_"):-len(SUFFISSO + "_raw.csv.gz")] for p in DATI.glob(f"alpaca_*{SUFFISSO}_raw.csv.gz")}
    tutti = {p.name[len("alpaca_"):-len(SUFFISSO + "_all.csv.gz")] for p in DATI.glob(f"alpaca_*{SUFFISSO}_all.csv.gz")}
    return sorted(raw & tutti)


def percorso(s: str, tipo: str):
    return DATI / f"alpaca_{s}{SUFFISSO}_{tipo}.csv.gz"


def main() -> None:
    righe = []
    for s in simboli():
        d = pd.read_csv(percorso(s, "raw"), usecols=["ora", "Volume"])
        d["ora"] = d["ora"].str[:10]
        righe.append({"simbolo": s, "primo": d["ora"].iloc[0], "ultimo": d["ora"].iloc[-1], "righe": len(d), "righe_volume_0": int((d["Volume"] <= 0).sum()),
                      "primo_volume_0": bool(d["Volume"].iloc[0] <= 0)})
    t = pd.DataFrame(righe)
    assert t["ultimo"].max() <= str(vault.FINE_SVILUPPO.date())
    t.to_csv(QUI / "risultati" / "elenco_dati.csv", index=False)
    print(len(t), "simboli con raw e all; primo", t["primo"].min(), "ultimo", t["ultimo"].max(), "; usciti prima del 2024-12-01:", int((t["ultimo"] < "2024-12-01").sum()))


if __name__ == "__main__":
    main()
