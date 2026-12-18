"""Test delle regole della prova 98 (VERIFICA.md). Lanciare: python3 -m pytest stock/ricerca/prova_098 -q"""
from __future__ import annotations

import numpy as np
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_091 import prova as P
from stock.ricerca.prova_098 import prova as Q


@pytest.fixture(scope="module")
def M():
    return P.Mondo()


@pytest.fixture(scope="module")
def ev5(M):
    return P.eventi(M, 0.05)


def _con_colleghi(M, ev5, var):
    for ev in ev5[300:]:
        col = Q.colleghi98(M, ev, var, 1)
        if len(col) >= 2:
            return ev, col
    pytest.skip("nessun evento con colleghi")


def test_data_vera_non_entra_nell_uscita(M, ev5):
    """Si cambiano in un conto finto tutti i comunicati dopo R (la data vera del collega): le uscite non cambiano."""
    for var in ("V1", "V2", "V3", "V4", "V5"):
        ev, col = _con_colleghi(M, ev5, var)
        prima = {j: x for j, x, _, _ in col}
        salvato = {}
        try:
            for j in prima:
                cik = M.cik[j]
                rd, ad = M.rea[cik]
                k = int(np.searchsorted(rd, M.date[ev["R"]], side="right"))
                salvato[cik] = (rd, ad)
                M.rea[cik] = (np.concatenate([rd[:k], rd[k:] + np.timedelta64(7, "D")]), np.concatenate([ad[:k], ad[k:] + np.timedelta64(7, "D")]))
            dopo = {j: x for j, x, _, _ in Q.colleghi98(M, ev, var, 1)}
        finally:
            for cik, v in salvato.items():
                M.rea[cik] = v
        assert prima == dopo


def test_s_anno_usa_solo_reazioni_fino_a_R(M, ev5):
    ev, col = _con_colleghi(M, ev5, "V1")
    j = next(j for j, _, _, S in col if S is not None)
    cik, R, e = M.cik[j], ev["R"], ev["e"]
    rd, ad = M.rea[cik]
    S0 = Q.stima_reazione(M, j, R, e, "anno")
    try:
        k = int(np.searchsorted(rd, M.date[R], side="right"))
        M.rea[cik] = (np.concatenate([rd[:k], M.date[R + 1:R + 2], rd[k:]]), np.concatenate([ad[:k], M.date[R + 1:R + 2], ad[k:]]))
        assert Q.stima_reazione(M, j, R, e, "anno") == S0
    finally:
        M.rea[cik] = (rd, ad)


def test_variante_5_esclude_chi_non_ha_stima(M, ev5):
    n_senza = 0
    for ev in ev5[200:600]:
        con = {j for j, *_ in Q.colleghi98(M, ev, "V1", 1)}
        senza = {j for j, *_ in Q.colleghi98(M, ev, "V5", 1)}
        assert senza <= con
        for j in con - senza:
            assert Q.stima_reazione(M, j, ev["R"], ev["e"], "anno") is None
            n_senza += 1
        for j in senza:
            assert Q.stima_reazione(M, j, ev["R"], ev["e"], "anno") is not None
    assert n_senza > 0


def test_entrata_apertura_R_piu_1(M, ev5):
    assert all(ev["e"] == ev["R"] + 1 for ev in ev5)
    ev, _ = _con_colleghi(M, ev5, "V1")
    ci, ei, xi, wi, *_ = Q.intervalli98(M, [ev], "V1")
    assert (ei == ev["R"] + 1).all() and (xi >= ei).all() and (xi <= ei + P.TENUTA_MAX - 1).all()


def test_ripiego_e_tenuta_fissa(M, ev5):
    ev, col = _con_colleghi(M, ev5, "V4")
    for j, x, _, S in col:
        assert S is None and x == min(ev["e"] + Q.RIPIEGO - 1, int(M.ultimo[j]), M.n - 1)


def test_seme_7_ripetibile(M, ev5):
    r = []
    for _ in range(2):
        rng = np.random.default_rng(Q.SEME)
        ci, ei, xi, wi, *_ = Q.intervalli98(M, ev5[:150], "V6", rng=rng)
        r.append((ci.tolist(), xi.tolist()))
    assert r[0] == r[1] and Q.SEME == 7


def test_nessun_dato_dal_2025(M):
    assert M.cal[-1] <= vault.FINE_SVILUPPO
    assert all(str(d)[:4] <= "2024" for rd, ad in M.rea.values() for d in rd)
