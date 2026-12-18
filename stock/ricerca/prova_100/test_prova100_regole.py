"""Controlli della prova 100: python3 -m pytest stock/ricerca/prova_100/test_prova100_regole.py -q"""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_100 import prova as P

CAL = pd.DatetimeIndex(["2024-03-04", "2024-03-05", "2024-03-06", "2024-03-07", "2024-03-08", "2024-03-11"])  # lunedi' ... lunedi'


def ny(s):
    return P._ny(s)


def test_conto_prima_delle_9_30_di_new_york():
    # 12:00 UTC di marzo 2024 (ora legale dal 10 marzo: prima UTC-5) = 7:00 a New York -> prima delle 9:30 -> R = 5 marzo
    assert P.giorno_conto(ny("2024-03-05T12:00:00Z"), "2024-03-05", CAL) == 1
    # 14:30 UTC = 9:30 a New York: non e' prima delle 9:30 -> fuori (R sarebbe il giorno dopo ma l'accettazione e' in seduta)
    assert P.giorno_conto(ny("2024-03-05T14:30:00Z"), "2024-03-05", CAL) == -1
    # 14:29:59 UTC = 9:29:59
    assert P.giorno_conto(ny("2024-03-05T14:29:59Z"), "2024-03-05", CAL) == 1
    # durante la seduta e dopo la chiusura: 18:00 UTC = 13:00 in seduta -> fuori
    assert P.giorno_conto(ny("2024-03-05T18:00:00Z"), "2024-03-05", CAL) == -1
    # dopo le 16:00 (21:30 UTC = 16:30) del 5 marzo -> R = 6 marzo
    assert P.giorno_conto(ny("2024-03-05T21:30:00Z"), "2024-03-05", CAL) == 2
    # venerdi' sera e sabato -> lunedi' 11
    assert P.giorno_conto(ny("2024-03-08T22:00:00Z"), "2024-03-08", CAL) == 5
    assert P.giorno_conto(ny("2024-03-09T15:00:00Z"), "2024-03-09", CAL) == 5


def test_orario_solo_prima_9_30():
    for ts in ("2024-03-05T12:00:00Z", "2024-03-05T21:30:00Z", "2024-03-09T15:00:00Z", "2024-03-06T11:10:00Z"):
        t = ny(ts)
        r = P.giorno_conto(t, t.strftime("%Y-%m-%d"), CAL)
        assert r >= 1 and t < CAL[r] + pd.Timedelta(hours=9, minutes=30) and t >= CAL[r - 1] + pd.Timedelta(hours=16)


class _M:
    n = 4
    cal = pd.date_range("2024-03-04", periods=4, freq="D")
    INS = np.ones((4, 3), bool)
    VEND = np.array([True, True, False])
    O0 = np.array([[110.0, 90.0, 120.0]] * 4)
    C0 = np.array([[111.0, 89.0, 119.0]] * 4)
    O1 = np.array([[111.5, 89.5, 119.5]] * 4)
    C12 = np.array([[120.0, 80.0, 110.0]] * 4)
    O12 = np.array([[115.0, 85.0, 115.0]] * 4)
    PREV = np.array([[100.0, 100.0, 100.0]] * 4)
    sp_O0 = np.full(4, 100.0)
    sp_C0 = np.full(4, 100.0)
    sp_O1 = np.full(4, 100.0)
    sp_O12 = np.full(4, 101.0)
    sp_C12 = np.full(4, 102.0)
    sp_prev = np.full(4, 100.0)


def _ev():
    return pd.DataFrame({"r": [1, 1, 1], "j": [0, 1, 2]})


def test_conferma_usa_solo_la_barra_9_30_e_entrata_a_open_10():
    ev = _ev()
    S, Cc = P.segnali(_M, ev)
    assert np.allclose(S, [0.10, -0.10, 0.20])          # apertura 9:30 su chiusura di ieri (SPY invariato)
    assert np.allclose(Cc, [111 / 110 - 1, 89 / 90 - 1, 119 / 120 - 1])  # solo barra 9:30: Close/Open
    x = P.scegli(_M, ev, S, Cc, "V2")
    # la 3a azione ha C negativo con S positivo: non entra; la 2a e' corta ma vendibile; la 1a lunga
    assert list(x["j"]) == [0, 1]
    ret, _, _ = P.matrici_ritorno(_M, "B")
    assert np.isclose(ret[1, 0], 120 / 111.5 - 1)        # entrata all'Open della barra 10:00, non alle 9:30


def test_corto_non_vendibile_non_entra_e_senza_conferma():
    ev = _ev()
    ev["j"] = [2, 2, 2]
    S = np.array([-0.2, -0.2, -0.2]); Cc = np.array([-0.01, -0.01, -0.01])
    assert len(P.scegli(_M, ev, S, Cc, "V2")) == 0      # corto su un titolo non vendibile
    S2, C2 = P.segnali(_M, _ev())
    assert len(P.scegli(_M, _ev(), S2, np.array([-0.01, 0.01, -0.01]), "V5")) == 3  # senza conferma entrano tutti (il corto e' vendibile)
    x3 = P.scegli(_M, _ev(), S2, np.array([0.001, -0.001, 0.02]), "V3")
    assert len(x3) == 1                                  # |C| >= 0,5% e stesso segno: solo la terza... (S>0, C=+2%)


def test_copertura_spy_pari_in_dollari():
    r = np.array([1, 1])
    d = np.array([1, -1])
    out = P.conti_giorno(_M, r, d, np.array([0.01, 0.01]), np.full(4, 0.02))
    assert abs(out["esp"].iloc[1]) < 1e-12               # lungo 5% e corto 5%: SPY zero
    out = P.conti_giorno(_M, np.array([1]), np.array([1]), np.array([0.01]), np.full(4, 0.02))
    assert np.isclose(out["lordo"].iloc[1], 0.05 * 0.01 - 0.05 * 0.02)
    assert out["prest_2"].iloc[1] > 0                    # SPY venduto paga il prestito


def test_tetto_100_per_lato():
    r = np.zeros(40, int) + 1
    d = np.ones(40)
    out = P.conti_giorno(_M, r, d, np.zeros(40), np.zeros(4))
    assert np.isclose(out["valore"].iloc[1], 1.0)         # 40 x 5% = 200% ridotto al 100%


def test_seme_e_periodo():
    assert P.SEME == 7 and P.N_CASO == 1000 and P.N_SCONTO == 10
    from stock.ricerca import vault
    assert vault.FINE_SVILUPPO == pd.Timestamp("2024-12-31")
    src = open(P.__file__, encoding="utf-8").read()
    assert 'int(f.name[4:8]) > 2024' in src and "vault.taglia" in src


def test_caso_riproducibile():
    rng1, rng2 = np.random.default_rng(P.SEME), np.random.default_rng(P.SEME)
    assert np.allclose(rng1.random(5), rng2.random(5))
