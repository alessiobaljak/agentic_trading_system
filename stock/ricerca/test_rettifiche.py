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
