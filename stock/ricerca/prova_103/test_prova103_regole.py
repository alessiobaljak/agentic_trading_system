"""Test della prova 103: pendenza del giorno prima, soglia solo sui 1000 giorni prima, V4 = contrario della V1, seme 7, niente dal 2025."""
import numpy as np
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_103 import prova as P


def _p(n=1500, seed=3):
    return np.random.default_rng(seed).normal(0, 1, n).cumsum()


def test_la_pendenza_usa_il_giorno_precedente():
    p = _p(); i0 = 1400
    a = P.segnale_binario(p, i0), P.segnale_rango(p, i0)
    q = p.copy(); q[i0:] += 100.0                       # il giorno del segnale e il futuro cambiano: nessun effetto
    assert (P.segnale_binario(q, i0), P.segnale_rango(q, i0)) == a
    q = p.copy(); q[i0 - 1] += 100.0                    # il giorno prima cambia: l'effetto c'e'
    assert P.segnale_binario(q, i0) == 1


def test_la_soglia_usa_solo_i_1000_giorni_prima():
    p = _p(); i0 = 1400
    a = P.segnale_binario(p, i0), P.segnale_rango(p, i0)
    q = p.copy(); q[:i0 - 1000] += 500.0
    assert (P.segnale_binario(q, i0), P.segnale_rango(q, i0)) == a


def test_la_v4_e_il_contrario_della_v1():
    seg = {10: 1, 20: 0, 30: 1}
    w1 = P.pesi_giornalieri(40, seg)
    w4 = P.pesi_giornalieri(40, {k: 1 - v for k, v in seg.items()})
    assert np.allclose(w1[11:], 1 - w4[11:]) and w1[:11].sum() == 0


def test_seme_sette_e_finestra():
    assert P.SEME == 7 and P.FINESTRA == 1000


def test_niente_dal_2025():
    spy, tlt, ief = P.carica()
    for d in (spy, tlt, ief):
        assert d.index.max() <= vault.FINE_SVILUPPO
    cal = spy.index
    for nome in ("T10Y3M", "DGS30", "DGS2"):
        s = P.fred(nome, cal)
        assert s.index.max() <= vault.FINE_SVILUPPO
