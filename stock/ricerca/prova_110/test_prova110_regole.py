"""Prova 110: i controlli chiesti dalle regole (ritardo del dato, niente dati dal 2025, seme 110, V4 contraria a 1-3, z solo sui 60 mesi prima)."""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_110 import prova as P


def _giorni():
    return pd.bdate_range("2010-01-01", "2024-12-31")


def _fin(n=200, seme=1):
    rng = np.random.default_rng(seme)
    mesi = pd.period_range("2005-01", periods=n, freq="M")
    D = 100 * np.cumprod(1 + rng.normal(0.005, 0.04, n))
    F = 50 * np.cumprod(1 + rng.normal(0.003, 0.02, n))
    return pd.DataFrame({"D": D, "F": F}, index=mesi)


def test_il_mese_M_non_entra_prima_del_primo_giorno_dopo_la_fine_di_M_piu_1():
    g = _giorni()
    fin = _fin()
    uso = P.data_uso(fin.index, g)
    for m in fin.index[60:70]:
        fine_m1 = (m + 1).end_time.normalize()
        assert uso[m] > fine_m1                                  # strettamente dopo la fine di M+1
        assert uso[m] == g[g > fine_m1][0]                       # ed e' il primo giorno di borsa dopo
    # nel giorno prima della data d'uso il mese M non c'e'; nel giorno d'uso c'e'
    m = fin.index[100]
    s_prima = P.segnali_al_giorno(fin, uso, uso[m] - pd.Timedelta(days=1))
    s_dopo = P.segnali_al_giorno(fin, uso, uso[m])
    assert s_prima["mese"] == m - 1 and s_dopo["mese"] == m


def test_cambiare_i_mesi_non_ancora_usabili_non_cambia_il_segnale():
    g = _giorni()
    fin = _fin()
    uso = P.data_uso(fin.index, g)
    giorno = pd.Timestamp("2018-06-29")
    a = P.segnali_al_giorno(fin, uso, giorno)
    f2 = fin.copy()
    futuro = (uso > giorno).reindex(f2.index).fillna(True).values
    f2.loc[futuro, "D"] *= 7.0
    f2.loc[futuro, "F"] *= 0.1
    b = P.segnali_al_giorno(f2, uso, giorno)
    assert a == b


def test_nessun_dato_dal_2025():
    spy = P.carica_spy()
    assert spy.index.max() <= pd.Timestamp("2024-12-31")
    fin = P.carica_finra()
    uso = P.data_uso(fin.index, spy.index)
    # i mesi dopo il 2024-12 non hanno data d'uso dentro il periodo di sviluppo
    assert uso[fin.index >= pd.Period("2025-01", "M")].isna().all()
    assert uso.dropna().max() <= vault.FINE_SVILUPPO
    st = P.stati_mensili(fin[uso.notna()], uso.dropna(), spy.index, P.tendenza(spy))
    assert (st["primo"] <= vault.FINE_SVILUPPO).all()


def test_seme_110():
    assert P.SEME == 110
    st = pd.Series(np.random.default_rng(0).random(108) < 0.2, index=pd.period_range("2016-01", periods=108, freq="M"))
    g = pd.bdate_range("2016-01-01", "2024-12-31")
    rit = pd.DataFrame({"cc": 0.0004, "f_in": 1.0002, "f_out": 1.0002}, index=g)
    c = pd.Series(0.0001, index=g)
    k1, s1 = P.controllo_a_caso(st, g, rit, c, n=20)
    k2, s2 = P.controllo_a_caso(st, g, rit, c, n=20)
    assert (k1 == k2).all() and np.allclose(s1, s2)
    assert k1.min() >= 12 and k1.max() <= 108 - 12
    assert (k1 == np.random.default_rng(110).integers(12, 108 - 12 + 1, size=20)).all()


def test_V4_e_il_contrario_dei_segni_di_1_3():
    base = {"DD": 0.0, "z": 0.0}
    for g in (-0.5, -0.01, 0.0, 0.2, 0.41, 1.0):
        s = {**base, "G12": g}
        assert P.fuori("V3", s) == (g < 0)                       # V3: debito che scende
        assert P.fuori("V4", s) == (g > 0.40)                    # V4: debito che sale troppo
        assert P.fuori("V6", s) == (P.fuori("V3", s) or P.fuori("V4", s))
        assert not (P.fuori("V3", s) and P.fuori("V4", s))       # mai insieme: segni contrari
    # V1 e V2 escono per il debito che scende dal massimo, V4 per il debito che sale: su un debito in forte crescita V4 e' fuori e V1-V3 dentro
    s = {"G12": 0.8, "DD": 0.0, "z": 0.0}
    assert P.fuori("V4", s) and not (P.fuori("V1", s) or P.fuori("V2", s) or P.fuori("V3", s))
    # su un debito in calo V1-V3 sono fuori e V4 dentro
    s = {"G12": -0.3, "DD": -0.3, "z": 0.0}
    assert P.fuori("V1", s) and P.fuori("V2", s) and P.fuori("V3", s) and not P.fuori("V4", s)


def test_z_usa_solo_i_60_mesi_prima():
    g = _giorni()
    fin = _fin(n=190, seme=3)
    uso = P.data_uso(fin.index, g)
    giorno = pd.Timestamp("2021-03-31")
    s = P.segnali_al_giorno(fin, uso, giorno)
    m = s["mese"]
    R = (fin["D"] / fin["F"])
    i = list(fin.index).index(m)
    prima = R.iloc[i - 60:i]
    atteso = (R.iloc[i] - prima.mean()) / prima.std(ddof=1)
    assert abs(s["z"] - atteso) < 1e-12
    # cambiare i mesi piu' vecchi di 60 mesi prima non cambia z; cambiare il mese M o quelli dentro i 60 mesi si'
    f2 = fin.copy()
    f2.iloc[: i - 60, f2.columns.get_loc("D")] *= 5
    assert abs(P.segnali_al_giorno(f2, uso, giorno)["z"] - s["z"]) < 1e-12
    f3 = fin.copy()
    f3.iloc[i - 30, f3.columns.get_loc("D")] *= 5
    assert abs(P.segnali_al_giorno(f3, uso, giorno)["z"] - s["z"]) > 1e-6
    # la media dei 60 mesi non include M
    assert len(prima) == 60 and m not in prima.index


def test_ordine_all_apertura_del_primo_giorno_del_mese_dopo():
    g = pd.bdate_range("2020-01-01", "2020-04-30")
    app = P.mesi_di_applicazione(g)
    for A, r in app.iterrows():
        assert r["primo"].to_period("M") == A
        assert r["decisione"] < r["primo"] and r["decisione"].to_period("M") == A - 1
