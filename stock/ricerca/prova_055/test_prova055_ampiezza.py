"""Prova 55: ritardo di un giorno, azioni senza 252 giorni escluse, universo del mese (non di oggi)."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_055 import prova as p

GIORNI = pd.bdate_range("2019-01-01", "2020-12-31")


def _lungo(serie: dict) -> pd.DataFrame:
    righe = []
    for s, (inizio, valori) in serie.items():
        idx = GIORNI[GIORNI.get_loc(pd.Timestamp(inizio)):][:len(valori)]
        righe.append(pd.DataFrame({"simbolo": s, "ora": idx, "Close": valori[:len(idx)]}))
    return pd.concat(righe)


def _universo(simboli, mesi):
    return pd.DataFrame([{"mese": m, "simbolo": s} for m in mesi for s in simboli])


def test_azioni_con_meno_di_252_giorni_escluse():
    n = len(GIORNI)
    vecchia = np.linspace(10, 20, n)                      # sempre sopra la sua media: sale
    nuova = np.linspace(10, 5, 100)                       # solo 100 barre, in calo
    d = _lungo({"A": (GIORNI[0], vecchia), "N": (GIORNI[300], nuova)})
    mesi = pd.date_range("2019-01-01", "2020-12-01", freq="MS")
    a = p.ampiezza(d, _universo(["A", "N"], mesi), GIORNI)
    giorno = GIORNI[320]                                  # N ha 21 barre: non conta
    assert a.loc[giorno, "N"] == 1 and a.loc[giorno, "B200"] == 1.0
    assert a.loc[giorno, "N_universo"] == 2
    assert np.isnan(a.loc[GIORNI[100], "B200"])         # prima di 252 barre nessuna quota


def test_universo_del_mese_non_di_oggi():
    n = len(GIORNI)
    d = _lungo({"A": (GIORNI[0], np.linspace(10, 20, n)), "B": (GIORNI[0], np.linspace(20, 10, n))})
    u = pd.concat([_universo(["A"], pd.date_range("2019-01-01", "2020-05-01", freq="MS")),      # B entra solo da giugno 2020
                   _universo(["A", "B"], pd.date_range("2020-06-01", "2020-12-01", freq="MS"))])
    a = p.ampiezza(d, u, GIORNI)
    assert a.loc["2020-03-02", "N"] == 1 and a.loc["2020-03-02", "B200"] == 1.0      # B (in calo) non c'è ancora
    assert a.loc["2020-07-01", "N"] == 2 and a.loc["2020-07-01", "B200"] == 0.5


def test_ritardo_di_un_giorno_il_segnale_di_t_guadagna_da_t_plus_2():
    idx = pd.bdate_range("2020-01-01", periods=12)
    r = pd.Series(0.01, index=idx)
    pos = pd.Series(np.nan, index=idx)
    pos.iloc[4:] = 0.0
    pos.iloc[5] = 1.0                                     # p(5)=1 solo quel giorno
    df = p.rendimenti(pos, r, 4)
    assert df["peso"].loc[idx[7]] == 1.0                  # tenuto dalla chiusura di 6 a quella di 7: guadagna il giorno 7
    assert (df["peso"].drop(idx[7]) == 0).all()
    assert df["lordo"].loc[idx[6]] == 0 and df["lordo"].loc[idx[7]] == 0.01
    assert df["costo"].loc[idx[6]] > 0                    # l'ordine è alla chiusura di t+1 = 6
    assert df.index[0] == idx[5]


def test_misura_senza_sguardo_avanti():
    n = len(GIORNI)
    rng = np.random.default_rng(1)
    base = 10 + np.cumsum(rng.normal(size=n))
    d1 = _lungo({"A": (GIORNI[0], base)})
    mod = base.copy(); mod[500:] = 1e3
    d2 = _lungo({"A": (GIORNI[0], mod)})
    u = _universo(["A"], pd.date_range("2019-01-01", "2020-12-01", freq="MS"))
    a1, a2 = p.ampiezza(d1, u, GIORNI), p.ampiezza(d2, u, GIORNI)
    assert np.allclose(a1.iloc[:499][["B200", "B50", "NHL"]].dropna(), a2.iloc[:499][["B200", "B50", "NHL"]].dropna())


def test_attiva_per_dura_63_giorni_e_si_rinnova():
    t = pd.Series(False, index=pd.RangeIndex(200)); t.iloc[10] = True
    v = p.attiva_per(t, 63)
    assert v.iloc[10] == 1 and v.iloc[72] == 1 and v.iloc[73] == 0 and v.sum() == 63
    t.iloc[50] = True
    assert p.attiva_per(t, 63).iloc[112] == 1
