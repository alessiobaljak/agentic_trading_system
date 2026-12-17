"""Test della prova 93 su dati sintetici (nessun dato di mercato)."""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_093 import prova as P

N, NS = 330, 41


def panel(seme=1):
    rng = np.random.default_rng(seme)
    f = rng.normal(0, 0.01, (N, 3))
    R = f @ rng.normal(1, 0.3, (3, NS)) + rng.normal(0, 0.01, (N, NS))
    R[0] = np.nan
    R[:, NS - 1] = f[:, 0]            # ultima colonna = «SPY»
    R[0, NS - 1] = np.nan
    return R, np.ones((N, NS), bool)


def test_nessun_dato_dopo_t():
    R, u = panel()
    S1, E1, B1 = P.calcola_punteggi(R, u, NS - 1, t0=260, t1=270)
    R2 = R.copy(); R2[271:] = np.random.default_rng(9).normal(0, 1, R2[271:].shape)
    S2, E2, B2 = P.calcola_punteggi(R2, u, NS - 1, t0=260, t1=270)
    assert np.allclose(S1[260:271], S2[260:271], equal_nan=True) and np.allclose(B1[260:271], B2[260:271], equal_nan=True)
    assert np.isfinite(S1[260:271]).any()


def test_soglie_articolo():
    assert (P.ENTRA, P.ESCE_L, P.ESCE_S, P.B_MAX, P.N_FATTORI, P.FIN_CORR, P.FIN_RES) == (1.25, -0.50, 0.75, 0.9672, 15, 252, 60)
    assert (P.ENTRA_4, P.ESCE_4) == (2.0, 0.50)


def test_neutralita():
    R, u = panel()
    S, E, B = P.calcola_punteggi(R, u, NS - 1, t0=260, t1=262)
    ok = np.isfinite(S[261])
    assert abs(S[261][ok & u[261]].mean()) < 0.5   # media tolta dai validi dell'universo (qui quasi tutti)


def piccolo_S():
    S = np.full((20, 3), np.nan)
    S[5, 0] = -2.0; S[6:, 0] = -1.0; S[9, 0] = 0.0      # lungo: entra a t=5, esce a t=9 (s > -0,5)
    S[5, 1] = 2.0; S[6:, 1] = 1.0                       # corto: resta (s non scende sotto 0,75)
    E = np.isfinite(S)
    for t in range(6, 20):
        S[t, 2] = np.nan
    return S, E


def test_entrata_apertura_t_piu_1_e_uscita():
    S, E = piccolo_S()
    op = np.full((20, 3), 10.0)
    Pp = P.posizioni(S, E, np.array([True] * 3), op, t0=3)
    assert Pp[5, 0] == 0 and Pp[6, 0] > 0           # decisione a t=5, in posizione dal giorno 6
    assert Pp[9, 0] > 0 and Pp[10, 0] == 0          # decisione di uscita a t=9, fuori dal giorno 10
    assert Pp[6, 1] < 0


def test_tenuta_5_giorni():
    S, E = piccolo_S()
    op = np.full((20, 3), 10.0)
    Pp = P.posizioni(S, E, np.array([True] * 3), op, tenuta=5, t0=3)
    runs, _ = P.operazioni(Pp)
    assert runs and max(b - a + 1 for _, a, b, _s in runs) <= 5


def test_corti_solo_vendibili():
    S, E = piccolo_S()
    op = np.full((20, 3), 10.0)
    Pp = P.posizioni(S, E, np.array([True, False, True]), op, t0=3)
    assert (Pp[:, 1] == 0).all()


def test_controllo_a_caso_seme_7():
    a = np.random.default_rng(P.SEME).random(5)
    b = np.random.default_rng(7).random(5)
    assert P.SEME == 7 and np.allclose(a, b)


def test_nessun_dato_dal_2025():
    s = pd.Series([0.0], index=[pd.Timestamp("2025-01-02")])
    try:
        vault.controlla_serie(s)
        assert False
    except vault.PeriodoChiuso:
        pass
