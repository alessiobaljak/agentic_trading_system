"""Test brevi della prova 207: python3 -m pytest stock/ricerca/prova_207/test_prova207.py -q"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_207 import dati as X, eventi as Ev


def deposito(cik, voci, utc, acc):
    return dict(cik=cik, items=voci, acc=acc, utc=pd.Timestamp(utc))


def test_uscita_vuole_il_fallimento_prima_e_una_volta_ogni_730_giorni():
    u = "3.02,3.03,5.03"
    d = pd.DataFrame([deposito(1, "1.03", "2018-01-10 15:00", "a"), deposito(1, u, "2018-06-01 15:00", "b"), deposito(1, u, "2019-01-02 15:00", "c"),
                      deposito(2, u, "2018-06-01 15:00", "d"), deposito(2, "1.03", "2018-06-01 16:00", "e"),            # il fallimento è depositato dopo
                      deposito(3, "1.03," + u, "2018-06-01 15:00", "f"), deposito(4, "1.03", "2015-01-02 15:00", "g"), deposito(4, u, "2018-06-01 15:00", "h")])
    assert sorted(Ev.uscite(d).acc) == ["b", "f"]


def test_simbolo_nuovo_scarta_quelli_del_fallimento():
    g = pd.Timestamp("2019-01-10")
    f = pd.DataFrame({"data": pd.to_datetime(["2019-01-08", "2019-01-12", "2019-02-01", "2019-02-02", "2019-06-01", "2019-06-02"]),
                      "sim": ["ABCDQ", "NONE", "ABCDQ", "NEW", "ZZZ", "ZZZ"]})
    assert Ev.simbolo_nuovo(f, g) == "NEW"


def test_i_dati_dopo_il_giorno_di_ingresso_non_cambiano_la_scelta():
    rng = np.random.default_rng(207); c = rng.uniform(6, 20, 100); v = rng.uniform(2e5, 4e5, 100)
    prima = X.operabile(21, 10, c, v, 100)
    for _ in range(20):
        c2, v2 = c.copy(), v.copy(); c2[32:] = rng.choice([np.nan, 0.01, 1e3], 68); v2[32:] = rng.choice([np.nan, 1.0, 1e9], 68)
        assert X.operabile(21, 10, c2, v2, 100) == prima
    assert prima[0] == "ok" and prima[1] == 31


def test_filtri_al_giorno_di_ingresso():
    c, v = np.full(40, 10.0), np.full(40, 2e5)
    assert X.operabile(21, 0, c, v, 40)[0] == "ok"
    buco = c.copy(); buco[1:7] = np.nan                                                     # 6 sedute su 20 senza scambi
    assert X.operabile(21, 0, buco, v, 40)[0] == "scambi in meno di tre quarti delle sedute"
    basso = c.copy(); basso[21] = 4.99
    assert X.operabile(21, 0, basso, v, 40)[0] == "prezzo sotto 5"
    assert X.operabile(21, 0, c, v / 10, 40)[0] == "controvalore sotto 1 milione"
    assert X.seduta_zero("2019-01-05 10:00", pd.DatetimeIndex(["2019-01-04", "2019-01-07"])) == 0
