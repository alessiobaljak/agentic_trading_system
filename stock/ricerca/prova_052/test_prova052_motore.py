"""Test della prova 52: settimane lunedì-domenica, ritardo del lunedì, pagine tolte, nessun dato dopo il 2024."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_052 import prova as P


def _giornaliere(n_pagine=3, inizio="2015-07-01", fine="2024-12-31", seme=0):
    g = pd.date_range(inizio, fine, freq="D")
    r = np.random.default_rng(seme)
    return {f"P{i}": pd.Series(r.integers(100, 200, len(g)).astype(float), index=g) for i in range(n_pagine)}


def test_settimane_lunedi_domenica_intere():
    w = P.settimanali(_giornaliere())
    assert (w.index.dayofweek == 0).all()
    assert w.index[0] == pd.Timestamp("2015-07-06")           # il 1-5 luglio 2015 è una settimana parziale
    assert w.index[-1] == pd.Timestamp("2024-12-23")          # 30-31 dicembre 2024: settimana incompleta
    g = _giornaliere(1)["P0"]
    assert w["P0"].iloc[0] == g["2015-07-06":"2015-07-12"].sum()


def test_prima_settimana_con_storia_e_ordine_del_lunedi():
    w = P.settimanali(_giornaliere())
    pw = P.pesi_varianti(w)
    assert pw[1].index[0] == pd.Timestamp("2016-07-04")        # 52 settimane di storia da 6 luglio 2015
    giorni = pd.bdate_range("2015-07-01", "2024-12-31")
    o = P.a_ordini(pw[1], giorni)
    assert o.index[0] == pd.Timestamp("2016-07-11")            # lunedì dopo la settimana 4-10 luglio
    assert o.index[-1] == pd.Timestamp("2024-12-30")


def test_lunedi_festa_ordine_il_martedi():
    giorni = pd.DatetimeIndex([d for d in pd.bdate_range("2016-01-01", "2016-02-29") if d != pd.Timestamp("2016-01-18")])
    p = pd.Series([0.5], index=[pd.Timestamp("2016-01-11")])   # la settimana 11-17 gennaio si conosce il 18 (festa): ordine il 19
    assert P.a_ordini(p, giorni).index[0] == pd.Timestamp("2016-01-19")


def test_segnali_senza_guardare_la_settimana_dopo():
    d = _giornaliere(10)
    w = P.settimanali(d)
    s1 = P.pesi_varianti(w)
    w2 = w.copy()
    w2.iloc[-1] *= 1000                                         # cambiare l'ultima settimana non cambia i pesi precedenti
    s2 = P.pesi_varianti(w2)
    for v in (1, 4, 6):
        assert s1[v].iloc[:-1].equals(s2[v].iloc[:-1])


def test_pesi_delle_varianti():
    w = P.settimanali(_giornaliere(10))
    pw = P.pesi_varianti(w)
    assert pw[1].between(-1, 1).all() and (pw[2] >= 0).all() and (pw[5] >= 0).all()
    assert set(pw[6].unique()) <= {0.0, 1.0}
    assert np.allclose(pw[7], -pw[4])                           # contrario esatto (con il taglio a -1/+1 simmetrico)
    assert (pw[1] == pw[1].round(1)).all()                      # gradini di 1/10 con 10 pagine


def test_pagine_tolte_e_nucleo(monkeypatch):
    g = pd.date_range("2015-07-01", "2024-12-31", freq="D")
    buona = pd.Series(100.0, index=g)
    bucata = buona.copy().iloc[: int(len(g) * 0.9)]            # 10% di giorni senza dato: si toglie
    dati = {p: (bucata if p == "Debt" else buona) for p in P.PAGINE}
    monkeypatch.setattr(P, "carica", lambda p: dati[p])
    tenute, rapporto = P.pagine_buone()
    assert "Debt" not in tenute and len(tenute) == 9
    assert rapporto["Debt"]["tenuta"] is False


def test_nessun_dato_dopo_il_2024():
    from stock.ricerca import vault
    s = pd.Series(1.0, index=pd.date_range("2024-12-25", "2025-01-10"))
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(s, prova=52)
    assert vault.taglia(s).index.max() == pd.Timestamp("2024-12-31")
