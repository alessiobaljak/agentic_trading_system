"""Prova 54: base del venerdi', lunedi' festa, il Close della domenica e' prima dell'Open del lunedi', z senza sguardo avanti."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_054 import prova as p


def btc_finto(inizio="2023-01-01", fine="2024-12-31"):
    idx = pd.date_range(inizio, fine)
    return pd.DataFrame({"Close": np.arange(1.0, len(idx) + 1) * 100}, index=idx)


def test_base_venerdi_e_domenica():
    b = btc_finto()
    s = p.segnali(b)
    M = pd.Timestamp("2024-06-03")                      # lunedi'
    c = b["Close"]
    assert abs(s.loc[M, "R"] - (c["2024-06-02"] / c["2024-05-31"] - 1)) < 1e-12      # domenica / venerdi'
    assert abs(s.loc[M, "RD"] - (c["2024-06-02"] / c["2024-06-01"] - 1)) < 1e-12     # domenica / sabato


def test_il_close_della_domenica_e_prima_dell_open_del_lunedi():
    # riga D = prezzo alle 00:00 UTC di D+1: la riga della domenica e' lunedi' 00:00 UTC, prima delle 13:30-14:30 UTC dell'asta
    d = pd.Timestamp("2024-06-02")
    fine_riga = d + pd.Timedelta(days=1)                # 00:00 UTC lunedi'
    asta_utc = pd.Timestamp("2024-06-03 13:30")         # 09:30 New York con ora legale (il piu' presto)
    assert fine_riga < asta_utc
    # e il segnale del lunedi' non usa la riga del lunedi' (cambiarla non cambia R)
    b = btc_finto(); s1 = p.segnali(b); b2 = b.copy(); b2.loc["2024-06-03", "Close"] = 1e9
    assert s1.loc["2024-06-03", "R"] == p.segnali(b2).loc["2024-06-03", "R"]


def test_z_senza_sguardo_avanti_e_servono_52():
    rng = np.random.default_rng(1)
    idx = pd.date_range("2023-01-01", "2024-12-31")
    b = pd.DataFrame({"Close": 100 * np.exp(np.cumsum(rng.normal(0, 0.02, len(idx))))}, index=idx)
    s1 = p.segnali(b)
    b2 = b.copy(); b2.loc["2024-07-01":, "Close"] *= 3
    s2 = p.segnali(b2)
    assert np.allclose(s1.loc[:"2024-06-24", "z"].dropna(), s2.loc[:"2024-06-24", "z"].dropna())
    assert s1["z"].iloc[:51].isna().all() and s1["z"].iloc[51:].notna().all()


def test_lunedi_festa_si_salta_ma_il_venerdi_festa_usa_il_calendario():
    b = btc_finto("2023-01-01", "2023-12-31")
    s = p.segnali(b)
    spy_giorni = pd.bdate_range("2023-01-02", "2023-12-29").drop([pd.Timestamp("2023-09-04"), pd.Timestamp("2023-04-07")])   # lunedi' Labor Day e Venerdi' Santo chiusi
    assert pd.Timestamp("2023-09-04") in s.index and pd.Timestamp("2023-09-04") not in spy_giorni      # il lunedi' festa non e' un giorno di ordine
    M = pd.Timestamp("2023-04-10")                       # venerdi' precedente (7/4) chiuso: base = riga del 7/4
    assert abs(s.loc[M, "R"] - (b["Close"]["2023-04-09"] / b["Close"]["2023-04-07"] - 1)) < 1e-12


def test_pesi():
    r = lambda R, RD, z: pd.Series({"R": R, "RD": RD, "z": z})
    assert p.peso(1, r(0.0, 1, 0)) == 0 and p.peso(2, r(0.0, 1, 0)) == -1 and p.peso(4, r(0.0, 1, 0)) == 1
    assert p.peso(3, r(1, 1, 1.0)) == 0 and p.peso(3, r(1, 1, 1.01)) == 1 and p.peso(3, r(1, 1, -1.5)) == -1
    assert p.peso(5, r(1, 1, 5)) == 1 and p.peso(5, r(1, 1, -1)) == -0.5
    assert p.peso(7, r(1, -1, 0)) == 0 and p.peso(7, r(-1, -1, 0)) == -1
    assert p.peso(8, r(1, -1, 0)) == -1
