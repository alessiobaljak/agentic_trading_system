import numpy as np, pandas as pd, pytest
from stock.ricerca import rettifiche as R


def test_lo_scorporo_sbagliato_si_trova_e_il_frazionamento_giusto_no():
    g = pd.date_range("2020-04-01", periods=3).astype(str)
    assert R.sospetti(pd.Series([156.85, 147.65, 42.86], g), pd.Series([91.37, 86.01, 49.93], g))[0][0] == "2020-04-03"      # RTX
    assert R.sospetti(pd.Series([25., 25., 25.5], g), pd.Series([100., 100., 25.5], g)) == []                                  # frazionamento 4 a 1 corretto bene
    assert R.sospetti(pd.Series([100., 100., 60.], g), pd.Series([100., 100., 60.], g)) == []                                  # crollo vero


def test_correggi_rende_neutra_la_notte_e_lascia_il_resto():
    g = pd.date_range("2020-04-01", "2020-04-06", freq="B"); C = pd.DataFrame({"RTX": [156.85, 147.65, 42.86, 49.41], "AAA": [1., 2., 3., 4.]}, g); O = pd.DataFrame({"RTX": [153.61, 153.86, 43.91, 46.76], "AAA": [1., 2., 3., 4.]}, g)
    c, o = R.correggi(C, O); assert abs(o.RTX.iloc[2] / c.RTX.iloc[1] - 1) < 1e-12 and np.allclose(c.RTX.iloc[1] / c.RTX.iloc[0], 147.65 / 156.85) and c.AAA.equals(C.AAA) and c.RTX.iloc[2] == 42.86
    d = R.correggi(C, mercato=pd.Series(.01, g)); assert abs(d.RTX.iloc[2] / d.RTX.iloc[1] - 1.01) < 1e-12
    with pytest.raises(ValueError): R.correggi(C)


def test_i_tre_scorpori_visti_nella_259_sono_nell_elenco_e_diventano_neutri():
    e = pd.read_csv(R.ELENCO, keep_default_na=False); noti = set(zip(e.simbolo, e.giorno))
    assert {("IAC", "2020-07-01"), ("TNL", "2018-06-01"), ("UA", "2016-04-08")} <= noti and {(s, g) for s, g, _ in R.A_MANO} <= noti and not e.duplicated(["simbolo", "giorno"]).any()
    g = pd.to_datetime(["2018-05-30", "2018-05-31", "2018-06-01"]); C = pd.DataFrame({"TNL": [80.14, 78.42, 35.22]}, g); O = pd.DataFrame({"TNL": [79., 80., 36.]}, g)
    c, o = R.correggi(C, O); assert abs(o.TNL.iloc[2] / c.TNL.iloc[1] - 1) < 1e-12 and np.isclose(c.TNL.iloc[1] / c.TNL.iloc[0], 78.42 / 80.14)
