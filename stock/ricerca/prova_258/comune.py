"""Prova 258: percorsi, periodi e blocco della rete (nessuna richiesta fuori)."""
import socket
from pathlib import Path
import pandas as pd


def _no(*a, **k):
    raise RuntimeError("prova 258: nessuna richiesta di rete ammessa (manca un file in casa?)")


socket.socket.connect = _no
socket.socket.connect_ex = _no
QUI = Path(__file__).parent
RIS = QUI / "risultati"
DATI = QUI.parent / "dati"
D = DATI / "p258"
PRED = D / "pred"
FINE = pd.Timestamp("2024-12-31")
ANNI = range(2018, 2025)
GRUPPI = {1: range(1, 6), 2: range(101, 106), 3: range(106, 111), 4: range(111, 116), 5: range(116, 121)}
for _d in (RIS, D, PRED):
    _d.mkdir(exist_ok=True)


def inizi(passo):
    """Gli inizi dei periodi di `passo` mesi fra il 2018 e il 2024."""
    return [pd.Timestamp(a, m, 1) for a in ANNI for m in range(1, 13, passo)]


def lavori():
    """(gruppo, inizio): G1 ogni mese (copre originale, V0, V1, V2); G2-G5 ogni tre mesi (originale = gennaio, V0 = tutti)."""
    return [(1, s) for s in inizi(1)] + [(g, s) for g in (2, 3, 4, 5) for s in inizi(3)]
