"""Test della prova 74: valore FRED del giorno prima, ordine all'apertura del giorno dopo, isteresi, corto = beta x 70% con beta limitato,
il controllo 6 non usa il segnale, il corto paga prestito titoli e dividendi."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_074 import prova as P


def _dati(n=420, seed=0, beta_vero=0.8, macro=None):
    rng = np.random.default_rng(seed)
    date = pd.bdate_range("2019-01-02", periods=n)
    r = rng.normal(0.0003, 0.01, (n, 10))
    r[:, 0] = beta_vero * r[:, 1] + rng.normal(0, 0.002, n)       # IWD (lato lungo se q>0) segue IWF con pendenza nota
    cl = 100 * np.cumprod(1 + r, axis=0)
    op = cl * (1 + rng.normal(0, 0.003, (n, 10)))                  # apertura diversa dalla chiusura
    m = macro if macro is not None else {"DFII10": np.cumsum(rng.normal(0, 0.03, n)), "DGS10": np.cumsum(rng.normal(0, 0.03, n))}
    D = P.Dati(date, op, cl, np.zeros(n), m)
    D.primo_settimana[:] = False                                   # niente ricalcolo del lunedi nei test
    return D


@pytest.fixture(autouse=True)
def _costi_zero(monkeypatch):
    monkeypatch.setattr(P, "COMMISSIONE", 0.0)
    monkeypatch.setattr(P, "SEC", 0.0)
    monkeypatch.setattr(P, "PRESTITO", 0.0)


def test_valore_fred_del_giorno_prima():
    D = P.carica()
    f = pd.read_csv(P.DP / "fred_DFII10.csv", index_col=0, parse_dates=True)["valore"].dropna()
    for i in (300, 2000, 4000):
        atteso = f[f.index <= D.date[i - 1]].iloc[-1]
        assert D.macro["DFII10"][i] == pytest.approx(atteso)


def test_isteresi_nessun_cambio_fra_meno_010_e_piu_010():
    assert P.stato_isteresi(0.10, 1) == 1 and P.stato_isteresi(-0.10, -1) == -1 and P.stato_isteresi(0.0, 0) == 0
    assert P.stato_isteresi(0.05, -1) == -1 and P.stato_isteresi(-0.05, 1) == 1
    assert P.stato_isteresi(0.11, -1) == 1 and P.stato_isteresi(-0.11, 1) == -1


def test_ordine_all_apertura_del_giorno_dopo():
    D = _dati()
    t = D.inizio
    s = P.simula(D, {t: 1.0}, "coppia", scarto=0.0)
    b = P.beta(D, [0], [1], t)
    v = 0.7 * 100_000
    sh0 = v / D.cl[t][0]
    shs = -b * v / D.cl[t][1]
    cash = 100_000 - (sh0 * D.op[t + 1][0] + shs * D.op[t + 1][1])
    e1 = cash + sh0 * D.cl[t + 1][0] + shs * D.cl[t + 1][1]
    assert s["rend"].iloc[0] == pytest.approx(e1 / 100_000 - 1)
    assert s["cambi"][0]["t"] == t and s["rend"].index[0] == D.date[t + 1]


@pytest.mark.parametrize("beta_vero", [0.8, 3.0, 0.1])
def test_corto_e_beta_per_70_per_cento_con_beta_limitato(beta_vero):
    D = _dati(beta_vero=beta_vero)
    t = D.inizio
    s = P.simula(D, {t: 1.0}, "coppia", scarto=0.0)
    b = P.beta(D, [0], [1], t)
    assert P.BETA_MIN <= b <= P.BETA_MAX
    if beta_vero == 3.0:
        assert b == pytest.approx(1.5)
    if beta_vero == 0.1:
        assert b == pytest.approx(0.5)
    assert s["sh"][0] * D.cl[t][0] == pytest.approx(0.7 * 100_000)
    assert -s["sh"][1] * D.cl[t][1] == pytest.approx(b * 0.7 * 100_000)


def test_variante_6_non_usa_il_segnale():
    D1 = _dati(seed=1)
    D2 = _dati(seed=1, macro={"DFII10": -np.arange(420) * 0.5, "DGS10": np.arange(420) * 0.5})
    q1, _ = P.quote_mensili(D1, "V6")
    q2, _ = P.quote_mensili(D2, "V6")
    assert q1 == q2 and set(q1.values()) == {1.0}
    qa, _ = P.quote_mensili(D1, "V1")
    qb, _ = P.quote_mensili(D2, "V1")
    assert qa != qb


def test_il_corto_paga_prestito_titoli(monkeypatch):
    D = _dati()
    D.cl[:, :2] = 100.0
    D.op[:, :2] = 100.0                                           # prezzi fermi: l'unica differenza e' il prestito
    t = D.inizio
    base = P.simula(D, {t: 1.0}, "coppia", scarto=0.0)
    monkeypatch.setattr(P, "PRESTITO", 0.003)
    con = P.simula(D, {t: 1.0}, "coppia", scarto=0.0)
    corto = -con["sh"][1] * 100.0
    # primo giorno si entra (nessun prestito: il corto non c'era ieri); dal secondo si paga 0,3%/252 del valore corto
    assert (base["rend"].iloc[0] - con["rend"].iloc[0]) == pytest.approx(0.0, abs=1e-12)
    assert (base["rend"].iloc[1] - con["rend"].iloc[1]) * 100_000 == pytest.approx(0.003 / 252 * corto, rel=1e-3)


def test_il_corto_paga_i_dividendi():
    # prezzi aggiustati: un dividendo e' un rialzo del prezzo aggiustato; la gamba corta lo paga come una perdita
    base = _dati()
    D = _dati()
    t = D.inizio
    D.cl[t + 3:, 1] *= 1.01
    D.op[t + 3:, 1] *= 1.01
    a = P.simula(D, {t: 1.0}, "coppia", scarto=0.0)
    b = P.simula(base, {t: 1.0}, "coppia", scarto=0.0)
    corto = -b["sh"][1] * base.cl[t + 2][1]
    # nel giorno t+3 (indice 2 della serie) il conto perde l'1% del valore corto
    assert (a["rend"].iloc[2] - b["rend"].iloc[2]) * (100_000) == pytest.approx(-0.01 * corto, rel=0.05)


def test_lunedi_il_lungo_torna_al_70_per_cento_e_il_corto_a_beta_per_lungo():
    D = _dati()
    t = D.inizio
    D.primo_settimana[t + 20] = True
    s = P.simula(D, {t: 1.0}, "coppia", scarto=0.0)
    d = t + 20
    e_prev = (1 + s["rend"].loc[:D.date[d - 1]]).prod() * 100_000
    b = s["beta_usato"]
    assert s["sh"][0] * D.cl[d - 1][0] == pytest.approx(0.7 * e_prev, rel=1e-6)
    assert -s["sh"][1] * D.cl[d - 1][1] == pytest.approx(b * 0.7 * e_prev, rel=1e-6)
