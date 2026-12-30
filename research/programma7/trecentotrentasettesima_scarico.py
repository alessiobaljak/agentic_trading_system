"""Scarico della sessione principale per la prova 337: il primo giorno a pronti su Binance di ogni moneta del pannello di sviluppo (coppie in USDT, BUSD e BTC, archivio data.binance.vision).
Una riga per coppia in `eta_monete_binance.csv` (simbolo del pannello, moneta, coppia, primo giorno, ultimo mese in archivio), solo date e nessun prezzo; le coppie nate dal 2025 non entrano.
Uso: python3 -W ignore -m research.programma7.trecentotrentasettesima_scarico"""
import io
import re
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from research.programma7 import trecentoventesima_scarico as sca
from research.src import vault

FILE = Path(__file__).resolve().with_name("eta_monete_binance.csv")
PRE = "data/spot/monthly/klines/"


def moneta(simbolo: str) -> str:
    """`1000PEPEUSDT` → `PEPE`, `LUNAUSDT_prima_del_2022-05-27` → `LUNA`."""
    return re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", simbolo.split("_prima_del_")[0].removesuffix("USDT"))


def prima(coppia: str):
    file = [k for k in sca.elenco(f"{PRE}{coppia}/1d/", "Key") if k.endswith(".zip")]
    if not file:
        return None
    mesi = sorted(k[-11:-4] for k in file)
    if mesi[0] >= "2025-01":
        return None
    z = zipfile.ZipFile(io.BytesIO(sca.chiedi(f"{sca.FILE}/{PRE}{coppia}/1d/{coppia}-1d-{mesi[0]}.zip").content))
    t = int(z.open(z.namelist()[0]).readline().split(b",")[0])
    return str(pd.Timestamp(t, unit="ms").date()), min(mesi[-1], "2024-12")


def main():
    simboli = vault.pannello_sviluppo()["simboli"]
    lavori = [(s, moneta(s), moneta(s) + q) for s in simboli for q in ("USDT", "BUSD", "BTC")]
    coppie = sorted({c for _, _, c in lavori})
    with ThreadPoolExecutor(14) as ex:
        date = dict(zip(coppie, ex.map(prima, coppie)))
    righe = [{"simbolo": s, "moneta": m, "coppia": c, "primo_giorno": date[c][0], "ultimo_mese": date[c][1]} for s, m, c in lavori if date[c]]
    d = pd.DataFrame(righe).sort_values(["simbolo", "coppia"])
    d.to_csv(FILE, index=False)
    print("simboli", len(simboli), "con una data a pronti", d["simbolo"].nunique(), "coppie", len(d), "prime date", d["primo_giorno"].min(), d["primo_giorno"].max())


if __name__ == "__main__":
    main()
