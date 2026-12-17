"""Prove delle regole della prova 90 (dati finti, tranne l'ultima: il caricatore vero).  python3 -m pytest stock/ricerca/prova_090 -q"""
from types import SimpleNamespace

import numpy as np
import pandas as pd

from stock.ricerca.prova_090 import prova as P


def ts(s):
    """New York -> UTC senza fuso, datetime64[ns]."""
    return np.array([pd.Timestamp(s, tz="America/New_York").tz_convert("UTC").tz_localize(None)], dtype="datetime64[ns]")


CAL = pd.DatetimeIndex(["2024-03-08", "2024-03-11", "2024-03-12", "2024-03-13"])


def test_ora_legale():
    b = P.limiti_16(pd.DatetimeIndex(["2016-03-10", "2016-03-14", "2016-11-03", "2016-11-07"]))
    ore = [pd.Timestamp(x).hour for x in b]
    assert ore == [21, 20, 20, 21]          # inverno 21 UTC, legale 20 UTC


def test_nessun_deposito_dopo_le_16_di_t():
    B = P.limiti_16(CAL)
    vuoto = np.array([], dtype="datetime64[ns]")
    prima = ts("2024-03-12 15:59:59"); dopo = ts("2024-03-12 16:00:01"); esatto = ts("2024-03-12 16:00:00")
    assert P.conta_finestre(prima, B).tolist() == [0, 0, 1, 0]
    assert P.conta_finestre(esatto, B).tolist() == [0, 0, 1, 0]          # le 16:00 esatte chiudono il giorno t
    assert P.conta_finestre(dopo, B).tolist() == [0, 0, 0, 1]            # dopo le 16:00 conta per il giorno dopo
    # il weekend e le sere prima valgono per il lunedi'
    assert P.conta_finestre(ts("2024-03-09 10:00:00"), B).tolist() == [0, 1, 0, 0]


def test_voci_escluse():
    assert P.tipo_8k("9.01") == "X" and P.tipo_8k("5.07") == "X"
    assert P.tipo_8k("2.02,9.01") == "N" and P.tipo_8k("5.07,9.01") == "N" and P.tipo_8k("5.02") == "N" and P.tipo_8k("") == "N"


def test_classi():
    B = P.limiti_16(pd.DatetimeIndex(pd.bdate_range("2024-01-01", periods=400)))
    base = np.array(["2024-12-01T12:00:00"], dtype="datetime64[ns]")      # 8-K di tre mesi fa: la societa' e' attiva
    vuoto = np.array([], dtype="datetime64[ns]")
    i = 300
    notizia = np.sort(np.concatenate([base, np.array([B[i] - np.timedelta64(3600, "s")])]).astype("datetime64[ns]"))
    c = P.classe_societa(notizia, vuoto, vuoto, B)
    assert c[i] == 1.0 and c[i + 1] == 0.0
    c2 = P.classe_societa(base, np.array([B[i] - np.timedelta64(60, "s")]), vuoto, B)
    assert c2[i] == -1.0                                                  # solo un 8-K escluso: ne' con ne' senza
    c3 = P.classe_societa(base, vuoto, np.array([B[i] - np.timedelta64(60, "s")]), B)
    assert c3[i] == -1.0                                                  # un NT: non e' «senza notizia»
    assert np.isnan(P.classe_societa(vuoto, vuoto, vuoto, B)[i])         # nessun 8-K nell'anno: non si classifica


def test_controllo_sposta_30():
    cls = np.arange(100, dtype=float)
    s = P.sposta_righe(cls, 30)
    assert np.isnan(s[:30]).all() and s[30] == 0 and s[99] == 69


def finto(T=30):
    rng = np.random.default_rng(7)
    cal = pd.bdate_range("2024-01-02", periods=T)
    n = 3
    ovn = rng.normal(0, 0.005, (T, n + 1)); intra = rng.normal(0, 0.01, (T, n + 1))
    return SimpleNamespace(cal=cal, OVN=ovn, INTRA=intra, spy=n, vendibile=np.array([True] * n + [False]))


def test_entrata_all_apertura_di_t_piu_1():
    M = finto()
    bz = pd.DataFrame({"riga": [10], "col": [0], "verso": [1], "classe": [0.0], "classe_30": [1.0], "rango": [10.0], "entrata_ok": [True]})
    o = P.operazioni(M, bz, "V1")
    assert o[0]["entrata"] == 11 and o[0]["uscita"] == 15 and o[0]["lato"] == -1     # contro il balzo in su: corto
    assert P.operazioni(M, bz, "V5")[0]["uscita"] == 12
    assert P.operazioni(M, bz, "V2") == []                                           # la 2 vuole i con notizia
    o6 = P.operazioni(M, bz, "V6")                                                   # il controllo guarda la classe di 30 giorni prima (con -> nel verso)
    assert o6[0]["lato"] == 1 and o6[0]["quota"] == 0.5


def test_copertura_spy_pareggia_le_gambe():
    M = finto()
    ops = [{"entrata": 6, "uscita": 10, "col": 0, "lato": 1, "et": "S", "quota": 1.0, "rango": 10.0, "t": 5},
           {"entrata": 6, "uscita": 10, "col": 1, "lato": -1, "et": "S", "quota": 1.0, "rango": 30.0, "t": 5},
           {"entrata": 8, "uscita": 12, "col": 2, "lato": -1, "et": "C", "quota": 1.0, "rango": 300.0, "t": 7}]
    s = P.simula(M, ops, np.zeros(len(M.cal)), inizio=3)
    assert s["netto_max"] < 1e-12
    assert len(s["chiuse"]) == 3


def test_peso_massimo_e_quota():
    M = finto()
    ops = [{"entrata": 6, "uscita": 7, "col": c, "lato": 1, "et": "S", "quota": 1.0, "rango": 10.0, "t": 5} for c in range(3)]
    s = P.simula(M, ops, np.zeros(len(M.cal)), inizio=3)
    assert abs(s["chiuse"]["valore_uscita"].max() - 0.025) < 0.01                    # 2,5% del capitale (circa, dopo i rendimenti)


def test_nessun_dato_dal_2025():
    M = P.Mercato()
    assert M.cal.max() <= pd.Timestamp("2024-12-31")
    assert pd.Timestamp(M.B.max()) <= pd.Timestamp("2025-01-01")
