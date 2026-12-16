"""Test della prova 75 su dati inventati: il valore FRED usato e' quello del giorno prima; ordine all'apertura del giorno dopo; soglia sul lato giusto;
il placebo usa il regime di 252 giorni prima; la leva paga DFF+1% solo sopra 1."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_075 import prova as P

N = 900
CAL = pd.bdate_range("2006-01-02", periods=N)


def _spy(r=0.0):
    c = 100 * np.cumprod(1 + np.full(N, r))
    return pd.DataFrame({"Open": c, "Close": c, "AdjClose": c}, index=CAL)


def test_il_valore_del_giorno_non_entra():
    dff = pd.Series(1.0, index=CAL)
    a0 = P.medie21(dff)
    dff2 = dff.copy()
    dff2.iloc[300] = 100.0
    a = P.medie21(dff2)
    assert a.iloc[300] == a0.iloc[300]                  # il giorno 300 non vede il suo valore
    assert a.iloc[301] > a0.iloc[301]                   # il giorno dopo si


def test_finestre_e_soglia():
    dff = pd.Series(0.0, index=CAL)
    dff.iloc[400:] = 0.5
    D = P.D_serie(dff, 126)
    assert abs(D.iloc[425] - 0.5) < 1e-9
    assert np.isnan(D.iloc[100])
    assert not P.rialzo(0.10) and P.rialzo(0.11) and not P.rialzo(-0.5)
    dff2 = pd.Series(0.0, index=CAL)
    dff2.iloc[400:] = 0.10
    assert not P.rialzo(P.D_serie(dff2, 126)).iloc[430]
    dff3 = pd.Series(0.0, index=CAL)
    dff3.iloc[400:] = 0.11
    assert P.rialzo(P.D_serie(dff3, 126)).iloc[430]


def test_quote_variante_3_lato_giusto():
    for passo, atteso in ((-0.30, 1.5), (-0.25, 1.5), (0.0, 1.0), (0.25, 1.0), (0.30, 0.5)):
        dff = pd.Series(0.0, index=CAL)
        dff.iloc[400:] = passo
        q = P.quote_decisioni("V3", dff)["q"]
        assert q.iloc[440] == atteso, (passo, q.iloc[440])


def test_ordine_all_apertura_del_giorno_dopo():
    dff = pd.Series(0.0, index=CAL)
    dff.iloc[500:] = 1.0
    quote = P.quote_decisioni("V1", dff)
    c = pd.Series(0.0, index=CAL)
    s = P.simula(CAL, _spy(0.0), None, dff, c, quote)
    cambio = s["cambi"][0]
    fm = [CAL[i] for i in P.fine_mese(CAL)]
    prec = CAL[list(CAL).index(cambio) - 1]
    assert prec in fm
    assert s["ordini"][cambio][0] == quote["q"].loc[prec]
    assert s["q"].loc[cambio] == 0.0 and s["q"].loc[prec] == 1.0


def test_parte_notturna_con_quota_vecchia_e_giornata_con_la_nuova():
    dff = pd.Series(0.0, index=CAL)
    dff.iloc[500:] = 1.0
    c = pd.Series(0.0, index=CAL)
    quote = P.quote_decisioni("V1", dff)
    cambio = P.simula(CAL, _spy(0.0), None, dff, c, quote)["cambi"][0]
    j = list(CAL).index(cambio)
    sp = _spy(0.0)
    sp.loc[CAL[j], "Open"] = sp.loc[CAL[j - 1], "Close"] * 1.02
    sp.loc[CAL[j], "Close"] = sp.loc[CAL[j], "Open"] * 0.97
    sp.loc[CAL[j], "AdjClose"] = sp.loc[CAL[j], "Close"]
    s = P.simula(CAL, sp, None, dff, c, quote)
    # notte con quota vecchia (1): +2%; giornata con quota nuova (0): niente; costo 0,07% sul valore venduto
    assert abs(s["rend"].loc[cambio] - (0.02 - P.COSTO_LATO)) < 1e-9


def test_placebo_usa_il_regime_di_252_giorni_prima():
    dff = pd.Series(0.0, index=CAL)
    dff.iloc[500:] = 1.0
    q1 = P.quote_decisioni("V1", dff)["q"]
    q6 = P.quote_decisioni("V6", dff)["q"]
    for i in (700, 750, 800):
        assert q6.iloc[i] == q1.iloc[i - 252]
    assert np.isnan(q6.iloc[300])


def test_la_leva_paga_dff_piu_uno_solo_sopra_uno():
    dff = pd.Series(2.0, index=CAL)
    c = pd.Series(0.0, index=CAL)
    spy = _spy(0.0)
    for q, atteso in ((1.5, -0.5 * (0.02 + 0.01) / 252), (1.0, 0.0), (0.5, 0.0)):
        s = P.simula(CAL, spy, None, dff, c, pd.DataFrame({"q": q, "w": 0.0}, index=CAL))
        assert abs(s["rend"].iloc[10] - atteso) < 1e-12, (q, s["rend"].iloc[10])
    c2 = pd.Series(0.0001, index=CAL)
    s = P.simula(CAL, spy, None, dff, c2, pd.DataFrame({"q": 0.5, "w": 0.0}, index=CAL))
    assert abs(s["rend"].iloc[10] - 0.5 * 0.0001) < 1e-12           # sotto 1 i contanti rendono
    s = P.simula(CAL, spy, None, dff, c2, pd.DataFrame({"q": 1.5, "w": 0.0}, index=CAL))
    assert abs(s["rend"].iloc[10] + 0.5 * 0.03 / 252) < 1e-12       # sopra 1 niente contanti, solo il prestito


def test_variante_5_conta_i_segni():
    dff = pd.Series(0.0, index=CAL)
    dff.iloc[600:] = 1.0
    q = P.quote_decisioni("V5", dff)["q"]
    assert q.iloc[630] == 0.0
    assert q.iloc[500] == 1.0
