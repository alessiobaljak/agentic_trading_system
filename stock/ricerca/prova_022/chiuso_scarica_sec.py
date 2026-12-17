"""Prova 22 (e 23, 26, 29), periodo chiuso: riscarica da EDGAR (data.sec.gov, 3 richieste al secondo, mai www.sec.gov) comunicati 2.02 e fatti fino
all'11 dicembre 2026 per tutte le azioni dell'universo esteso. Usa scarica_sec.py senza modificarlo: cambiano solo cartella, data di fine e pausa.
Lancio: python3 -m stock.ricerca.prova_022.chiuso_scarica_sec   (riprende da dove era: salta i file gia' salvati)"""
import json
import time

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(22)   # il primo uso di questi dati e' la prova 22
cg.attiva()
from stock.ricerca.prova_022 import scarica_sec as ss  # noqa: E402

ss.OUT = ss.RADICE / "stock/ricerca/dati/chiuso_p22_sec"
ss.FINE = "2026-12-11"
ss.PAUSA = 0.34   # 3 richieste al secondo

if __name__ == "__main__":
    print("inizio", time.strftime("%H:%M:%S"), flush=True)
    ss.main()
