"""Prova 212: percorsi e richieste comuni. Solo depositi e prezzi fino al 31/12/2024."""
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_148.sec import prendi

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati" / "p212"
INDICE = QUI.parent / "prova_148" / "dati" / "indice.tsv"     # indice EDGAR grezzo (solo dati, nessun risultato)


def fondi():
    """CIK con un N-CSR o N-CSRS depositato fra il 2015 e il 2024 (fondi registrati: le BDC non ne depositano)."""
    d = pd.read_csv(INDICE, sep="\t", header=None, names=["m", "nome", "cik", "data", "file"], quoting=3)
    d = d[d.m.isin(["N-CSR", "N-CSRS"]) & (d.data >= "2015-01-01") & (d.data <= "2024-12-31")]
    return d.groupby("cik").nome.last().to_dict()
