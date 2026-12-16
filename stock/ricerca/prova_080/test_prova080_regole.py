"""Test della prova 80: ordine all'apertura dopo la pubblicazione, finestra senza settimane non note, placebo sfasato di 52 settimane,
isteresi 40-60, quota 1/4, prestito solo sul corto, settimane senza pubblicazione."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_080 import prova as P

CAL = pd.bdate_range("2012-01-02", "2014-12-31")


def test_ordine_dopo_il_venerdi():
    assert P.pubblicazione("2014-03-04") == pd.Timestamp("2014-03-07")
    assert P.giorno_ordine(P.pubblicazione("2014-03-04"), CAL) == pd.Timestamp("2014-03-10")          # lunedi'
    # venerdi' festivo federale (4/7/2014): pubblicazione il lunedi' dopo, ordine il martedi'
    assert P.pubblicazione("2014-07-01") == pd.Timestamp("2014-07-07")
    assert P.giorno_ordine(P.pubblicazione("2014-07-01"), CAL) == pd.Timestamp("2014-07-08")


def test_finestra_senza_settimane_non_note():
    x = pd.Series(np.arange(200.0))
    a = P.indice_percentile(x, 156)
    y = x.copy(); y.iloc[150:] = -1e9                                       # il futuro cambia: l'indice del giorno 149 resta uguale
    assert a.iloc[149] == P.indice_percentile(y, 156).iloc[149]
    assert a.iloc[:103].isna().all() and a.iloc[103] == 100.0                # minimo 104 rapporti


def test_placebo_sfasato_52():
    sw = pd.DataFrame({"C": np.random.default_rng(1).standard_normal(300)}, index=pd.date_range("2010-01-05", periods=300, freq="7D"))
    base = P.punteggio(sw, P.VARIANTI[1]); pl = P.punteggio(sw, P.VARIANTI[6])
    assert np.allclose(pl.iloc[200:].values, base.shift(52).iloc[200:].values, equal_nan=True)


def test_isteresi_40_60():
    v = P.VARIANTI[1]
    st = P.stati(pd.Series([50, 85, 70, 61, 59, 30, 15, 45, 50, 20, 35]), v)
    assert st.tolist() == [0, 1, 1, 1, 0, 0, -1, 0, 0, -1, -1]
    assert P.stati(pd.Series([85, 15, 70]), v).tolist() == [1, -1, -1]             # estremo opposto: si gira
    assert P.stati(pd.Series([85, 15, 70]), P.VARIANTI[2]).tolist() == [1, 0, 0]  # solo lunghi: si esce


def _fondi(cal, ret=0.0):
    a = pd.Series(100 * np.cumprod(1 + ret + 0 * np.arange(len(cal))), index=cal)
    return {s["fondo"]: pd.DataFrame({"AdjClose": a, "AdjOpen": a.shift(1).bfill()}) for s in P.scarica.MERCATI.values()}


def test_quota_un_quarto_e_prestito_solo_corto():
    assert abs(P.QUOTA - 0.25) < 1e-12
    cal = pd.bdate_range("2020-01-01", periods=60)
    pos = pd.DataFrame(0.0, index=cal, columns=P.MERCATI)
    pos.loc[cal[10]:cal[30], "oro"] = P.QUOTA
    cont = pd.Series(0.0, index=cal)
    df_l, _, c_l = P.simula(_fondi(cal), pos, cont)
    pos2 = -pos
    df_c, _, c_c = P.simula(_fondi(cal), pos2, cont)
    # lungo: nessun prestito; corto: costo in piu' = 2% * 1/4 sui giorni di calendario in cui si e' corti
    gc = pd.Series(cal, index=cal).diff().dt.days.fillna(1)
    prestito = float((0.25 * 0.02 * gc / 365)[cal[11]:cal[31]].sum())
    assert abs((c_c.sum().sum() - c_l.sum().sum()) - (prestito - 0.25 * P.SEC * 1 + 0.25 * P.SEC * 1) ) < 0.25 * 2 * P.SEC + 1e-9


def test_settimane_senza_pubblicazione_ultimo_valore_noto():
    d = pd.DataFrame({"data": pd.to_datetime(["2013-09-24", "2013-10-01", "2013-10-08", "2013-10-22"]),
                      "prod_merc_positions_long": [10, 99, 99, 30], "prod_merc_positions_short": [0, 0, 0, 0], "m_money_positions_long_all": [5, 99, 99, 6],
                      "m_money_positions_short_all": [0, 0, 0, 0], "open_interest_all": [100, 100, 100, 100]})
    sw = P.serie_settimanali(d)
    assert sw["C"].tolist() == [0.1, 0.1, 0.1, 0.3] and sw["buco"].tolist() == [False, True, True, False]       # le settimane restano (si contano)
