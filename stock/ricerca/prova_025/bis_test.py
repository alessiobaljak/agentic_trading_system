"""Prova 25 bis: controlli del codice su casi fatti a mano. Uso: python3 -m pytest stock/ricerca/prova_025/bis_test.py -q"""
import numpy as np, pandas as pd
from stock.ricerca import estrai_voci as EV
from stock.ricerca.prova_025 import bis_segnali as S


def test_coppie_finestra():
    t = np.array(["2015-02-01", "2015-12-20", "2016-02-01", "2018-01-01"], "datetime64[ns]"); cik = np.array([1, 1, 1, 1])
    assert S.coppie(cik, t).tolist() == [-1, 0, 0, -1]          # 322 e 365 giorni; 42 giorni non conta; 700 giorni non conta


def test_somiglianze():
    df = np.array([10, 2, 2, 0]); N = 10
    ka, na = np.array([0, 1]), np.array([5.0, 3.0])
    assert abs(S.coseno(ka, na, ka, na, df, N) - 1) < 1e-12
    assert S.coseno(ka, na, np.array([0, 2]), np.array([5.0, 3.0]), df, N) == 0      # la parola presente ovunque pesa zero
    assert S.jaccard(np.array([0, 1, 2]), np.array([0, 1, 3]), df, N) == 1 / 3       # la 0 tolta (oltre il 90%)


def test_cambiatori_soglia_solo_passato():
    s = pd.DataFrame({"utc": pd.date_range("2016-01-01", periods=102, freq="D")})
    v = np.r_[np.linspace(0.5, 1, 100), 0.1, 0.99]
    c, poche = S.cambiatori(s, v)
    assert poche == 100 and c[100] and not c[101] and not c[:100].any()


def test_stato_orario_e_scadenza():
    s = pd.DataFrame({"utc": pd.to_datetime(["2016-03-31 19:00", "2016-03-31 21:00"]), "cik": [1, 2], "coppia": [True, True]})
    ha, c = S.stato(s, [True, True], [1, 2, 1], pd.to_datetime(["2016-03-31", "2016-03-31", "2017-08-31"]))
    assert c.tolist() == [True, False, False]                   # 15:00 di New York vale, 17:00 no; dopo 455 giorni scade


def test_tetto():
    w = S.pesi_tetto(np.r_[1000.0, np.ones(39)])
    assert abs(w.sum() - 1) < 1e-12 and w.max() <= 0.05 + 1e-12 and abs(w[0] - 0.05) < 1e-12


def test_seconda_estrazione_salta_il_rimando():
    pagina = "<p>for details see item 1a. risk factors " + "altro " * 300 + "</p><p>item 1a. risk factors</p><p>" + "rischio " * 300 + "</p><p>item 1b. unresolved staff comments</p>"
    p = EV.voce(EV.testo_a_righe(pagina), "R")
    assert p.startswith("rischio") and "altro" not in p


def test_conto_spese_e_prezzi():
    from stock.ricerca.prova_025 import bis_prova as B
    P = np.array([[10.0, 10.0], [11.0, 10.0], [11.0, 10.0]]); w = [np.array([0.5, 0.5]), np.array([1.0, 0.0])]; t = [np.array([0.001, 0.001])] * 2
    r, spese, giro = B.conto(P, np.array([0, 1]), w, t, sec=0.0)
    primo = (1 - 0.001) * 1.05                                                    # acquisto, poi il primo titolo +10%
    scambio = 2 * (1 - 0.001) * 0.5                                               # alla seconda decisione: si sposta la metà del secondo titolo
    assert abs(r[0] - (primo - scambio * 0.001 - 1)) < 1e-12 and abs(r[1]) < 1e-12


def test_rimescola_resta_nel_mese():
    from stock.ricerca.prova_025 import bis_prova as B
    s = pd.DataFrame({"utc": pd.to_datetime(["2016-01-05 20:00"] * 3 + ["2016-02-05 20:00"] * 2), "cos": [0.1, 0.2, np.nan, 0.3, 0.4]})
    v = B.rimescola(s, 1)
    assert sorted(v[:2]) == [0.1, 0.2] and np.isnan(v[2]) and sorted(v[3:]) == [0.3, 0.4]
