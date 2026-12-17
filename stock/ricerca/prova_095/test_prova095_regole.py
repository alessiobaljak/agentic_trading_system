"""Controlli delle regole della prova 95 (VERIFICA.md)."""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_095 import prova as P


def _dati():
    cal, ch, ap = P.carica()
    R = np.vstack([np.full(len(P.ASSET), np.nan), ch.to_numpy(float)[1:] / ch.to_numpy(float)[:-1] - 1])
    return cal, ch, ap, R


def test_pesi_usano_solo_dati_fino_alla_chiusura():
    cal, ch, ap, R = _dati()
    sig = P.segnali(cal)
    s = sig[10]
    W, L = P.piano(R, sig[:11], "V1")
    R2 = R.copy()
    R2[s + 1:] = np.random.default_rng(1).normal(0, 0.05, R2[s + 1:].shape)
    W2, L2 = P.piano(R2, sig[:11], "V1")
    assert np.allclose(W, W2) and np.allclose(L, L2)
    Wp, _ = P.piano(R, sig[:11], "V2")
    Wp2, _ = P.piano(R2, sig[:11], "V2")
    assert np.allclose(Wp, Wp2)


def test_leva_costa_tasso_piu_spread():
    cal, ch, ap, R = _dati()
    sig = P.segnali(cal)
    c = contanti_giornalieri(cal)
    ch0, ap0 = ch.copy(), ap.copy()
    for col in ch0.columns:
        ch0[col] = 100.0
        ap0[col] = 100.0
    W = np.zeros((1, len(sig), len(P.ASSET)))
    W[0, :, 0] = 1.0
    L = np.full((1, len(sig)), 2.0)
    x, costi, t0, ordini, fin = P.simula(W, L, sig, ch0, ap0, c)
    giorno = t0 + 5
    assert not ordini[0, giorno - t0]
    atteso = -(2.0 - 1) * (c.iloc[giorno] + P.SPREAD_LEVA / P.GIORNI)
    assert abs(x[0, giorno - t0] - atteso) < 1e-6  # la leva deriva di poco con i costi dei giorni prima


def test_seme_del_controllo_e_7():
    assert P.SEME == 7
    a = np.random.default_rng(P.SEME).permutation(np.arange(4))
    b = np.random.default_rng(7).permutation(np.arange(4))
    assert (a == b).all()


def test_nessun_dato_dal_2025():
    cal, ch, ap, R = _dati()
    assert cal.max() <= vault.FINE_SVILUPPO and ch.index.max() <= vault.FINE_SVILUPPO
    assert cal[P.segnali(cal)[-1]] < pd.Timestamp("2024-12-31")
