"""Test della prova 89 su dati inventati: sigma sui 14 giorni prima, controllo che non vede la barra, ordine all'apertura, una posizione al giorno,
stop, uscita alle 15:59, mezze sedute, contrario, controllo a caso, nessun dato dal 2025."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_089 import prova as P

N = P.N_MIN
I = lambda hh, mm: hh * 60 + mm - P.APERTURA_MIN


def piatto(prezzo=100.0):
    c = np.full(N, prezzo)
    return dict(o=c.copy(), h=c + 0.01, l=c - 0.01, c=c.copy(), v=np.full(N, 1000.0))


def con_salto(da, prezzo, base=100.0):
    """Il prezzo resta base fino alla barra `da` (esclusa), poi vale `prezzo` (apertura e chiusura)."""
    g = piatto(base)
    for k in ("o", "c", "h", "l"):
        g[k][da:] = prezzo
    return g


SIG = np.full(len(P.CTRL), 0.002)


def test_controllo_delle_10_non_vede_la_barra_delle_10():
    g = piatto()
    g["c"][I(10, 0)] = 150.0; g["o"][I(10, 0)] = 150.0       # la barra delle 10:00 salta, ma il controllo delle 10:00 non la vede
    r = P.giorno(**g, Cprev=100.0, sig=SIG, p=P.Param())
    assert r is None or r["ora_in"] != 10 * 60


def test_ordine_all_apertura_della_barra_del_controllo():
    g = con_salto(I(10, 0) - 1, 101.0)                      # la barra delle 9:59 chiude a 101 (> banda), la barra delle 10:00 apre a 101,5
    g["c"][I(10, 0) - 1] = 101.0
    g["o"][I(10, 0)] = 101.5
    r = P.giorno(**g, Cprev=100.0, sig=SIG, p=P.Param(stop=False))
    assert r["verso"] == 1 and r["ora_in"] == 600 and r["ingresso"] == 101.5


def test_una_sola_posizione_al_giorno_e_uscita_alle_1559():
    g = con_salto(I(10, 0) - 1, 101.0)
    r = P.giorno(**g, Cprev=100.0, sig=SIG, p=P.Param(stop=False))
    assert r["motivo"] == "chiusura" and r["k_out"] == N - 1 and r["uscita"] == g["c"][N - 1]
    # dopo l'uscita per stop non si rientra
    g2 = con_salto(I(10, 0) - 1, 101.0)
    g2["c"][I(10, 30) - 1:] = 99.0; g2["o"][I(10, 30):] = 99.0   # sotto la banda bassa dopo lo stop: il corto non entra (gia' operato)
    r2 = P.giorno(**g2, Cprev=100.0, sig=SIG, p=P.Param())
    assert r2["verso"] == 1 and r2["motivo"] == "stop" and r2["ora_out"] == 630


def test_stop_lungo_e_massimo_fra_banda_e_vwap_e_corto_minimo():
    g = con_salto(I(10, 0) - 1, 101.0)
    # al controllo delle 10:30 il prezzo e' 100.9: sopra la banda alta (100,2) ma sotto il VWAP (vicino a 100,6): il lungo esce
    g["c"][I(10, 30) - 1] = 100.1
    r = P.giorno(**g, Cprev=100.0, sig=SIG, p=P.Param())
    U = 100.0 * (1 + 0.002)
    assert 100.1 < max(U, 100.2) and r["motivo"] == "stop"
    # corto: specchio
    gc = con_salto(I(10, 0) - 1, 99.0)
    gc["c"][I(10, 30) - 1] = 99.95
    rc = P.giorno(**gc, Cprev=100.0, sig=SIG, p=P.Param())
    assert rc["verso"] == -1 and rc["motivo"] == "stop"


def test_senza_stop_il_lungo_resta():
    g = con_salto(I(10, 0) - 1, 101.0)
    g["c"][I(10, 30) - 1] = 100.1
    r = P.giorno(**g, Cprev=100.0, sig=SIG, p=P.Param(stop=False))
    assert r["motivo"] == "chiusura"


def test_solo_lungo_ignora_le_rotture_in_basso_e_poi_puo_entrare_in_alto():
    g = con_salto(I(10, 0) - 1, 99.0)
    r = P.giorno(**g, Cprev=100.0, sig=SIG, p=P.Param(corto=False))
    assert r is None
    g["c"][I(11, 0) - 1:] = 102.0; g["o"][I(11, 0):] = 102.0
    r = P.giorno(**g, Cprev=100.0, sig=SIG, p=P.Param(corto=False, stop=False))
    assert r["verso"] == 1 and r["ora_in"] == 660


def test_contrario_e_davvero_l_opposto():
    g = con_salto(I(10, 0) - 1, 101.0)
    g["c"][I(14, 0):] = 103.0
    ops = pd.DataFrame([dict(data=pd.Timestamp("2020-03-02"), verso=1, raw=0.02)])
    gg = pd.DatetimeIndex(["2020-03-02", "2020-03-03"])
    a, b = P.serie_netta(gg, ops, segno=1.0), P.serie_netta(gg, ops, segno=-1.0)
    costo = 2 * P.LATO + P.SEC
    assert abs((a.iloc[0] + costo) + (b.iloc[0] + costo)) < 1e-15 and a.iloc[1] == 0 == b.iloc[1]


def test_sigma_usa_solo_i_14_giorni_prima():
    n = 20
    c = np.tile(np.linspace(100, 101, N), (n, 1)); o = c.copy()
    d = P.Dati(pd.bdate_range("2020-01-02", periods=n), o, o, o, c, np.ones((n, N)))
    valido = np.ones(n, bool)
    s1 = P.matrice_sigma(d, valido)
    assert np.isnan(s1[13]).all() and not np.isnan(s1[14]).any()
    c2 = c.copy(); c2[16:] *= 1.05                              # cambia il giorno 16 e i seguenti: non tocca sigma del 16
    d2 = P.Dati(d.date, d.o, d.h, d.l, c2, d.v)
    s2 = P.matrice_sigma(d2, valido)
    assert np.allclose(s1[14:17], s2[14:17], equal_nan=True) is False or np.allclose(s1[16], s2[16])
    assert np.allclose(s1[16], s2[16]) and not np.allclose(s1[17], s2[17])
    # un giorno scartato non entra nella finestra
    v2 = valido.copy(); v2[5] = False
    s3 = P.matrice_sigma(d, v2)
    assert np.isnan(s3[14]).all() and not np.isnan(s3[15]).any()


def test_giorno_valido_mezza_seduta_esclusa():
    n = 3
    c = np.full((n, N), 100.0); c[1, 210:] = np.nan             # mezza seduta (finisce alle 13:00)
    d = P.Dati(pd.bdate_range("2020-11-25", periods=n), c, c, c, c, np.ones((n, N)))
    t = P.validita(d)
    assert list(t["valido"]) == [True, False, True]
    assert not t["c_prev_ok"].iloc[2]                            # ieri senza barra 15:59: si salta


def test_controllo_a_caso_seme_7_riproducibile():
    a = np.random.default_rng(P.SEME).choice([-1.0, 1.0], size=(5, 7))
    b = np.random.default_rng(7).choice([-1.0, 1.0], size=(5, 7))
    assert (a == b).all() and P.SEME == 7 and P.N_CASO == 1000


def test_nessun_dato_dal_2025():
    from stock.ricerca import vault
    d = P.carica_minuti("SPY")
    assert pd.Timestamp(d.date[-1]) <= vault.FINE_SVILUPPO
    assert P.INIZIO == "2016-02-01" and P.FINE == "2024-12-31"
