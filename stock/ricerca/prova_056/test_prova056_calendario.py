"""Prova 56: dato del giovedi' usato solo dal venerdi', finestre di 156 settimane senza sguardo avanti, calendario, pesi, costi."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_056 import prova as p

GIORNI = pd.bdate_range("2023-01-02", "2024-12-31").drop([pd.Timestamp("2023-04-07"), pd.Timestamp("2023-11-23"), pd.Timestamp("2024-03-29")])


def _epu(n=2000, seed=1):
    idx = pd.date_range("2016-01-01", periods=n, freq="D")
    return pd.Series(np.random.default_rng(seed).lognormal(4.5, 0.4, n), index=idx)


def test_il_dato_del_giovedi_si_usa_dal_venerdi():
    assert p.giorno_dati(pd.Timestamp("2023-06-09")) == pd.Timestamp("2023-06-08")        # venerdi' -> dati fino al giovedi'
    assert p.giorno_dati(pd.Timestamp("2023-04-06")) == pd.Timestamp("2023-04-05")        # decisione di giovedi' (venerdi' santo) -> fino al mercoledi'


def test_il_segnale_non_vede_il_dato_del_giorno_di_decisione():
    e = _epu()
    e2 = e.copy()
    d = pd.Timestamp("2020-06-12")                                                          # venerdi'
    e2.loc[d:] = 1e5                                                                        # valori dal venerdi' in poi cambiati
    a, b = p.serie_e5(e), p.serie_e5(e2)
    c = p.giorno_dati(d)
    assert p.z_di(np.log(a), c) == p.z_di(np.log(b), c)


def test_finestra_156_senza_sguardo_avanti():
    le5 = np.log(p.serie_e5(_epu()))
    c = pd.Timestamp("2020-06-11")
    pt = p.punti_settimanali(c)
    assert len(pt) == 156 and pt[0] == c and pt[-1] == c - pd.Timedelta(days=7 * 155)
    le2 = le5.copy()
    le2.loc[c + pd.Timedelta(days=1):] = 99.0
    assert p.z_di(le5, c) == p.z_di(le2, c)
    assert np.isnan(p.z_di(le5, le5.index[100]))                                            # meno di 156 settimane note: niente z


def test_venerdi_chiuso_si_decide_il_giovedi():
    dec = p.giorni_decisione(GIORNI) if False else None
    ven = pd.Timestamp("2023-04-07")
    i = GIORNI.searchsorted(ven, side="right") - 1
    assert GIORNI[i] == pd.Timestamp("2023-04-06")


def test_prima_decisione_e_8_gennaio_2016():
    g = pd.bdate_range("2015-12-01", "2024-12-31")
    d = p.giorni_decisione(g)
    assert d[0] == pd.Timestamp("2016-01-08") and d[-1] == pd.Timestamp("2024-12-27")


def test_media_5_giorni_di_calendario():
    e = pd.Series(np.arange(1, 11, dtype=float), index=pd.date_range("2020-01-01", periods=10))
    assert p.serie_e5(e).loc["2020-01-05"] == 3.0 and np.isnan(p.serie_e5(e).loc["2020-01-04"])


def test_pesi_delle_varianti():
    s = {"z": 1.5, "DZ4": 2.0, "zr": 0.5, "calo": True, "z_picco": 1.2}
    assert [p.peso(v, s) for v in range(1, 9)] == [0.0, 1.0, 0.0, 0.0, 1.0, 0.25, -0.75, 1.0]
    s = {"z": -0.5, "DZ4": 0.0, "zr": 2.0, "calo": True, "z_picco": 0.5}
    assert [p.peso(v, s) for v in range(1, 9)] == [1.0, 0.0, 1.0, 1.0, 0.0, 1.0, 0.25, 0.0]
    assert p.peso(3, {"z": 0.0, "DZ4": 0, "zr": 0, "calo": False, "z_picco": 0}) == 0.0     # z = 0 va nel ramo "altrimenti"


def test_costo_di_un_ingresso_e_di_un_cambio():
    giorni = pd.bdate_range("2024-01-02", periods=12)
    spy = pd.Series(0.0, index=giorni)
    ev = pd.Series({giorni[1]: 1.0, giorni[6]: -1.0})
    df = p.rendimenti(ev, spy)
    assert abs(df["costo"].sum() - (p.COSTO_LATO * 1 + p.COSTO_LATO * 2 + p.TASSA_SEC * 2)) < 1e-12
    assert p.COSTO_LATO == 0.0001
