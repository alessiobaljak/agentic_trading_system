"""Test della prova 70 bis su serie inventate. python3 -m pytest stock/ricerca/prova_070/bis_test.py -q"""
import numpy as np
import pandas as pd
import pytest
from stock.ricerca.prova_070 import bis_prova as Q

N = 400
CAL = pd.bdate_range("2015-01-02", periods=N)
I0, D = 250, 300


def serie(prezzo=20.0, fine=N - 1, nome="TST"):
    C = np.full(N, np.nan); C[:fine + 1] = prezzo
    return {"s": nome, "pos": np.arange(fine + 1), "Cr": C.copy(), "C": C.copy(), "O": C.copy(), "H": C.copy(), "L": C.copy(), "V": np.where(np.isnan(C), np.nan, 1e6), "primo_volume_0": False}


def cand(s, D_=D, nome="TST"):
    return {"sym": s, "simbolo": nome, "cik": 1, "forma": "DEFM14A", "D": D_, "scarto": 0.05, "annuo": 0.21}


def corri(tenute, L=0.8, spy=0.0, costo=Q.COMM, debito=Q.DEBITO, cont=0.0):
    p = np.full(N, 100.0)
    return Q.simula(tenute, CAL, I0, np.full(N, cont), p, p, spy, L, costo, debito)


def test_ordine_all_apertura_di_D2():
    s = serie(); s["O"][D + 2] = 10.0                                # chiusura 20: comprando all'apertura a 10 il guadagno è del 100% quel giorno
    t = Q.piano([cand(s)], Q.VERSIONI["V0"], N)
    assert t[0]["E"] == D + 2
    r = corri(t, costo=0.0)
    assert (r.aperti[:CAL[D + 1]] == 0).all()
    assert r.netto[CAL[D + 2]] == pytest.approx(0.05)


def test_nessuna_informazione_dopo_D1():
    a = serie(); b = serie()
    for k in ("C", "Cr", "O", "H", "L", "V"):
        b[k][D + 2:] = b[k][D + 2:] * 7
    assert Q.decidi(a, D, 21.0, "DEFM14A") == Q.decidi(b, D, 21.0, "DEFM14A")
    r = Q.decidi(a, D, 21.0, "DEFM14A")
    assert r["motivo"] == "" and r["scarto"] == pytest.approx(0.05) and r["annuo"] == pytest.approx(0.21)


def test_pesi_min_5_e_L_diviso_n():
    assert Q.peso(3, 0.8) == 0.05 and Q.peso(16, 0.8) == 0.05 and Q.peso(20, 0.8) == pytest.approx(0.04) and Q.peso(0, 0.8) == 0
    for n, atteso in ((3, 0.15), (40, 0.80)):
        t = Q.piano([cand(serie(nome=f"S{i}"), nome=f"S{i}") for i in range(n)], Q.VERSIONI["V0"], N)
        assert len(t) == n                                           # nessun numero massimo
        r = corri(t, costo=0.0)
        assert r.esposizione_accordi[CAL[D + 2]] == pytest.approx(atteso)


def test_debito_solo_oltre_il_100_per_cento():
    t = Q.piano([cand(serie(nome=f"S{i}"), nome=f"S{i}") for i in range(40)], Q.VERSIONI["V0"], N)
    r = corri(t, spy=0.8, costo=0.0)
    g = D + 3
    atteso = 0.6 * Q.DEBITO * (CAL[g] - CAL[g - 1]).days / 360
    assert r.debito[CAL[D + 2]] == pytest.approx(0.6, abs=1e-3)
    assert r.netto[CAL[g]] == pytest.approx(-atteso, rel=1e-2)
    assert r.costo_debito[CAL[D + 2]] == 0 and r.costo_debito[CAL[D]] == 0
    assert corri(t, spy=0.0, L=1.0).debito.max() < 1e-9


def test_incasso_senza_spese():
    t = Q.piano([cand(serie(fine=330))], Q.VERSIONI["V0"], N)
    assert t[0]["motivo"] == "uscito dalla borsa" and t[0]["X"] == 330
    r = corri(t)
    assert r.netto[CAL[330]] == 0 and r.netto[CAL[D + 2]] < 0 and r.aperti[CAL[330]] == 0
    t2 = Q.piano([cand(serie())], Q.VERSIONI["V0"], N); t2[0].update(X=330, motivo="tenuta")
    assert corri(t2).netto[CAL[330]] == pytest.approx(-0.05 * Q.COMM, rel=1e-2)
