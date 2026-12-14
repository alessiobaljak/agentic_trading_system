"""Test della prova 58: tempi del segnale, isteresi, miscele, salti nei dati."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_058 import prova as P


def pannello(S, uvxy=None, svxy=None, spys=None):
    n = len(S)
    idx = pd.bdate_range("2020-01-01", periods=n)
    return pd.DataFrame({"UVXY": uvxy if uvxy is not None else np.full(n, 10.0), "SVXY": svxy if svxy is not None else np.full(n, 50.0),
                         "VIX": np.asarray(S, float) * 20.0, "VIX3M": np.full(n, 20.0), "SPY": np.full(n, 300.0),
                         "SPYs": pd.Series(spys if spys is not None else [False] * n, index=idx, dtype=object)}, index=idx)


def test_isteresi_1_00_e_0_95():
    S = [0.80, 0.99, 1.00, 0.97, 0.95, 0.949, 0.99, 1.0]
    sg = P.segnali(pannello(S))
    # acceso da 1,00; a 0,97 e a 0,95 resta acceso; sotto 0,95 si spegne; 0,99 non riaccende; 1,00 riaccende
    assert list(sg["tempesta"]) == [False, False, True, True, True, False, False, True]


def test_stato_iniziale_spento():
    assert not P.segnali(pannello([0.97, 0.97]))["tempesta"].any()


def test_segnale_di_t_solo_da_chiusura_t_piu_1():
    # tempesta accesa solo nel giorno 3 (indice): ordine alla chiusura del giorno 4; il guadagno del giorno 4 non c'e', quello del 5 si
    S = [0.8] * 3 + [1.1] + [0.8] * 6
    uv = np.array([10, 10, 10, 10, 10, 20, 20, 20, 20, 20.0])
    p = pannello(S, uvxy=uv)
    sg = P.segnali(p)
    df = P.simula(3, p, sg)                                  # la prima riga (giorno 0) e' tolta: riga k = giorno k+1
    assert df["UVXY_dentro"].iloc[3] == 1.0                  # giorno 4: comprato alla chiusura
    assert df["UVXY_dentro"].iloc[2] == 0.0
    assert df["lordo"].iloc[3] == 0.0                        # nessun guadagno il giorno dell'ordine
    assert df["lordo"].iloc[4] == pytest.approx(0.2, abs=1e-3)   # giorno 5: +100% sul 20% del conto


def test_nessun_dato_dopo_t_nel_segnale():
    S = [0.8, 0.8, 1.2, 0.8, 0.8, 0.8]
    a = P.segnali(pannello(S))
    S2 = list(S)
    S2[4] = 3.0
    b = P.segnali(pannello(S2))
    assert a.iloc[:4].equals(b.iloc[:4])                     # il cambio del giorno 4 non tocca i segnali dei giorni prima


def test_miscele_mai_oltre_1_e_mai_insieme():
    rng = np.random.default_rng(1)
    S = np.clip(rng.normal(0.95, 0.12, 400), 0.6, 1.4)
    p = pannello(S, uvxy=10 * np.cumprod(1 + rng.normal(0, .05, 400)), svxy=50 * np.cumprod(1 + rng.normal(0, .03, 400)), spys=list(rng.random(400) < 0.5))
    sg = P.segnali(p)
    for v in (1, 2, 3, 4, 5, 6):
        df = P.simula(v, p, sg)
        assert (df["peso"] <= 1.0 + 1e-9).all() and (df["peso"] >= 0).all()
        assert ((df["SVXY_dentro"] + df["UVXY_dentro"]) <= 1.0).all()
    assert not (sg["tempesta"] & sg["v2"]).any()             # premio e protezione non si sovrappongono
    k = sg.index[sg["tempesta"]][0]
    assert P.bersaglio(5, sg.loc[k]) == ("UVXY", 0.20)


def test_v4_entra_solo_con_spys():
    S = [0.8, 1.1, 1.1, 1.1, 0.9, 0.8]
    sp = [False, False, True, False, False, False]
    sg = P.segnali(pannello(S, spys=sp))
    assert list(sg["dentro4"]) == [False, False, True, True, False, False]


@pytest.mark.skipif(not (P.DATI / "p58_yahoo_SVXY.csv").exists(), reason="dati non scaricati")
def test_salti_di_febbraio_2018_e_marzo_2020_nei_dati():
    d = P.carica()
    r = d["SVXY"]["Close"].pct_change()
    assert r.loc["2018-02-06"] < -0.80 and r.loc["2018-02-05"] < -0.25
    u = d["UVXY"]["Close"].pct_change()
    assert u.loc["2018-02-05"] > 0.6 and u.loc["2020-03-16"] > 0.5
    assert max(d[k].index.max() for k in ("UVXY", "SVXY", "VIX", "VIX3M")) <= pd.Timestamp("2024-12-31")
    for k in ("UVXY", "SVXY"):
        assert (abs(d[k]["Close"].pct_change().dropna()) < 0.90).all()   # nessun raggruppamento non aggiustato
