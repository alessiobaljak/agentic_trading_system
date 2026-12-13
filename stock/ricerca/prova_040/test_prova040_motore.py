import numpy as np
import pandas as pd

from stock.ricerca.prova_040 import prova as p


def _s():
    return pd.bdate_range("2020-01-01", periods=6)


def test_nessun_cambio_nessun_costo_e_rendimento_misto():
    i = _s()
    pos, rs, rx = pd.Series(0.25, index=i), pd.Series(0.02, index=i), pd.Series(0.01, index=i)
    x = p.simula_x(pos, rs, rx)
    assert np.allclose(x, 0.25 * 0.02 + 0.75 * 0.01)


def test_costo_due_lati_e_tassa_sul_venduto():
    i = _s()
    z = pd.Series(0.0, index=i)
    pos = pd.Series([0.0, 0.5, 0.5, 0.5, 0.5, 0.5], index=i)
    x = p.simula_x(pos, z, z)
    assert abs(x.iloc[0] + 2 * p.LATO * 0.5 + p.SEC * 0.5) < 1e-12
    pos2 = pd.Series([0.5, 0.0, 0, 0, 0, 0], index=i)
    assert abs(p.simula_x(pos2, z, z).iloc[0] + 2 * p.LATO * 0.5 + p.SEC * 0.5) < 1e-12


def test_cassa_come_la_36_un_solo_lato():
    i = _s()
    z = pd.Series(0.0, index=i)
    pos = pd.Series([0.0, 0.5, 0.5, 0.5, 0.5, 0.5], index=i)
    assert abs(p.simula_x(pos, z, z, cassa=True).iloc[0] + p.LATO * 0.5) < 1e-12


def test_irx_usa_il_giorno_prima():
    i = _s()
    d = pd.DataFrame({"Close": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]}, index=i)
    orig = p.pd.read_csv
    p.pd.read_csv = lambda *a, **k: d
    try:
        r = p.irx_giornaliero(i)
    finally:
        p.pd.read_csv = orig
    assert np.isnan(r.iloc[0]) and abs(r.iloc[2] - 2.0 / 100 / 252) < 1e-15
