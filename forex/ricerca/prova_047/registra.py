"""Registro delle versioni della prova 047: solo aggiunte."""
import csv
from pathlib import Path
import pandas as pd

FILE = Path(__file__).with_name("varianti.csv")
CAMPI = "ora_utc versione gruppo differenza_per stato operazioni rendimento_annuo discesa_max sharpe t_robusto probabilita anni_in_perdita mesi_in_guadagno note".split()


def registra(**riga) -> None:
    nuovo = not FILE.exists()
    with FILE.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, CAMPI)
        if nuovo: w.writeheader()
        w.writerow({"ora_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), **riga})
