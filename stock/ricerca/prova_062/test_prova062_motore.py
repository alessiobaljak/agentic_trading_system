"""Prova 62: la media dei 24 non include k; il file k non si usa prima del 9o giorno di borsa dopo; quota mai fuori 0-1,5; il prestito solo sopra 1; costi e tempi."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_062 import prova as p


def giorni_finti(inizio="2018-06-01", fine="2020-06-30"):
    return pd.bdate_range(inizio, fine)


def spy_finto(giorni, seme=1):
    rng = np.random.default_rng(seme)
    c = 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, len(giorni))))
    o = c * (1 + rng.normal(0, 0.002, len(giorni)))
    return pd.DataFrame({"Adj Close": c, "AdjOpen": o}, index=giorni)


def segnale_finto(giorni, z_valori, prima="2019-01-02"):
    d = [giorni[giorni.searchsorted(pd.Timestamp(prima)) + 20 * i] for i in range(len(z_valori))]
    s = pd.DataFrame({"x": 0.0, "z": z_valori}, index=pd.DatetimeIndex(d))
    s["giorno_ordine"] = [p.giorno_ordine(x, giorni) for x in s.index]
    return s


def tassi():
    dff = pd.Series(0.03, index=pd.date_range("2018-01-01", "2020-12-31"))
    return dff, dff * 0 + 0.02


def test_la_media_dei_24_non_include_k():
    x = pd.Series(np.arange(40, dtype=float), index=pd.date_range("2018-01-01", periods=40, freq="15D"))
    z = p.z_da_x(x)
    assert z.iloc[:24].isna().all() and z.iloc[24:].notna().all()
    assert abs(z.iloc[24] - (24 - np.mean(np.arange(0, 24)))) < 1e-12           # media dei valori 0..23, non include il 24
    x2 = x.copy(); x2.iloc[30] = 1e6                                            # cambiare k o dopo non cambia z_k precedenti
    assert p.z_da_x(x2).iloc[29] == z.iloc[29]
    x3 = x.copy(); x3.iloc[5] = 1e6                                             # cambiare un valore dentro i 24 prima cambia z_k
    assert p.z_da_x(x3).iloc[24] != z.iloc[24]


def test_il_file_k_non_si_usa_prima_del_nono_giorno_di_borsa():
    g = giorni_finti()
    assert p.giorno_ordine(g[100], g) == g[109]                                 # ottavo giorno dopo = g[108], ordine il successivo
    sig = segnale_finto(g, [-1.0, 1.0, -1.0])
    qz = p.quote_giornaliere(1, sig, g)
    primo = sig["giorno_ordine"].iloc[0]
    assert qz["q"][:primo].iloc[:-1].isna().all() and qz["q"].loc[primo] == 1.5
    sec = sig["giorno_ordine"].iloc[1]
    assert qz["q"].loc[g[g.get_loc(sec) - 1]] == 1.5 and qz["q"].loc[sec] == 0.5   # il giorno prima c'e' ancora la quota vecchia


def test_il_file_oltre_la_fine_non_entra():
    g = pd.bdate_range("2024-11-01", "2024-12-31")
    assert p.giorno_ordine(g[-3], g) is None


def test_quota_mai_fuori_da_0_a_1_5_e_prestito_solo_sopra_1():
    g = giorni_finti(); px = spy_finto(g); dff, dtb3 = tassi()
    sig = segnale_finto(g, [-1.0, 1.0, -1.0, 1.0, 0.0])
    for v in p.VARIANTI:
        df, q = p.serie_variante(v, sig, px, dff, dtb3)
        assert df["peso"].min() >= 0 and df["peso"].max() <= 1.5
    df4, _ = p.serie_variante(4, sig, px, dff, dtb3)
    assert (df4["peso"] >= 1.0).all()
    uno = df4[(df4["peso"] == 1.0) & (df4["peso"].shift(1) == 1.0)]
    assert len(uno) > 5 and np.allclose(uno["interessi"], 0.0)                    # quota 1: ne' prestito ne' contanti
    df3, _ = p.serie_variante(3, sig, px, dff, dtb3)
    zero = df3[(df3["peso"] == 0) & (df3["peso"].shift(1) == 0)]
    assert len(zero) > 5 and (zero["interessi"] >= 0).all() and (zero["interessi"] > 0).any()   # tutto in contanti: solo interessi attivi
    df1, _ = p.serie_variante(1, sig, px, dff, dtb3)
    ferma = df1[(df1["peso"] == 1.5) & (df1["peso"].shift(1) == 1.5) & (df1.index.to_series().diff().dt.days == 1)]
    assert len(ferma) > 5 and np.allclose(ferma["interessi"], -0.5 * (0.03 + 0.01) / 360, atol=1e-12)   # prestito sul solo 0,5 sopra 1


def test_costi_sulla_quota_scambiata_e_tassa_sulle_vendite():
    g = giorni_finti(); px = spy_finto(g); dff, dtb3 = tassi()
    sig = segnale_finto(g, [-1.0, 1.0, -1.0])
    df, _ = p.serie_variante(1, sig, px, dff, dtb3)
    c = df["costo"]
    sec = sig["giorno_ordine"].iloc[1]; terzo = sig["giorno_ordine"].iloc[2]
    assert abs(c.loc[sec] - (1.0 * p.COSTO_LATO + 1.0 * p.TASSA_SEC)) < 1e-15          # da 1,5 a 0,5: vendita di 1,0
    assert abs(c.loc[terzo] - 1.0 * p.COSTO_LATO) < 1e-15                              # da 0,5 a 1,5: acquisto di 1,0, niente tassa
    assert abs(c.iloc[0] - 1.5 * p.COSTO_LATO) < 1e-15                                 # il primo giorno: acquisto di 1,5
    assert (c[~df["cambio"]] == 0).all()


def test_giorno_del_cambio_vecchia_quota_fino_all_apertura():
    g = giorni_finti(); px = spy_finto(g); dff, dtb3 = tassi()
    sig = segnale_finto(g, [-1.0, 1.0])
    df, _ = p.serie_variante(1, sig, px, dff, dtb3)
    t = sig["giorno_ordine"].iloc[1]; i = g.get_loc(t)
    r_on = px["AdjOpen"].iloc[i] / px["Adj Close"].iloc[i - 1] - 1
    r_cc = px["Adj Close"].iloc[i] / px["Adj Close"].iloc[i - 1] - 1
    assert abs(df.loc[t, "lordo"] - (1.5 * r_on + 0.5 * (r_cc - r_on))) < 1e-12
    ieri = g[i - 1]
    assert abs(df.loc[ieri, "lordo"] - 1.5 * (px["Adj Close"].iloc[i - 1] / px["Adj Close"].iloc[i - 2] - 1)) < 1e-12


def test_dati_veri_nessuna_data_dopo_la_fine():
    """Le date dello sviluppo sono sempre 169; quelle dopo il 2024 ci sono solo perché la 62 è stata aperta il 17 dicembre 2026."""
    from stock.ricerca import vault
    d = p.date_liquidazione()
    sviluppo = [x for x in d if x <= pd.Timestamp("2024-12-31")]
    assert d[0] == pd.Timestamp("2017-12-29") and len(sviluppo) == 169 and (len(d) == 169 or vault.aperta(62))
