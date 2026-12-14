"""Prova 57: Close della domenica prima dell'Open del lunedi', martedi' dopo lunedi' festa, venerdi' festa lascia il lunedi' nella 1, V1 = -V8 della 54 (lordo)."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_054 import prova as p54
from stock.ricerca.prova_057 import prova as p


def btc_finto(inizio="2015-12-01", fine="2024-12-31", seme=3):
    rng = np.random.default_rng(seme)
    idx = pd.date_range(inizio, fine)
    return pd.DataFrame({"Close": 100 * np.exp(np.cumsum(rng.normal(0, 0.02, len(idx))))}, index=idx)


def giorni_2023():
    g = pd.bdate_range("2023-01-02", "2023-12-29")
    return g.drop([pd.Timestamp(x) for x in ("2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29", "2023-06-19", "2023-07-04", "2023-09-04", "2023-11-23", "2023-12-25")])


def test_il_close_della_domenica_e_prima_dell_open_del_lunedi():
    b = btc_finto(); ev = p.riaperture(pd.bdate_range("2023-01-03", "2023-12-29"), b)
    M = pd.Timestamp("2023-06-05")
    assert abs(ev.loc[M, "RD"] - (b["Close"]["2023-06-04"] / b["Close"]["2023-06-03"] - 1)) < 1e-12      # domenica / sabato
    assert pd.Timestamp("2023-06-04") + pd.Timedelta(days=1) < pd.Timestamp("2023-06-05 13:30")        # riga domenica = lunedi' 00:00 UTC
    b2 = b.copy(); b2.loc["2023-06-05":, "Close"] *= 7                                                 # righe da M in poi: non contano
    assert p.riaperture(pd.bdate_range("2023-01-03", "2023-12-29"), b2).loc[M, "RD"] == ev.loc[M, "RD"]


def test_martedi_dopo_lunedi_festa_usa_lunedi_contro_domenica():
    b = btc_finto(); ev = p.riaperture(giorni_2023(), b)
    M = pd.Timestamp("2023-02-21")                       # martedi' dopo Presidents Day
    assert M in ev.index and ev.loc[M, "tipo"] == "feste"
    assert abs(ev.loc[M, "RD"] - (b["Close"]["2023-02-20"] / b["Close"]["2023-02-19"] - 1)) < 1e-12
    assert pd.Timestamp("2023-02-20") not in ev.index    # il lunedi' festa non e' un giorno di ordine


def test_venerdi_festa_lascia_il_lunedi_nella_1():
    b = btc_finto(); ev = p.riaperture(giorni_2023(), b)
    M = pd.Timestamp("2023-04-10")                       # dopo il Venerdi' Santo
    assert M in ev.index and ev.loc[M, "tipo"] == "lunedi"
    assert abs(ev.loc[M, "RD"] - (b["Close"]["2023-04-09"] / b["Close"]["2023-04-08"] - 1)) < 1e-12
    # giovedi' del Ringraziamento: il venerdi' dopo e' nella 2
    assert ev.loc[pd.Timestamp("2023-11-24"), "tipo"] == "feste"


def test_peso_contrario():
    b = btc_finto(); ev = p.riaperture(giorni_2023(), b)
    assert ((ev["RD"] > 0) == (ev["peso"] == -1)).all() and ((ev["RD"] < 0) == (ev["peso"] == 1)).all()
    b3 = b.copy(); b3.loc["2023-06-04", "Close"] = b3.loc["2023-06-03", "Close"]       # RD esattamente 0
    assert p.riaperture(giorni_2023(), b3).loc["2023-06-05", "peso"] == 0


def test_calendario_riaperture_reale():
    spy = p.prezzi("SPY"); btc = p.P54.leggi_btc()
    ev = p.riaperture(spy.index, btc)
    ven_e_lun = lambda s: s[s.dayofweek == 0]
    assert len(ev) == 491 and (ev["tipo"] == "lunedi").sum() == 421
    for d in ("2016-05-31", "2017-01-03", "2019-01-22", "2022-06-21", "2023-06-20", "2024-09-03", "2018-12-06", "2016-11-25"):
        assert pd.Timestamp(d) in ev.index and ev.loc[d, "tipo"] == "feste"
    for d in ("2016-03-28", "2020-07-06", "2021-12-27", "2023-04-10", "2024-03-25"):        # lunedi' dopo venerdi' festa (o normale)
        assert pd.Timestamp(d) in ev.index and ev.loc[d, "tipo"] == "lunedi"
    for d in ("2016-01-18", "2022-09-05", "2024-05-27"):                                    # lunedi' festa: non sono giorni di ordine
        assert pd.Timestamp(d) not in ev.index
    assert ev.index.max() <= pd.Timestamp("2024-12-31")


def test_v1_e_il_contrario_della_v8_della_54_al_lordo():
    spy = p.prezzi("SPY"); btc = p.P54.leggi_btc()
    ev = p.riaperture(spy.index, btc)
    d1, _ = p.serie_variante(1, ev, spy)
    d8 = p54.serie_variante(8, p54.segnali(btc), p54.prezzi_spy())[0]
    j = d1.index.intersection(d8.index)
    assert len(j) > 2000
    zero = ev.index[ev["RD"] == 0].intersection(j)
    ok = j.difference(zero)
    assert np.allclose(d1.loc[ok, "lordo"], -d8.loc[ok, "lordo"], atol=1e-12)
