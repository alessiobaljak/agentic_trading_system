"""Test della prova 86 su dati inventati e sui dati veri (solo date): M, quota massima, ordine alla chiusura, prestito sopra 1, contanti sotto 1, placebo, controllo a caso, periodo chiuso."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_085 import prova as P85
from stock.ricerca.prova_086 import prova as P

CAL = pd.bdate_range("2019-12-02", "2020-06-30")
N = len(CAL)


def _s(v=0.0):
    return pd.Series(v, index=CAL)


def _gc():
    return np.append(1.0, np.diff(CAL.values.astype("datetime64[D]").astype(int))).astype(float)


def test_M_primo_giorno_dal_15_e_quote_sulle_finestre():
    k = P85.calendario(CAL)
    for m in k["M"]:
        assert CAL[m].day >= 15 and CAL[m - 1].day < 15
    E, lo, hi = P.quote_giorno(CAL, 1.5, 0.5)
    j = k["mesi"].index(pd.Period("2020-02"))
    assert CAL[k["M"][j]] == pd.Timestamp("2020-02-17")
    assert E[k["M"][j]] == 1.5 and E[k["M"][j] + 1] == 0.5          # A fino a M compreso, B da M+1
    assert E[k["T0"][j - 1] + 1] == 1.5 and E[k["T0"][j]] == 0.5 and E[k["T0"][j] + 1] == 1.5
    assert CAL[lo] == pd.Timestamp("2020-01-01") or lo == k["T0"][0] + 1


def test_quota_mai_sopra_1_5():
    for qa, qb in ((1.5, 0.5), (1.25, 0.75), (1.5, 1.0), (1.0, 0.5), (0.5, 1.5)):
        E, lo, hi = P.quote_giorno(CAL, qa, qb)
        assert np.nanmin(E) >= 0.5
        assert np.nanmax(E) <= P.LEVA_MAX


def test_ordine_alla_chiusura_del_giorno_scritto():
    # quota 1 fino al giorno 10, poi 1,5 dal giorno 11 (ordine alla chiusura del giorno 10), rendimento nullo, nessun tasso
    E = np.full(N, np.nan); E[5:11] = 1.0; E[11:20] = 1.5
    r = _s(0.0); c = _s(0.0); d = _s(0.0)
    s = P.simula(E, r, c, d, _gc(), 5, 19, spread=0.0)
    x = s["x"]
    assert abs(x[CAL[10]] - (-0.5 * P.LATO)) < 1e-12 and abs(x[CAL[9]]) < 1e-12 and abs(x[CAL[11]]) < 1e-12   # acquisto di 0,5 alla chiusura del giorno 10
    E2 = np.full(N, np.nan); E2[5:11] = 1.5; E2[11:20] = 1.0
    x2 = P.simula(E2, r, c, d, _gc(), 5, 19, spread=0.0)["x"]
    assert abs(x2[CAL[10]] - (-0.5 * (P.LATO + P.SEC))) < 1e-12                                              # vendita di 0,5: costo piu' tassa


def test_il_riporto_scambia_solo_la_differenza():
    E = np.full(N, 1.0); r = _s(0.0); r.iloc[0] = np.nan
    s = P.simula(E, r, _s(0.0), _s(0.0), _gc(), 1, 30)
    assert s["costo"].sum() == 0
    r2 = _s(0.01); r2.iloc[0] = np.nan
    s2 = P.simula(np.full(N, 1.5), r2, _s(0.0), _s(0.0), _gc(), 1, 30, spread=0.0)
    assert s2["costo"].iloc[5] > 0                                                                          # la quota deriva, si riporta ogni sera
    assert s2["costo"].iloc[5] < 0.01 * P.LATO * 10


def test_il_prestito_solo_sulla_parte_sopra_1():
    r = _s(0.0); r.iloc[0] = np.nan
    dff = _s(0.03); gc = _gc()
    i = 40
    x15 = P.simula(np.full(N, 1.5), r, _s(0.0), dff, gc, 1, 60)["x"]
    esatto = 0.5 * (0.03 + P.SPREAD) * gc[i] / 360
    assert abs(x15[CAL[i]] + esatto) < 1e-4                                                                  # a parte il costo del riporto, nessun'altro prestito
    x1 = P.simula(np.full(N, 1.0), r, _s(0.0), dff, gc, 1, 60)["x"]
    assert (x1.abs() < 1e-15).all()                                                                          # quota 1: niente prestito
    x05 = P.simula(np.full(N, 0.5), r, _s(0.0), dff, gc, 1, 60)["x"]
    assert (x05.abs() < 1e-15).all()                                                                         # sotto 1: niente prestito


def test_i_contanti_sotto_1_rendono_DTB3():
    r = _s(0.0); r.iloc[0] = np.nan
    c = _s(0.0002)
    x = P.simula(np.full(N, 0.5), r, c, _s(0.05), _gc(), 1, 60)["x"]
    assert abs(x.iloc[10] - 0.5 * 0.0002) < 1e-7
    x2 = P.simula(np.full(N, 1.5), r, c, _s(0.0), _gc(), 1, 60, spread=0.0)["x"]
    assert abs(x2.iloc[10]) < 1e-9                                                                           # sopra 1 nessun contante


def test_placebo_spostato_di_10_giorni():
    E1, lo1, hi1 = P.quote_giorno(CAL, 1.5, 0.5)
    E5, lo5, hi5 = P.quote_giorno(CAL, 1.5, 0.5, sposta=P.SPOSTA)
    assert lo5 == lo1 + 10
    for i in range(lo5, hi5 + 1):
        assert E5[i] == E1[i - 10]


def test_controllo_a_caso_seme_7_stessi_giorni_per_mese():
    E, lo, hi = P.quote_giorno(CAL, 1.5, 0.5)
    pos1 = np.where(E == 1.5, 1.0, 0.0)
    per = CAL.to_period("M")
    p1 = P85.caso_posizioni(pos1, CAL, np.random.default_rng(P.SEME))
    p2 = P85.caso_posizioni(pos1, CAL, np.random.default_rng(P.SEME))
    p3 = P85.caso_posizioni(pos1, CAL, np.random.default_rng(8))
    assert P.SEME == 7 and (p1 == p2).all() and not (p1 == p3).all()
    for m in pd.unique(per):
        righe = np.flatnonzero(per == m)
        assert (p1[righe] == 1).sum() == (pos1[righe] == 1).sum()


def test_nessun_dato_dopo_il_31_12_2024():
    cal, r = P85.carica()
    assert cal[-1] <= pd.Timestamp("2024-12-31")
    E, lo, hi = P.quote_giorno(cal, 1.5, 0.5, sposta=P.SPOSTA)
    assert hi <= len(cal) - 1
    d = P.tasso_dff(cal)
    assert d.index[-1] <= pd.Timestamp("2024-12-31")
