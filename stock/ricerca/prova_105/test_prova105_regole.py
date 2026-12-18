"""Test della prova 105: ritardo di un giorno, prezzi <= 0 mancanti, V4 contrario di V1, finestra dei 60 mesi solo passata, seme 7, nessun dato dal 2025."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_105 import prova as P


def test_ritardo_di_un_giorno():
    cal = pd.bdate_range("2020-01-01", "2020-03-31")
    sig = P.segnali_mensili(cal, "2020-02", "2020-02")
    t0 = sig["T0"][0]
    assert t0 == pd.Timestamp("2020-02-28") and sig["D"][0] == pd.Timestamp("2020-02-27")      # il prezzo e' del giorno PRIMA
    s = pd.Series([100.0, 110.0, 999.0], index=pd.to_datetime(["2020-01-27", "2020-02-27", "2020-02-28"]))
    assert abs(P.variazione(s, sig["D"][0], 1) - 0.10) < 1e-12                                  # il 999 del giorno T0 non entra


def test_prezzi_non_positivi_sono_mancanti():
    wti = P.leggi_fred("DCOILWTICO")
    assert pd.Timestamp("2020-04-20") not in wti.index and (wti > 0).all()
    assert P.prezzo_fino(wti, "2020-04-20") == P.prezzo_fino(wti, "2020-04-17")                # vale l'ultimo valido


def test_v4_e_il_contrario_della_v1():
    spy, serie = P.carica()
    tab = P.pesi_mensili(P.segnali_mensili(spy.index, "2015-01", "2024-11"), serie)
    assert (tab["V1"] + tab["V4"] == 1).all()
    i = tab.index[tab["wti1"] == tab["wti1"].dropna().iloc[0]][0]
    assert (tab.loc[tab["wti1"] <= 0, "V1"] == 1).all() and (tab.loc[tab["wti1"] > 0, "V4"] == 1).all()


def test_finestra_60_mesi_solo_passato():
    assert P.rango([1, 2, 3], 2) == 0.5
    sig = pd.DataFrame({"mese": range(80), "T0": pd.date_range("2000-01-31", periods=80, freq="ME"), "D": pd.date_range("2000-01-30", periods=80, freq="ME")})
    serie = {"WTI": pd.Series(np.linspace(20, 120, 3000), index=pd.bdate_range("1999-01-01", periods=3000)), "BRENT": pd.Series(dtype=float)}
    t1 = P.pesi_mensili(sig, serie)
    sig2 = sig.copy(); serie2 = {"WTI": serie["WTI"].copy(), "BRENT": serie["BRENT"]}
    serie2["WTI"].loc[serie2["WTI"].index > sig["D"].iloc[70]] *= 5                              # cambiare il futuro non cambia il peso del mese 70
    t2 = P.pesi_mensili(sig2, serie2)
    assert t1["V5"].iloc[70] == t2["V5"].iloc[70] and t1["V5"].iloc[30] == t2["V5"].iloc[30]


def test_seme_7_riproducibile():
    assert P.SEME == 7 and P.N_CASO == 1000 and P.SPOSTA_MIN == 6
    a = np.random.default_rng(P.SEME).integers(6, 103, 5); b = np.random.default_rng(7).integers(6, 103, 5)
    assert (a == b).all()


def test_nessun_dato_dal_2025():
    spy, serie = P.carica()
    assert spy.index.max() <= pd.Timestamp("2024-12-31")
    assert all(s.index.max() <= pd.Timestamp("2024-12-31") for s in serie.values())
    sig = P.segnali_mensili(spy.index)
    assert sig["T0"].max() <= pd.Timestamp("2024-11-30")
