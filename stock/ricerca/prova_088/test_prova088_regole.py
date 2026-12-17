"""Test della prova 88 su dati inventati e sui dati veri (solo date e righe): T-5, ordine alla chiusura, T0 di dicembre, placebo, controllo a caso, interessi, periodo chiuso."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_088 import prova as P

CAL = pd.bdate_range("2019-12-02", "2020-06-30")


def _r(val=0.0):
    return pd.Series(val, index=CAL)


def test_T_meno_5_conta_giorni_di_borsa():
    k = P.calendario(CAL)
    j = k["mesi"].index(pd.Period("2020-02"))
    t0 = k["T0"][j]
    assert CAL[t0] == pd.Timestamp("2020-02-28")
    a, b = [w for w in P.finestre("V1", CAL) if w[1] == t0][0]
    assert a == t0 - 5 and b == t0
    assert CAL[a + 1] == CAL[t0 - 4]                                   # il primo giorno di rendimento e' T-4
    a3, b3 = [w for w in P.finestre("V3", CAL) if w[1] == t0][0]
    assert a3 == t0 - 3
    a4, b4 = [w for w in P.finestre("V4", CAL) if w[0] == t0 - 5][0]
    assert b4 == t0 + 2                                                # secondo giorno di borsa dopo T0


def test_ordine_alla_chiusura_del_giorno_scritto():
    n = len(CAL)
    pos = P.posizione([(10, 14)], n)
    assert pos[10] == 0 and pos[11] == 1 and pos[14] == 1 and pos[15] == 0
    r = _r(0.0); r.iloc[11] = 0.01; r.iloc[10] = 0.5; r.iloc[15] = 0.5; r.iloc[0] = np.nan
    x = P.simula(pos, r, _r(0.0))["x"]
    assert abs(x[CAL[11]] - 0.01) < 1e-12 and abs(x[CAL[15]]) < 1e-12
    assert abs(x[CAL[10]] - (0 - P.LATO)) < 1e-12                     # acquisto alla chiusura del 10
    assert abs(x[CAL[14]] - (0 - P.LATO - P.SEC)) < 1e-12             # vendita alla chiusura del 14


def test_l_ultima_chiusura_dell_anno_e_T0_di_dicembre():
    cal, r, rc = P.carica()
    k = P.calendario(cal)
    for t in k["T0"]:
        if cal[t].month == 12:
            assert t == len(cal) - 1 or cal[t + 1].year == cal[t].year + 1
    assert cal[k["T0"][-1]] == pd.Timestamp("2024-12-31")
    d = [a for a, b in P.finestre("V1", cal) if cal[b] == pd.Timestamp("2023-12-29")]
    assert d, "T0 di dicembre 2023 e' l'ultima chiusura del 2023"


def test_placebo_spostato_di_10_giorni():
    f1 = P.finestre("V1", CAL)
    f5 = P.finestre("V5", CAL, P.SPOSTA)
    d = {a: b for a, b in f1}
    assert len(f5) <= len(f1)
    for a, b in f5:
        assert d[a - 10] == b - 10


def test_controllo_a_caso_seme_7_cinque_giorni_consecutivi_per_mese():
    p1 = P.caso_posizioni(CAL, np.random.default_rng(7))
    p2 = P.caso_posizioni(CAL, np.random.default_rng(7))
    p3 = P.caso_posizioni(CAL, np.random.default_rng(8))
    assert (p1 == p2).all() and not (p1 == p3).all()
    per = CAL.to_period("M")
    for m in pd.unique(per):
        righe = np.flatnonzero(per == m)
        assert (p1[righe] == 1).sum() == 5
        assert (np.diff(np.flatnonzero(p1[righe] == 1)) == 1).all()


def test_interessi_dentro_adjclose_e_nessun_dato_dopo_il_31_12_2024():
    cal, r, rc = P.carica()
    assert cal[-1] <= pd.Timestamp("2024-12-31") and len(cal) == 5645
    dist = (r["IEF"] - rc["IEF"]).dropna()
    assert (dist > 0.0003).sum() > 100                                # il giorno dello stacco AdjClose rende piu' di Close
    assert dist.sum() > 0.1                                           # nei 22 anni gli interessi pagati sono molti punti
    for v in P.ETF:
        for a, b in P.finestre(v, cal, P.SPOSTA if v == "V5" else 0):
            assert b <= len(cal) - 1
    assert (r["SPY"].index == cal).all()
