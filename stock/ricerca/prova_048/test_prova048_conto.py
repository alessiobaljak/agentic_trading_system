"""Test della prova 48: conti piccoli su dati inventati (nessuna rete, nessun file di dati)."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_048 import prova as pr
from stock.ricerca.prova_048 import p48_esame as pe


def test_fascia_e_costi():
    assert pr.fascia(1) == "rango 1-25" and pr.fascia(26) == "rango 26-100" and pr.fascia(250) == "rango 101-250"
    assert pr.fascia(251) == "rango 251-500" and pr.fascia(900) == "rango 251-500"
    tab = {("rango 1-25", 2020): (0.0002, 0.00002)}
    assert pr.costo_azione(5, 2020, False, tab) == 0.0002
    assert abs(pr.costo_azione(5, 2020, True, tab) - 0.00022) < 1e-12


def test_primo_dopo_e_ultimo_giorno():
    date = pd.DatetimeIndex(["2016-05-13", "2016-05-16", "2016-05-17"])
    assert pr.primo_dopo(date, "2016-05-13") == 1          # strettamente dopo
    assert pr.primo_dopo(date, "2016-05-14") == 1
    assert pr.ultimo_giorno(date, "2016-05-16") == 1       # a o prima
    assert pr.ultimo_giorno(date, "2016-05-12") == -1


def test_trimestre_precedente():
    T = pd.Timestamp("2016-03-31")
    assert pr.trimestre_precedente(T, 1) == pd.Timestamp("2015-12-31")
    assert pr.trimestre_precedente(T, 4) == pd.Timestamp("2015-03-31")


class FinteDati:
    """Due azioni e uno SPY su 6 giorni; costi nulli: il portafoglio coperto deve guadagnare la differenza fra le azioni e lo SPY."""
    def __init__(self):
        self.date = pd.date_range("2016-01-04", periods=6, freq="B")
        self.Cf = np.array([[10, 20], [11, 20], [12, 20], [12, 22], [12, 22], [12, 22]], float)
        self.spyf = np.array([100, 100, 100, 100, 100, 100], float)
        self.tab_costi = {(f, a): (0.0, 0.0) for f in ["rango 1-25", "rango 26-100", "rango 101-250", "rango 251-500"] for a in range(2016, 2025)}


def test_costruisci_coperto_senza_costi():
    d = FinteDati()
    rango = np.array([1, 2])
    m, c = pr.costruisci(d, [(0, 5, [0, 1], rango)], moltiplicatore=0.0)
    # lungo: 0,5 su ognuna; titolo 0: +20%, titolo 1: +10% -> +0,5*0,2 + 0,5*0,1 = 0,15; SPY fermo
    assert abs(m.sum() - 0.15) < 1e-9
    assert c["azioni_medie"] == 2


def test_costi_a_zero_nel_conto_e_con_costo():
    d = FinteDati()
    d.tab_costi = {k: (0.001, 0.0) for k in d.tab_costi}
    rango = np.array([1, 2])
    m0, _ = pr.costruisci(d, [(0, 5, [0, 1], rango)], moltiplicatore=0.0)
    m1, c1 = pr.costruisci(d, [(0, 5, [0, 1], rango)])
    # acquisto di 1 in azioni a 0,001 + SPY venduto per 1 a 1,5 punti base
    assert abs((m0.sum() - m1.sum()) - (0.001 + 1.5e-4)) < 1e-9
    assert abs(c1["costo_totale"] - (0.001 + 1.5e-4)) < 1e-9


def test_esame_mensile_sr0_positivo():
    assert pe.sr0([0.5, 0.8, 1.2, 0.1, -0.2, 0.9], 6) > 0
    x = pd.Series(np.r_[np.full(10, 0.01), np.full(10, -0.005)], index=pd.period_range("2016-01", periods=20, freq="M"))
    assert pe.misure(x)["mesi"] == 20
