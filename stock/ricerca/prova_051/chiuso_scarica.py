"""Prova 51, periodo chiuso: riscarica i file FINRA di ogni giorno dal 2018-08-01 all'11 dicembre 2026 con LO STESSO codice di `scarica.py` (scarica_giorno),
ma con l'universo esteso (500 azioni piu' scambiate 2016-2026): i titoli entrati nell'universo dopo il 2024 hanno bisogno anche della storia dei mesi prima
(medie a 60 e 120 giorni). File in dati/chiuso_p51_finra/ (i file della prova non si toccano). Due fili in parallelo, pausa fra le richieste.
Lancio: python3 -m stock.ricerca.prova_051.chiuso_scarica"""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_gruppo_b as gb
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_051 import scarica as sc

CARTELLA = DATI / "chiuso_p51_finra"


def main() -> None:
    gb.apri(51)                       # prima di leggere qualunque dato dal 2025
    cg.attiva()
    CARTELLA.mkdir(exist_ok=True)
    sc.CARTELLA = CARTELLA
    simboli = set(cg.giornalieri_universo_est(500)["simbolo"].unique())
    spy = pd.read_csv(g.ALIAS / "SPY.csv", index_col=0, parse_dates=True) if (g.ALIAS / "SPY.csv").exists() else None
    if spy is None:
        g.alias("SPY.csv", "SPY", "Adj Close")
        spy = pd.read_csv(g.ALIAS / "SPY.csv", index_col=0, parse_dates=True)
    cal = spy.index[(spy.index >= sc.INIZIO) & (spy.index <= g.FIN)]
    da_fare = [d for d in cal if not sc.file_giorno(d).exists()]
    print("giorni", len(cal), "da scaricare", len(da_fare), "simboli", len(simboli), flush=True)

    def uno(giorni):
        s = requests.Session(); s.headers.update(sc.INTESTAZIONE)
        out = []
        for d in giorni:
            esito, t = sc.scarica_giorno(d, simboli, s)
            out.append((f"{d:%Y-%m-%d}", esito, t))
            time.sleep(sc.PAUSA)
        return out
    parti = [da_fare[i::2] for i in range(2)]
    with ThreadPoolExecutor(2) as ex:
        ris = [r for lista in ex.map(uno, parti) for r in lista]
    pd.DataFrame(ris, columns=["data", "esito", "tentativi"]).to_csv(CARTELLA / "stato_chiuso.csv", mode="a", index=False)
    print("fatti", sum(1 for r in ris if r[1] == "ok"), "non ok", [r for r in ris if r[1] != "ok"][:10])


if __name__ == "__main__":
    main()
