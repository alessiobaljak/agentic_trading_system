"""Un trimestre a mano (prova 45). SPY 100 fino al 24/3/2003, 110 il 25/3 (giorno -4), 110 il 26 (-3), 111 il 27, 110 il 28, 108,9 il 31 (giorno 0). IEF fermo a 100.
D = +0,10 > 0: azioni sopra peso: venduto SPY. Finestra A forma 1: lordo = -(somma dei tre rendimenti dei giorni -2, -1, 0)."""
import numpy as np
import pandas as pd
from stock.ricerca.prova_045 import motore as mo


def dati():
    date = pd.bdate_range("2002-12-02", "2003-04-02")
    spy = pd.Series(100.0, index=date)
    spy[pd.Timestamp("2003-03-25"):] = 110.0
    spy[pd.Timestamp("2003-03-27")] = 111.0
    spy[pd.Timestamp("2003-03-28")] = 110.0
    spy[pd.Timestamp("2003-03-31"):] = 108.9
    ief = pd.Series(100.0, index=date)
    return date, spy.to_numpy(), ief.to_numpy()


def rend(x):
    return np.r_[0.0, x[1:] / x[:-1] - 1]


def test_trimestre_a_mano():
    date, spy, ief = dati()
    ev = [e for e in mo.eventi(date, spy, ief, "trimestrale") if date[e["i0"]] == pd.Timestamp("2003-03-31")]
    assert len(ev) == 1 and abs(ev[0]["D"] - 0.10) < 1e-12
    assert date[ev[0]["base"]] == pd.Timestamp("2002-12-31")
    r = mo.valuta(date, rend(spy), rend(ief), ev, "A", 1)
    e = r["eventi"][0]
    assert e["entrata"] == "2003-03-26" and e["uscita"] == "2003-03-31" and e["segno"] == 1
    lordo = -((111 / 110 - 1) + (110 / 111 - 1) + (108.9 / 110 - 1))
    costo = (0.0002 + 20.60e-6) + 0.0002 + 0.003 * 5 / 365
    assert abs(e["lordo_bp"] - lordo * 1e4) < 1e-9
    assert abs(e["netto_bp"] - (lordo - costo) * 1e4) < 1e-9
    assert abs(r["netta"].sum() - (lordo - costo)) < 1e-12
    i = list(date).index(pd.Timestamp("2003-03-26"))
    assert abs(r["netta"][i] + 0.0002 + 20.60e-6) < 1e-15 and r["netta"][:i].sum() == 0


def test_forma2_e_finestra_b():
    date, spy, ief = dati()
    ev = [e for e in mo.eventi(date, spy, ief, "trimestrale") if date[e["i0"]] == pd.Timestamp("2003-03-31")]
    r = mo.valuta(date, rend(spy), rend(ief), ev, "B", 2)
    e = r["eventi"][0]
    assert e["entrata"] == "2003-03-31" and e["uscita"] == "2003-04-02"
    assert abs(e["lordo_bp"]) < 1e-9          # 108,9 fermo dopo il giorno 0, IEF fermo
    costo = 0.5 * (0.0002 + 20.60e-6) + 0.5 * 0.0002 + 0.5 * 0.0002 + 0.5 * (0.0002 + 20.60e-6) + 0.5 * 0.003 * 2 / 365
    assert abs(e["costo_bp"] - costo * 1e4) < 1e-9


def test_gambe_e_mese_incompleto():
    date, spy, ief = dati()
    ev = mo.eventi(date, spy, ief, "mensile")
    assert all(date[e["i0"]] <= pd.Timestamp("2003-03-31") for e in ev)      # aprile non finito: fuori
    assert mo.gambe(1, -1) == [("SPY", 1.0)] and mo.gambe(2, 1) == [("SPY", -0.5), ("IEF", 0.5)]
