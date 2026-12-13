"""Test piccoli del motore della prova 28. Lancio: python3 -m pytest stock/ricerca/prova_028/test_motore.py -q"""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_028 import motore as mo, griglia as gr


def test_costi_a_mano_un_solo_ordine():
    R = np.zeros((4, 2)); R[2, 0] = 0.10
    cal = np.array([0, 1, 1, 1.0])
    sp = np.array([0.001, 0.002])
    r = mo.simula(R, {1: np.array([0.5, -0.5])}, sp, cal)
    # giorno 1: ordine da zero, costo = 0.5*0.001 + 0.5*0.002 + SEC su 0.5 (vendita del corto)
    c1 = 0.5 * 0.001 + 0.5 * 0.002 + mo.TASSA_SEC * 0.5
    assert r["inizio"] == 1 and r["netta"][0] == pytest.approx(-c1)
    # giorno 2: +10% sul lungo da 0.5 = +0.05; prestito 3%/365 su 0.5 (1 giorno)
    assert r["senza_costi"][1] == pytest.approx(0.05)
    assert r["costi"][1] == pytest.approx(0.03 / 365 * 0.5)
    # deriva: il lungo vale 0.55/1.05, il corto 0.5/1.05
    assert r["esposizione"][2] == pytest.approx((0.55 + 0.5) / 1.05)


def test_ribilancio_paga_solo_il_valore_cambiato():
    R = np.zeros((5, 1)); R[2, 0] = 0.10
    cal = np.ones(5)
    w0, w1 = np.array([1.0]), np.array([1.0])
    r = mo.simula(R, {1: w0, 3: w1}, np.array([0.001]), cal)
    # al giorno 3 il peso e' gia' 1.0 (un solo fondo): nessun valore cambiato, costo zero
    assert r["costi"][2] == pytest.approx(0.0, abs=1e-12)
    assert r["scambio"][2] == pytest.approx(0.0, abs=1e-12)


def test_peso_su_fondo_senza_prezzo_e_errore():
    R = np.zeros((4, 1)); R[2, 0] = np.nan
    with pytest.raises(RuntimeError):
        mo.simula(R, {1: np.array([1.0])}, np.array([0.0]), np.ones(4))


def test_classifica_pari_e_lungo():
    s = np.arange(17, dtype=float)       # il fondo 16 e' il migliore
    w = mo.pesi_da_classifica(s, 3, "pari")
    assert w[16] == w[15] == w[14] == pytest.approx(0.5 / 3) and w[0] == w[1] == w[2] == pytest.approx(-0.5 / 3)
    assert w.sum() == pytest.approx(0.0) and np.abs(w).sum() == pytest.approx(1.0)
    w = mo.pesi_da_classifica(s, 5, "lungo")
    assert w.sum() == pytest.approx(1.0) and (w < 0).sum() == 0
    s[3] = np.nan
    assert mo.pesi_da_classifica(s, 3, "pari") is None


def test_calendario_mensile():
    d = pd.DatetimeIndex(["2020-01-30", "2020-01-31", "2020-02-03", "2020-02-04", "2020-03-02"])
    assert mo.giorni_ordine_mensili(d) == [2, 4]


def test_rendimento_su_finestra():
    A = np.array([[100.0], [110.0], [121.0], [133.1]])
    assert mo.rend(A, 2, 0)[3, 0] == pytest.approx(133.1 / 110 - 1)
    assert mo.rend(A, 3, 1)[3, 0] == pytest.approx(121 / 100 - 1)
    assert np.isnan(mo.rend(A, 3, 0)[2, 0])


def _pannello_finto(T=600, seed=3):
    rng = np.random.default_rng(seed)
    date = pd.bdate_range("1996-03-18", periods=T)
    n = len(mo.SIMBOLI)
    r = rng.normal(0.0003, 0.01, (T, n)); r[0] = 0
    A = 100 * np.cumprod(1 + r, axis=0)
    O = A * (1 + rng.normal(0, 0.002, (T, n)))
    # TLT, IEF e GLD nascono dopo
    A[:300, mo.I_TLT] = np.nan; A[:300, mo.I_IEF] = np.nan; A[:300, mo.I_GLD] = np.nan
    O[:300, [mo.I_TLT, mo.I_IEF, mo.I_GLD]] = np.nan
    return mo.Pannello.da_matrici(date, A, O, np.ones_like(A))


def test_nessuno_sguardo_nel_futuro():
    """La serie di ogni variante calcolata con i dati fino a T0 e' identica alla stessa serie calcolata con tutti i dati, fino a T0."""
    P = _pannello_finto(900)
    T0 = 700
    Pt = mo.Pannello.da_matrici(P.date[:T0], P.A[:T0], P.O[:T0], P.V[:T0])
    scelte = {}
    for v in gr.griglia():
        scelte.setdefault(v["famiglia"][0], []).append(v)
    provate = 0
    for fam, lista in scelte.items():
        for v in lista[:: max(1, len(lista) // 3)]:
            try:
                a = mo.variante(P, v)
            except Exception:
                continue          # variante senza abbastanza dati nel pannello finto
            i0 = a["inizio"]
            if i0 >= T0 - 2:
                continue
            b = mo.variante(Pt, v)
            n = T0 - i0 - 1       # l'ultimo giorno del pannello corto puo' mancare di una notte (F)
            assert b["inizio"] == i0
            assert np.allclose(a["netta"][:n], b["netta"][:n], atol=1e-12), v["nome"]
            provate += 1
    assert provate >= 15


def test_famiglia_F_a_mano():
    date = pd.bdate_range("2020-01-01", periods=5)
    n = len(mo.SIMBOLI)
    A = np.full((5, n), 100.0); O = np.full((5, n), 100.0)
    A[:, mo.I_SPY] = [100, 101, 100, 100, 100]            # giorno 1: SPY +1%
    j = mo.SIMBOLI.index("EWJ")
    A[:, j] = 100; O[2, j] = 100.5                          # notte dopo il giorno 1: +0,5% su EWJ
    P = mo.Pannello.da_matrici(date, A, O, np.ones_like(A))
    r = mo.simula_F(P, ["EWJ"], "rend_spy", 0.0, "lungo")
    # t=1 (SPY +1% > 0): entra, il guadagno e' assegnato al giorno 2
    k = 2 - r["inizio"]
    assert r["senza_costi"][k] == pytest.approx(0.005)
    costo = 2 * 0.0005 + mo.TASSA_SEC
    assert r["netta"][k] == pytest.approx(0.005 - costo)
    # t=2: SPY −0,99% non supera la soglia: fuori
    assert r["esposizione"][3 - r["inizio"]] == 0.0
