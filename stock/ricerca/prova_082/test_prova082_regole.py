"""Test della prova 82 su dati inventati: ordine all'apertura dopo t; il segno non vede i giorni dopo t; il placebo usa il voto di 252 giorni prima;
il corto paga il prestito; quote a passi di 1/6."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_082 import prova as P

N = 700
CAL = pd.bdate_range("2006-01-02", periods=N)


def _adj(sec_ritorni: dict, base=0.0):
    d = {}
    for s in P.SETTORI + P.DIFENSIVI:
        r = sec_ritorni.get(s, base)
        d[s] = 100 * np.cumprod(1 + np.full(N, r))
    return pd.DataFrame(d, index=CAL)


def _spy(r_on=0.0, r_id=0.0):
    c = np.zeros(N); o = np.zeros(N); p = 100.0
    for i in range(N):
        o[i] = p * (1 + r_on); c[i] = o[i] * (1 + r_id); p = c[i]
    return pd.DataFrame({"Open": o, "Close": c, "AdjClose": c}, index=CAL)


def test_il_segno_non_vede_dopo_t():
    adj = _adj({}, base=0.001)
    s0 = P.segni(adj, 21)
    adj2 = adj.copy()
    adj2.iloc[400:, :] = adj2.iloc[400:, :] * 0.5          # crollo dal giorno 400
    s = P.segni(adj2, 21)
    assert (s.iloc[399] == s0.iloc[399]).all()             # il giorno 399 non vede il crollo
    assert (s.iloc[400] < 0).all()
    assert np.isnan(P.segni(adj, 21).iloc[10]).all()


def test_zero_e_negativo_sono_meno():
    adj = _adj({}, base=0.0)
    assert (P.segni(adj, 21).iloc[100] == -1).all()


def test_quote_a_passi_di_un_sesto():
    adj = _adj({}, base=-0.001)
    for k, s in enumerate(P.SETTORI):
        adj[s] = 100 * np.cumprod(1 + np.full(N, 0.001))
        q = P.quota_positivi(adj, P.SETTORI, 21).iloc[100]
        assert abs(q - (k + 1) / 6) < 1e-12
    assert abs(P.quota_voto(adj, P.SETTORI, 21).iloc[100] - 1.0) < 1e-12
    adj3 = _adj({"XLE": 0.001, "XME": -0.001}, base=-0.001)
    assert P.quota_positivi(adj3, P.DUE, 21).iloc[100] == 0.5
    assert P.quota_voto(adj3, P.SETTORI, 21).iloc[100] == (1 - 5) / 6


def test_ordine_all_apertura_dopo_t():
    adj = _adj({}, base=0.001)
    q = P.quote_variante("V1", adj)
    fm = [i for i in P.fine_mese(CAL) if np.isfinite(q.iloc[i])]
    i = fm[2]
    # SPY: la notte -1%, il giorno +1%; quota decisa a i vale dall'apertura di i+1
    spy = _spy(r_on=-0.01, r_id=0.01)
    c = pd.Series(0.0, index=CAL)
    qd = pd.Series(np.nan, index=CAL); qd.iloc[fm[0]] = 0.0; qd.iloc[fm[1]] = 0.0; qd.iloc[i] = 1.0
    sim = P.simula(CAL, spy, c, qd)
    j = i + 1
    # notte j con la quota vecchia (0): nessun effetto; giorno j con la nuova (1): +1% meno i costi
    costo = (P.COMM + P.SCARTO) * 1.0
    assert abs(sim["rend"].loc[CAL[j]] - (0.01 - costo)) < 1e-12
    assert CAL[j] in sim["cambi"] and CAL[i] not in sim["cambi"]
    assert abs(sim["rend"].loc[CAL[j + 1]] - (1.0 * (-0.01) + 1.0 * 0.01)) < 1e-12      # il giorno dopo: notte e giorno con la quota 1


def test_il_corto_paga_il_prestito_e_la_sec():
    spy = _spy()
    c = pd.Series(0.0, index=CAL)
    fm = P.fine_mese(CAL)
    qd = pd.Series(np.nan, index=CAL)
    qd.iloc[fm[0]] = -1.0; qd.iloc[fm[1]] = -1.0
    a = P.simula(CAL, spy, c, qd, prestito=0.01)["rend"]
    b = P.simula(CAL, spy, c, qd, prestito=0.0)["rend"]
    g = a.index[5]
    assert abs((b.loc[g] - a.loc[g]) - 0.01 / 252) < 1e-12
    # da lungo a corto si vende 2: la SEC e il costo si pagano sul venduto/scambiato
    qd2 = pd.Series(np.nan, index=CAL); qd2.iloc[fm[0]] = 1.0; qd2.iloc[fm[1]] = -1.0
    s = P.simula(CAL, spy, c, qd2, prestito=0.0)
    j = fm[1] + 1
    atteso = -(P.COMM + P.SCARTO) * 2.0 - P.SEC * 2.0
    assert abs(s["rend"].loc[CAL[j]] - atteso) < 1e-12


def test_placebo_usa_il_voto_di_252_giorni_prima():
    adj = _adj({}, base=0.001)
    adj.iloc[200:, :] = adj.iloc[200:, :] * 0.5          # calo dal giorno 200: voto basso attorno a 200-221
    v1 = P.quote_variante("V1", adj)
    v6 = P.quote_variante("V6", adj)
    for i in (300, 452, 460):
        assert (np.isnan(v6.iloc[i]) and np.isnan(v1.iloc[i - 252])) or v6.iloc[i] == v1.iloc[i - 252]
    assert v6.iloc[200 + 252] == v1.iloc[200]
    assert np.isnan(v6.iloc[251])
