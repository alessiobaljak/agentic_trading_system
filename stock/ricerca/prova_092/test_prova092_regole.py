"""Test delle regole della prova 92 (VERIFICA.md). Lanciare: python3 -m pytest stock/ricerca/prova_092 -q"""
from __future__ import annotations

import numpy as np
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_092 import prova as P


@pytest.fixture(scope="module")
def M():
    return P.Mondo()


def test_dosaggio_usa_solo_i_126_giorni_prima():
    rng = np.random.default_rng(1)
    raw = rng.normal(0, 0.01, 600)
    q = P.quota_dosata(raw, 400, 100)
    r2 = raw.copy(); r2[400:] = 5.0; r2[:274] = 5.0          # fuori dalla finestra 274..399
    assert P.quota_dosata(r2, 400, 100) == q
    r3 = raw.copy(); r3[399] = 0.5                           # dentro la finestra: cambia
    assert P.quota_dosata(r3, 400, 100) != q
    assert P.quota_dosata(raw, 200, 100) == 1.0              # meno di 126 giorni: quota 1
    assert P.quota_dosata(raw * 1e-4, 400, 100) == P.QUOTA_MAX   # tetto 1,5


def test_segnale_salta_il_mese_piu_recente():
    CN = np.tile(np.linspace(10, 20, 400)[:, None], (1, 3))
    s = P.segnale_momento(CN, 300, 252)
    CN2 = CN.copy(); CN2[280:300] *= 3.0                     # le ultime 20 righe prima di r (r-20..r-1) non contano
    assert np.allclose(P.segnale_momento(CN2, 300, 252), s)
    CN3 = CN.copy(); CN3[279] *= 2.0                         # la riga r-21 conta
    assert not np.allclose(P.segnale_momento(CN3, 300, 252), s)


def test_entrata_all_apertura_del_primo_giorno(M):
    cal = M.cal
    for a in M.A:
        assert cal[a].month != cal[a - 1].month               # primo giorno di borsa del mese
    assert cal[M.A[0]] == cal[cal >= "2017-01-01"][0]
    # il giorno di ribilancio un titolo appena entrato rende chiusura/apertura - 1
    sel, _ = P.selezioni(M, "12-1")
    W = P.pesi_grezzi(M, sel)
    s = P.percorso(M, W, np.ones(len(W)), costi=False)
    a = M.A[0]
    atteso = float(W[0] @ M.ENT[a])
    assert abs(s["g"][a] - atteso) < 1e-12
    assert np.all(s["g"][:a] == 0)


def test_controllo_a_caso_usa_il_seme_7(M):
    _, eleg = P.selezioni(M, "12-1")
    c = np.zeros(M.n)
    a = P.controllo_a_caso(M, eleg, c, 3)
    b = P.controllo_a_caso(M, eleg, c, 3)
    assert np.array_equal(a, b)
    assert P.SEME == 7
    assert not np.array_equal(a, P.controllo_a_caso(M, eleg, c, 3, seme=8))


def test_decili_e_corti_vendibili():
    sg = np.arange(100, dtype=float)
    vend = np.ones(100, bool); vend[:3] = False
    L, S = P.gamba(sg, vend, np.arange(100))
    assert len(L) == 10 and set(L) == set(range(90, 100))
    assert set(S) == set(range(3, 10))


def test_nessun_dato_dal_2025(M):
    assert M.cal[-1] <= vault.FINE_SVILUPPO
    assert np.isfinite(M.CN).any()
    vault.controlla_serie(M.cal.to_series())
