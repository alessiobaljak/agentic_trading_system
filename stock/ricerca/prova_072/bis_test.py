"""Test della prova 72 bis: python3 -m pytest stock/ricerca/prova_072/bis_test.py -q"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_072 import bis_conto as K
from stock.ricerca.prova_072.bis_dati import filtri, valida, pulisci

CAL = pd.bdate_range("2017-01-02", periods=400)


def barre(da, a, px=10.0, vol=1_000_000):
    i = CAL[da:a]; return pd.DataFrame({"Open": px, "Close": px, "Volume": vol}, index=i)


def test_ordine_apertura_del_giorno_22():
    o = c = np.full(400, 10.0)
    e, u, ap = K.operazione(o, c, 5, 21, 252)
    assert e == 5 + 21 and u == 5 + 273 - 1 and not ap


def test_filtri_solo_fino_al_giorno_21():
    r = barre(5, 100); dopo = r.copy(); dopo.loc[CAL[26]:, ["Close", "Volume"]] = [0.1, 0]
    assert filtri(r, CAL, 5, 21) == filtri(dopo, CAL, 5, 21) and filtri(r, CAL, 5, 21)[2]
    povero = r.copy(); povero.loc[CAL[25], "Close"] = 2.0                  # giorno 21
    assert not filtri(povero, CAL, 5, 21)[2]


def test_pesi_e_resto_in_spy_senza_debito():
    assert K.pesi(1, .05, 1) == .05 and K.pesi(20, .05, 1) == .05 and K.pesi(40, .05, 1) == .025
    assert K.pesi(10, .025, .5) == .025 and K.pesi(40, .025, .5) == .0125
    n = 50; spy = np.full(n, 100.0); o = c = np.full(n, 10.0)
    for quanti, atteso in ((1, .95), (30, 0.0)):
        ops = [(2, 40, False, o, c)] * quanti
        eq, ap, minimo = K.conto(ops, spy, spy)
        assert ap.max() == quanti and minimo > -1e-9 and eq[-1] < 1
        doppio = np.where(np.arange(n) >= 10, 20.0, 10.0)                  # lo scorporo raddoppia: il conto sale del suo peso
        eq2, _, _ = K.conto([(2, 40, False, doppio, doppio)] * quanti, spy, spy)
        assert abs(eq2[20] / eq[20] - (1 + (1 - atteso))) < 2e-3


def test_uscita_all_ultimo_prezzo():
    c = np.full(400, np.nan); c[5:100] = 10.0; c[99] = 4.0; o = c.copy()
    e, u, ap = K.operazione(o, c, 5, 21, 252)
    assert (e, u, ap) == (26, 99, False)
    spy = np.full(400, 100.0); eq, apn, _ = K.conto([(e, u, ap, o, c)], spy, spy)
    assert apn[100] == 0 and abs(eq[-1] - (1 - .05 * .6)) < 1e-3


def test_simbolo_riusato_scartato():
    ult = CAL[100]
    assert valida("X", CAL[50], ult, CAL[120], None, CAL, barre(5, 300))[1] != ""        # barre molto prima del 10-12B
    assert valida("X", CAL[50], ult, CAL[120], None, CAL, barre(110, 300))[1] == ""
    assert "25-NSE" in valida("X", CAL[50], ult, CAL[120], CAL[150], CAL, barre(110, 300))[1]
    buco = pd.concat([barre(110, 115), barre(140, 300)])
    assert "vuoto" in valida("X", CAL[50], ult, CAL[120], None, CAL, buco)[1]


def test_simboli_scritti_male():
    assert [pulisci(x) for x in ("NYSE.ACA", "CEIX WI", "(VSCO)", "GTX.GTXMQ", "BRK.B", "NONE", "?KLXE?")] == ["ACA", "CEIX", "VSCO", "GTX", "BRK.B", "", "KLXE"]
