"""Prova 38: controlli del giorno (un titolo con piu' schemi, ordine per barra e dollari, limite di 3 operazioni, livelli).
Lancio dalla radice:  python3 -m pytest stock/ricerca/prova_038/test_prova038_giorno.py -q"""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca.prova_038 import motore as mt, prova as pv, schemi as sc


def _minuti(p=100.0, salita_da=None, dopo=1.5):
    """barre al minuto di un titolo: piatto a p con un range 99,8-100,2; dal minuto salita_da sale di `dopo` dollari."""
    b = np.zeros((390, 6), np.float32)
    for m in range(390):
        base = p if salita_da is None or m < salita_da else p + dopo
        b[m] = [base, base + 0.2, base - 0.2, base, 1000, base]
    return b


def _riga(sym, **flag):
    r = {"simbolo": sym, "g": pd.Timestamp("2020-03-03"), "dollari": 1e8, "livello_20d": 100.0, "livello_bandiera": 100.0, "ma20": 100.0}
    r.update({s: False for s in sc.SCHEMI})
    r.update(flag)
    return r


def test_livello_e_un_titolo_con_due_schemi():
    # sale sopra 100,5 dal minuto 20 (barra da 5 minuti 4): breakout (livello 100,5) e ripresa della media (livello 101) -> il segnale piu' presto vince
    blocchi = {"AAA": _minuti(salita_da=20, dopo=1.5)}
    b5 = {s: mt.agg5(b[None])[0] for s, b in blocchi.items()}
    righe = pd.DataFrame([_riga("AAA", breakout_20d=True, reclaim_ma20=True, livello_20d=100.5, ma20=101.0)])
    T, (slot, oh, ol, cl), barre, senza = pv.candidati(pd.Timestamp("2020-03-03"), righe, blocchi, b5, sc.SCHEMI, False)
    assert T == ["AAA"] and slot[0] == 4 and senza == 0           # la barra 09:50-09:55 chiude a 101,5 > 100,5 (e > 101)
    T, (slot, *_), _, _ = pv.candidati(pd.Timestamp("2020-03-03"), righe, blocchi, b5, ["reclaim_ma20"], False)
    assert slot[0] == 4


def test_tre_operazioni_al_giorno_e_ordine():
    blocchi, righe = {}, []
    for k, s in enumerate(["A", "B", "C", "D"]):
        blocchi[s] = _minuti(salita_da=20 + 5 * k, dopo=1.0)
        righe.append(_riga(s, breakout_20d=True, livello_20d=100.4, dollari=1e8 - k))
    b5 = {s: mt.agg5(b[None])[0] for s, b in blocchi.items()}
    righe = pd.DataFrame(righe)
    T, seg, barre, _ = pv.candidati(pd.Timestamp("2020-03-03"), righe, blocchi, b5, ["breakout_20d"], False)
    assert T == ["A", "B", "C", "D"]
    prese, st = pv.giorno_variante(pd.Timestamp("2020-03-03"), T, barre, False, seg)
    assert len(prese) <= mt.TRADE_GIORNO and st["segnali"] == 4
    assert [p["simbolo"] for p in prese] == ["A", "B", "C"][:len(prese)]


def test_segnale_barra_09_40_e_senza_dati():
    b = _minuti(salita_da=10, dopo=1.0)                              # sale al minuto 10: la barra 09:40-09:45 (slot 2) chiude sopra
    b5 = mt.agg5(b[None])
    slot, *_ = mt.segnali_livello(b5, np.array([100.4]))
    assert slot[0] == 2
    slot, *_ = mt.segnali(b5, None)                                  # l'entrata ORB parte dalla barra 09:45
    assert slot[0] == -1 or slot[0] >= 3
