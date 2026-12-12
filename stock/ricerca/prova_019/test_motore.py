"""Prove del motore con barre inventate (lanciare: python3 -m pytest stock/ricerca/prova_019/test_motore.py -q)."""
import numpy as np

from stock.ricerca.prova_019 import motore as mt


class P:  # pannello finto: 2 righe
    def __init__(self):
        n = 2
        base = np.full((n, 390), 100.0, np.float32)
        self.O, self.H, self.L, self.C = base.copy(), base.copy() + 0.1, base.copy() - 0.1, base.copy()
        self.day = np.array([0, 0]); self.nd = 1; self.Nu = np.array([2.0])


def test_uscita_fine_lungo():
    p = P(); p.O[0, 10] = 100.0; p.C[0, 388] = 101.0
    o = mt.operazioni(p, [0], [10], [1])
    assert abs(o["lordo"][0] - 0.01) < 1e-6 and o["c_in"][0] == mt.C_MERCATO


def test_stop_apre_oltre():
    p = P(); p.O[0, 20] = 98.0; p.L[0, 20] = 97.5            # l'apertura e' gia' sotto lo stop 99: si esce all'apertura
    o = mt.operazioni(p, [0], [10], [1], stop=[99.0])
    assert abs(o["p_out_rel"][0] - 0.98) < 1e-6 and o["c_out"][0] == mt.C_STOP


def test_stop_e_obiettivo_stessa_barra_vale_stop():
    p = P(); p.H[0, 15] = 103.0; p.L[0, 15] = 98.0
    o = mt.operazioni(p, [0], [10], [1], stop=[99.0], target=[102.0])
    assert abs(o["p_out_rel"][0] - 0.99) < 1e-6


def test_obiettivo_serve_un_centesimo():
    p = P(); p.H[0, 15] = 102.0                              # tocca l'obiettivo ma non lo supera
    o = mt.operazioni(p, [0], [10], [1], target=[102.0])
    assert abs(o["p_out_rel"][0] - 1.0) < 1e-6
    p.H[0, 15] = 102.02
    o = mt.operazioni(p, [0], [10], [1], target=[102.0])
    assert abs(o["p_out_rel"][0] - 1.02) < 1e-6


def test_corto_stop():
    p = P(); p.H[0, 12] = 101.5
    o = mt.operazioni(p, [0], [10], [-1], stop=[101.0])
    assert abs(o["lordo"][0] + 0.01) < 1e-6


def test_limite_non_eseguito_e_stretto():
    p = P(); p.C[0, 9] = 99.9; p.L[0, 10:13] = 99.9          # il minimo uguale al limite non basta (stretto)
    o = mt.operazioni(p, [0], [10], [1], limite=True)
    assert not o["eseguita"][0]
    p.L[0, 12] = 99.8
    o = mt.operazioni(p, [0], [10], [1], limite=True)
    assert o["eseguita"][0] and o["c_in"][0] == mt.C_LIMITE


def test_dopo_n_minuti_e_ritardo():
    p = P(); p.O[0, 70] = 101.0; p.O[0, 71] = 102.0
    o = mt.operazioni(p, [0], [10], [1], x=[70])
    assert abs(o["lordo"][0] - 0.01) < 1e-6
    o = mt.operazioni(p, [0], [10], [1], x=[70], ritardo=1)
    assert abs(o["lordo"][0] - 0.02) < 1e-6


def test_costi_doppi_e_tasse():
    p = P()
    o = mt.operazioni(p, [0], [10], [-1])
    n1, n2 = mt.netto(o)[0], mt.netto(o, kc=2.0)[0]
    assert n2 < n1 and abs((n1 - n2) - (o["spese"][0])) < 1e-9
