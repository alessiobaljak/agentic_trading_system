"""Test della prova 96: modello del mese solo sui giorni fino al segnale, probabilita' filtrate (non lisciate), ordine all'apertura dopo, seme 7, niente dal 2025."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_096 import prova as P


def _r(n=700, seed=1):
    g = np.random.default_rng(seed)
    v = np.where((np.arange(n) // 120) % 2 == 0, 0.5, 2.5)
    return g.normal(0, v)


def test_il_modello_del_mese_usa_solo_i_giorni_fino_al_segnale():
    r = _r()
    i0 = 599
    a = P.segnale_hmm(r, i0, 400, 2)
    r2 = r.copy(); r2[i0 + 1:] = 50.0                      # il futuro cambia: il segnale no
    assert P.segnale_hmm(r2, i0, 400, 2) == a
    r3 = r.copy(); r3[:i0 - 399] = 50.0                    # prima della finestra: nessun effetto
    assert P.segnale_hmm(r3, i0, 400, 2) == a


def test_probabilita_filtrate_non_lisciate():
    r = _r(500)
    X = P.variabili(r)
    m, ordine = P.stima(X, 2)
    p = P.filtrata(m, X)
    X2 = X.copy(); X2[300:] += 5.0                          # cambiare il futuro non cambia le probabilita' fino a 299
    assert np.allclose(P.filtrata(m, X2)[:300], p[:300])
    liscia = m.predict_proba(X)
    assert not np.allclose(p, liscia)                       # la lisciata guarda avanti: e' diversa
    assert np.allclose(p.sum(axis=1), 1.0)


def test_due_giorni_di_fila():
    t = P.PESO["V1"]
    assert P.aggiorna((1.0, 0.0), 1, 1, t) == (0.0, 0.0)
    assert P.aggiorna((1.0, 0.0), 0, 1, t) == (1.0, 0.0)    # un giorno solo: resta


def test_la_posizione_entra_all_apertura_dopo():
    cal = pd.bdate_range("2020-01-01", periods=10)
    pos = P.posizioni(cal, {3: (1, 1)}, P.PESO["V1"], iniziale=(1.0, 0.0))
    assert pos[3, 0] == 1.0 and pos[4, 0] == 0.0           # segnale a riga 3: cambia dall'apertura di riga 4
    n = 10
    rn = np.zeros((n, 2)); ri = np.zeros((n, 2)); ri[4, 0] = 0.1; rn[4, 0] = 0.05
    x, _, _ = P.serie_conto(pos, rn, ri, np.zeros(n), np.array([1.0, 0.0]))
    assert x[4] == pytest.approx(0.05 - (P.COMM + P.SCARTO["SPY"]))   # notte con SPY, giorno fuori, costo di vendita all'apertura


def test_seme_e_periodo():
    assert P.SEME == 7 and P.N_CASO == 1000 and P.SPOSTA_MIN == 63
    assert P.FINE == "2024-12-31"
    spy, tlt = P.carica()
    assert spy.index.max() <= vault.FINE_SVILUPPO and tlt.index.max() <= vault.FINE_SVILUPPO
