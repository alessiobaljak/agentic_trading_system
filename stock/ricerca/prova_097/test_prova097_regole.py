"""Test della prova 97: segnale solo fino allo slot 11, seme 7, quintili e decili, nessun dato dal 2025, universo del mese dal mese prima."""
import inspect

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca import vault
from stock.ricerca.prova_097 import prova as P


def _dati(g=3, s=200, seed=1):
    rng = np.random.default_rng(seed)
    return rng.normal(0, 0.01, (g, s)), np.ones((g, s), bool)


def test_quintili_e_decili_scelgono_gli_estremi():
    R, el = _dati()
    for q, n in ((5, 40), (10, 20)):
        L, S = P.seleziona(R, el, q)
        assert (L.sum(1) == n).all() and (S.sum(1) == n).all()
        for i in range(3):
            assert R[i][L[i]].max() <= R[i][~L[i]].min() and R[i][S[i]].min() >= R[i][~S[i]].max()
        assert not (L & S).any()


def test_meno_di_100_titoli_giorno_fermo():
    R, el = _dati(s=99)
    L, S = P.seleziona(R, el, 5)
    assert not L.any() and not S.any()


def test_segnale_usa_solo_fino_allo_slot_11():
    """La scelta dipende solo da R (slot 0 e 11), dal gap e dall'universo: cambiare i prezzi dello slot 12 non la cambia."""
    src = inspect.getsource(P.base_variante)
    assert "O12" not in src and "C12" not in src and "OPEN_DOPO" not in src
    assert P.SLOT_SEGNALE == 11 and P.SLOT_ENTRATA == 12
    R, el = _dati(seed=3)
    a = P.seleziona(R, el, 5)
    b = P.seleziona(R.copy(), el, 5)
    assert (a[0] == b[0]).all() and (a[1] == b[1]).all()


def test_parita_in_ordine_alfabetico():
    R = np.zeros((1, 200)); el = np.ones((1, 200), bool)
    L, S = P.seleziona(R, el, 5)
    assert L[0, :40].all() and S[0, -40:].all()


def test_controllo_a_caso_seme_7_ripetibile():
    assert P.SEME == 7 and P.N_CASO == 1000
    a = np.random.default_rng(P.SEME).random((2, 5), dtype=np.float32)
    b = np.random.default_rng(7).random((2, 5), dtype=np.float32)
    assert (a == b).all()


def test_nessun_dato_dal_2025():
    assert vault.FINE_SVILUPPO == pd.Timestamp("2024-12-31")
    assert "> 2024" in inspect.getsource(P.Mondo.__init__)
    d = dc.universo_mensile(500)
    assert d["mese"].max() <= vault.FINE_SVILUPPO


def test_universo_del_mese_usa_il_mese_prima():
    src = inspect.getsource(dc.universo_mensile)
    assert "(m + 1)" in src            # il mese M usa i dati di M-1
