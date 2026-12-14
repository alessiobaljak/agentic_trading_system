"""Prova 53: ritardo giovedi' -> venerdi', feste, conversione del RRP, assenza di sguardo nel futuro."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_053 import prova as p

GIORNI = pd.bdate_range("2023-01-02", "2024-12-31").drop([pd.Timestamp("2023-04-07"), pd.Timestamp("2023-11-23"), pd.Timestamp("2024-03-29")])


def test_il_dato_del_mercoledi_si_usa_dal_venerdi():
    pub = p.pubblicazione("2023-06-07")                       # mercoledi' -> giovedi' 8
    assert pub == pd.Timestamp("2023-06-08")
    assert p.giorno_ordine(pub, GIORNI) == pd.Timestamp("2023-06-09")   # mai il mercoledi', mai il giovedi' stesso


def test_giovedi_festa_pubblica_il_giorno_dopo_e_si_ordina_il_lunedi():
    pub = p.pubblicazione("2023-11-22")                       # giovedi' 23/11/2023 Ringraziamento
    assert pub == pd.Timestamp("2023-11-24")
    assert p.giorno_ordine(pub, GIORNI) == pd.Timestamp("2023-11-27")


def test_venerdi_chiuso_uscita_il_giovedi_e_ordine_il_lunedi():
    assert p.giorno_uscita("2023-04-05", GIORNI) == pd.Timestamp("2023-04-14")     # venerdi' aperto: uscita il venerdi'
    assert p.giorno_uscita("2023-03-29", GIORNI) == pd.Timestamp("2023-04-06")     # mercoledi' +9 = venerdi' 7/4 Venerdi' Santo -> giovedi' 6
    assert p.giorno_ordine(p.pubblicazione("2023-04-05"), GIORNI) == pd.Timestamp("2023-04-10")


def test_rrp_miliardi_in_milioni(monkeypatch):
    s = pd.Series([100.0, np.nan, 250.0], index=pd.to_datetime(["2020-01-01", "2020-01-08", "2020-01-15"]))
    monkeypatch.setattr(p, "leggi", lambda n: s)
    r = p.rrp_milioni(pd.DatetimeIndex(["2019-12-25", "2020-01-08", "2020-01-15"]))
    assert r.tolist() == [0.0, 100000.0, 250000.0]            # prima del primo valore 0; vuoto -> ultimo precedente; x1000


def test_z_senza_sguardo_avanti():
    x = pd.Series(np.random.default_rng(1).normal(size=400))
    y = x.copy()
    y.iloc[300:] = 1e6
    z1, z2 = p.z156(x), p.z156(y)
    assert np.allclose(z1.iloc[:300].dropna(), z2.iloc[:300].dropna())
    assert z1.iloc[:155].isna().all() and z1.iloc[155:].notna().all()


def test_peso_varianti():
    r = pd.Series({"D13": -5.0, "D4": 3.0, "zD13": 3.0, "Dw13": 0.0, "Dr13": 1.0, "zT4": 1.5})
    assert [p.peso(v, r) for v in range(1, 9)] == [0.0, -1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0]


def test_costo_di_un_ingresso_e_di_un_cambio():
    giorni = pd.bdate_range("2024-01-02", periods=12)
    spy = pd.Series(0.0, index=giorni)
    ev = pd.Series({giorni[1]: 1.0, giorni[6]: -1.0})
    df = p.rendimenti(ev, spy)
    assert abs(df["costo"].sum() - (p.COSTO_LATO * 1 + p.COSTO_LATO * 2 + p.TASSA_SEC * 2)) < 1e-12
