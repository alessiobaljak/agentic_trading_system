"""Test brevi della prova 167 (dati finti, più un confronto sulle serie salvate se ci sono)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_167 import prova as P

RIS = Path(__file__).parent / "risultati"


def finto(giorni=400, titoli=320):
    rng = np.random.default_rng(1)
    cal = pd.bdate_range("2018-01-01", periods=giorni)
    nt = rng.normal(0, 0.01, (giorni, titoli))
    notte = pd.DataFrame(nt, index=cal)
    B = {"cal": cal, "col": notte.columns, "nt": nt, "nt_asta": nt, "sg": P.segnale(notte).to_numpy(), "gruppo": np.full(nt.shape, 2, np.int8),
         "el": {"1500": np.ones(nt.shape, bool), "501-1500": np.ones(nt.shape, bool)}}
    return {"1500": B, "500": {**B, "el": {"500": np.ones(nt.shape, bool)}}, "cal": cal, "spy_notte": np.full(giorni, 0.001), "spy_notte_asta": np.full(giorni, 0.001)}, notte


TT = {"top100": (0.0, 0.0), "altre": (0.0, 0.0), "501-1500": (0.0001, 0.0002)}


def test_segnale_troncato_identico():
    _, notte = finto()
    intero = P.segnale(notte)
    for d in (260, 333):
        pd.testing.assert_series_equal(P.segnale(notte.iloc[: d + 1]).iloc[-1], intero.iloc[d])


def test_conto_di_un_giorno():
    T, _ = finto()
    s = P.serie(T, "V1", TT)
    i = 300
    B = T["1500"]
    L, C = P.scegli(B, i, "1500", 50, 50)
    lordo = 0.01 * (B["nt"][i + 1][L].sum() - B["nt"][i + 1][C].sum())
    gg = (B["cal"][i + 1] - B["cal"][i]).days
    atteso = lordo - 0.0003 - P.SEC - P.PRESTITO * gg * 0.5
    assert s.at[B["cal"][i + 1], "netto"] == pytest.approx(atteso, abs=1e-12)
    assert len(set(L) & set(C)) == 0


def test_spy_al_ribasso():
    T, _ = finto()
    i = 300
    B = T["1500"]
    s = P.serie(T, "V5", TT)
    L, C = P.scegli(B, i, "1500", 50, 0)
    assert len(C) == 0
    atteso = 0.01 * B["nt"][i + 1][L].sum() - 0.5 * 0.001
    assert s.at[B["cal"][i + 1], "lordo"] == pytest.approx(atteso, abs=1e-12)


def test_azioni_intere():
    T, _ = finto()
    raw = np.full((400, 320), 30.0)
    spy = np.full(400, 400.0)
    x, inv, salt = P.serie_intera(T, "V2", TT, raw * 2, spy, 10_000, 0.0)      # 50 $ a nome, titoli da 60 $: niente
    assert salt.mean() == 1.0 and inv.sum() == 0 and (x == 0).all()
    x, inv, salt = P.serie_intera(T, "V5", TT, raw, spy, 10_000, 0.0)      # 100 $ a nome: 3 azioni = 90 $; SPY 11 quote
    assert inv[0, 0] == pytest.approx(0.45) and inv[0, 1] == pytest.approx(0.44) and salt.mean() == 0


def test_niente_dopo_il_2024_e_riproduzione_13():
    f = RIS / "serie_barre.csv"
    if not f.exists():
        pytest.skip("serie non ancora calcolate")
    s = pd.read_csv(f, index_col=0, parse_dates=True)
    assert s.index.max() <= pd.Timestamp("2024-12-31")
    r = pd.read_csv(RIS.parent.parent / "prova_013" / "risultati" / "serie_1.csv", index_col=0, parse_dates=True)
    com = s.index.intersection(r.index)
    assert len(com) > 2000
    assert np.abs(s.loc[com, "13"] - r.loc[com, "netto"]).max() < 1e-4
