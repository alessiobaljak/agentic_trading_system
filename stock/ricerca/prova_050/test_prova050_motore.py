import numpy as np
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_050 import prova as p


def test_z_usa_solo_il_passato():
    x = pd.Series(np.random.default_rng(0).normal(size=600))
    z1 = p.z252(x)
    y = x.copy(); y.iloc[400:] = 1000.0            # cambiare il futuro non cambia lo z di prima
    z2 = p.z252(y)
    assert z1.iloc[:400].equals(z2.iloc[:400]) or np.allclose(z1.iloc[:400].dropna(), z2.iloc[:400].dropna())
    assert z1.iloc[:251].isna().all() and z1.iloc[251:].notna().all()


def test_costo_acquisto_e_vendita():
    ret = pd.Series([0.0] * 6)
    pos = pd.Series([1, 1, 0, 0, 1, 1], dtype=float)
    x = p.simula_b(pos, ret)
    assert abs(x.sum() + 2 * p.LATO + p.SEC) < 1e-12   # un ingresso, un'uscita (con tassa SEC sulla vendita)... ingresso al giorno 4: -LATO; uscita al 2: -LATO-SEC


def test_fine_mese_e_nessun_dato_dopo_2024():
    cal = pd.bdate_range("2024-01-01", "2024-12-31")
    fm = p.fine_mese(cal)
    assert len(fm) == 12 and fm[-1] == pd.Timestamp("2024-12-31")
    d = p.carica()
    for k in ("SKEW", "VVIX", "PUT", "COR3M", "PC"):
        vault.controlla_serie(d[k])
        assert d[k].index.max() <= vault.FINE_SVILUPPO


def test_su_calendario_non_estende():
    cal = pd.bdate_range("2020-01-01", "2020-03-31")
    s = pd.Series([1.0, 2.0], index=pd.to_datetime(["2020-02-03", "2020-02-04"]))
    o = p.su_calendario(s, cal)
    assert o[:"2020-02-02"].isna().all() and o["2020-02-05":].isna().all() and o["2020-02-04"] == 2.0
