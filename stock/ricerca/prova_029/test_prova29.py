"""Controlli dello sguardo nel futuro della prova 29, su dati finti (nessun dato vero). Lancio: python3 -m pytest stock/ricerca/prova_029/test_prova29.py -q"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import fabbrica as fb
from stock.ricerca.prova_029 import combinazione as cb

T, N = 900, 120
SETT = np.arange(N) % 8


def taglia(p, n):
    return fb.Pannello(date=p.date[:n], simboli=p.simboli, O=p.O[:n], C=p.C[:n], V=p.V[:n], ammessi=p.ammessi[:n], top100=p.top100[:n],
                       spy=p.spy[:n])


def pannello(seme=1):
    rng = np.random.default_rng(seme)
    r = rng.normal(0.0003, 0.02, (T, N))
    C = 50 * np.cumprod(1 + r, 0)
    date = pd.bdate_range("2016-01-04", periods=T)
    amm = np.ones((T, N), bool); amm[:64] = False
    top = np.zeros((T, N), bool); top[:, :100] = True
    return fb.Pannello(date=date, simboli=np.array([f"S{i}" for i in range(N)]), O=C.copy(), C=C, V=np.full_like(C, 1e6),
                       ammessi=amm, top100=top, spy=100 * np.cumprod(1 + rng.normal(0.0004, 0.01, T)))


SEGNALI = {"rimbalzo5": lambda p: -fb._roll(p.r(), 5, "sum"), "vol63": lambda p: -fb._roll(p.r(), 63, "std")}


def catena(p, segnali, modello, banda=False):
    X, ok, _ = cb.prepara(p, segnali, SETT)
    sc, _ = cb.punteggi(p, X, ok, modello)
    return sc, cb.pesi_portafoglio(sc, p, SETT, banda)


def test_giorni_di_addestramento_mai_oltre_R_meno_21():
    righe = np.full(T, 100)
    for R in (600, 700, 899):
        gs = cb.giorni_addestramento(R, righe)
        assert gs.max() + cb.ORIZZONTE <= R - 1          # il bersaglio dell'ultimo giorno usa chiusure solo fino a R-1
        assert gs.max() <= R - 22


def test_bersaglio_usa_solo_chiusure_fino_a_s_piu_21():
    p = pannello(); X, ok, _ = cb.prepara(p, SEGNALI, SETT)
    y1 = cb.bersaglio(p, ok)
    C2 = p.C.copy(); C2[400 + 22:] *= 7.0                     # cambio tutto cio' che sta dopo s+21 per s=400
    p2 = fb.Pannello(date=p.date, simboli=p.simboli, O=p.O, C=C2, V=p.V, ammessi=p.ammessi, top100=p.top100, spy=p.spy)
    y2 = cb.bersaglio(p2, ok)
    assert np.allclose(y1[:401], y2[:401], equal_nan=True)


def test_il_futuro_non_cambia_il_passato_tutti_e_tre_i_modelli():
    pieno = pannello()
    tagliato = taglia(pieno, 800)
    for mod in ("a", "b", "c"):
        for banda in (False, True):
            s1, w1 = catena(pieno, SEGNALI, mod, banda)
            s2, w2 = catena(tagliato, SEGNALI, mod, banda)
            assert np.allclose(s1[:800], s2, equal_nan=True, atol=1e-6), mod
            assert np.allclose(w1[:800], w2, atol=1e-9), (mod, banda)
            assert np.abs(w2).sum() > 0                         # il test non e' vuoto


def sharpe_di(p, segnali, mod):
    sc, W = catena(p, segnali, mod)
    return es.sharpe(cb.simula_pesi(W, p)["senza_costi"])


def test_segnale_finto_uguale_al_futuro_crolla_se_spostato_nel_passato():
    p = pannello()
    futuro = lambda q: np.vstack([q.r()[1:], np.full((1, q.C.shape[1]), np.nan)])    # r(t+1): sguardo nel futuro voluto
    passato = lambda q: q.r()                                                            # lo stesso segnale spostato di un giorno indietro
    sf = sharpe_di(p, {"f": futuro}, "a")
    sp = sharpe_di(p, {"f": passato}, "a")
    assert sf > 10, sf                       # il motore, con un segnale che vede il futuro, lo mostra
    assert abs(sp) < 3, sp                   # spostato di un giorno nel passato: sparisce
    assert sf > 5 * abs(sp)


def test_mezzo_capitale_per_lato():
    p = pannello(); sc, W = catena(p, SEGNALI, "a")
    g = np.abs(W).sum(1) > 0
    assert g.sum() > 100
    assert np.allclose(W[g].clip(0).sum(1), 0.5) and np.allclose((-W[g]).clip(0).sum(1), 0.5)
