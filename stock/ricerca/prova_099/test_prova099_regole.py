"""Test delle regole della prova 99 (vedi VERIFICA.md). Lanciare: python3 -m pytest stock/ricerca/prova_099 -q"""
from __future__ import annotations

import numpy as np
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_099 import prova as P


@pytest.fixture(scope="module")
def mondo():
    cal = P.calendario().index
    vend, coppie = P.prepara(cal)
    return cal, coppie


def test_rapporto_dal_non_aggiustato(mondo):
    cal, coppie = mondo
    g = coppie["GOOG/GOOGL"]
    assert not g.usa_aggiustato
    i = 100
    assert np.isclose(g.x[i], np.log(g.rawA[i] / g.rawB[i]))


def test_z_usa_solo_le_60_righe_fino_a_t_meno_1():
    rng = np.random.default_rng(1)
    x = rng.normal(size=300)
    z = P.zscore(x, 60)
    t = 150
    att = (x[t] - x[t - 60:t].mean()) / x[t - 60:t].std(ddof=1)
    assert np.isclose(z[t], att)
    x2 = x.copy(); x2[t + 1:] += 5
    assert np.isclose(P.zscore(x2, 60)[t], z[t])
    x3 = x.copy(); x3[t] += 1
    assert not np.isclose(P.zscore(x3, 60)[t], z[t])


def _scenario():
    n = 40
    z = np.full(n, 0.0); z[10] = 2.5; z[11] = 1.0; z[12] = 0.3
    o = np.full(n, 100.0); c = np.full(n, 100.0)
    ok = np.ones(n, bool); idon = np.ones(n, bool)
    return z, ok, n - 1, idon, o, c


def test_entrata_apertura_t_piu_1_e_uscita_primo_giorno_sotto_0_5():
    z, ok, fine, idon, o, c = _scenario()
    ops = P.operazioni(z, ok, fine, idon, o, o, c, c, (True, True), 2.0, "0.5", "X")
    assert ops == [(11, 12, 1, 2.5, "X")]


def test_corto_non_vendibile_non_entra():
    z, ok, fine, idon, o, c = _scenario()
    assert P.operazioni(z, ok, fine, idon, o, o, c, c, (False, True), 2.0, "0.5", "X") == []


def test_gambe_di_valore_uguale_e_costi():
    n = 5
    o = np.full(n, 100.0); c = np.array([100.0, 101, 102, 103, 104])
    s = P.serie({"X": [(1, 2, 1, 2.5, "X")]}, {"X": (o, o, c, c)}, n)
    assert abs(s["g"].sum()) < 1e-12
    assert np.isclose(s["costo"][1], P.PESO * 2 * (P.LATO + P.SLIP) + P.PESO * P.SEC)


def test_coppia_con_salto_esce(mondo):
    cal, coppie = mondo
    ua = coppie["UA/UAA"]
    assert ua.salto is not None and str(cal[ua.salto].date()) == "2016-12-07"
    assert ua.fine == ua.salto - 1
    ops = P.operazioni(ua.z(60), ua.ok, ua.fine, ua.idoneo, ua.oA, ua.oB, ua.cA, ua.cB, ua.vend, 1.0, "0.5", "UA")
    assert ops == []


def test_seme_7_ripetibile():
    a = np.random.default_rng(P.SEME).integers(1000, size=5)
    b = np.random.default_rng(P.SEME).integers(1000, size=5)
    assert (a == b).all() and P.SEME == 7


def test_nessun_dato_dal_2025(mondo):
    cal, coppie = mondo
    assert cal.max() <= vault.FINE_SVILUPPO


def test_tetto_cinque_coppie():
    ops = [(5, 8, 1, 2.0 + i, f"C{i}") for i in range(7)]
    tenute, tolte = P.applica_tetto(ops)
    assert len(tenute) == 5 and tolte == 2
