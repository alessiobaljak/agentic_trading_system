"""Conti della prova 147 su un caso finto: 1 quota a 1 $, raggruppamento 1 a 10, venduta a 8 $."""
import pandas as pd
from stock.ricerca.prova_147 import prova as P


def caso(cik, dispari):
    cal = pd.bdate_range("2020-01-01", periods=30)
    b = pd.DataFrame({"open": [1.0] * 5 + [8.0] * 25, "close": [1.0] * 5 + [8.0] * 25}, index=cal)
    k = pd.DataFrame([dict(cik=cik, sim_prezzo="X", efficacia=cal[5], nome="x", gruppo="non dice", fonte="alpaca", n=10.0)])
    return cal, P.operazioni(k, {(cik, cal[5]): b}, cal, 5, dispari)[0]


def test_intera_e_frazione():
    _, o = caso(2, True)
    assert abs(o["netto"] - (8 * .98 - 1.02)) < 1e-9
    _, o = caso(3, True)
    assert abs(o["netto"] - (0.8 * .98 - 1.02)) < 1e-9


def test_conto():
    cal, o = caso(2, False)
    zero = pd.Series(0.0, index=cal)
    r, inte = P.serie([o], cal, zero, zero, 10000.0, "cassa")
    assert abs((1 + r).prod() * 10000 - 10000 - o["netto"]) < 1e-6 and inte.sum() == 0
