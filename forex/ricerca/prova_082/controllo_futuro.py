"""Prova 82: le posizioni volute non cambiano se i dati finiscono prima (nessuno sguardo avanti).  PYTHONPATH=. python3 -m forex.ricerca.prova_082.controllo_futuro"""
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_082 import ricette as r

if __name__ == "__main__":
    coppie = r.MAGGIORI + r.SIMILI + r.CORONA + r.LONTANE; intero = r.carica(coppie); q = r.voluto(intero, r.RICETTE[2])
    for taglio in ("2017-03-15 13:00", "2019-06-20 09:00", "2020-03-19 15:00"):
        t = pd.Timestamp(taglio); k = int(np.searchsorted(intero["t"], t)); p = {a: (b[:k] if isinstance(b, (np.ndarray, pd.DatetimeIndex)) else b) for a, b in intero.items()}
        # i prezzi dell'ora k non ci sono: la decisione presa all'inizio dell'ora k-1 usa solo candele chiuse prima
        corto = r.voluto(p, r.RICETTE[2]); diff = float(np.abs(corto - q[:k]).max())
        sporco = {a: (b.copy() if isinstance(b, np.ndarray) else b) for a, b in intero.items()}
        for a in ("seg", "c", "h", "l", "x", "ult"): sporco[a][k:] = sporco[a][k:] + 0.5
        d2 = float(np.abs(r.voluto(sporco, r.RICETTE[2])[:k + 1] - q[:k + 1]).max()); print(taglio, "differenza massima con i dati tagliati", diff, "e con il futuro sporcato, ora della decisione compresa", d2)
