"""Verifiche della prova 121 (lanciare: python3 -m pytest stock/ricerca/prova_121/verifiche_prova121.py -q)."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_121 import prova as P

RIS = P.RIS


@pytest.fixture(scope="module")
def dati():
    pr = P.prezzi()
    return pr, {n: P.carica_base(n, pr) for n in (96, 116, 34)}


def test_96_torna_con_i_costi_della_96(dati):
    B = dati[1][96]
    x = P.x_apertura(B["q"], B["spy"], B["c"], sc=P.p96.COMM + P.p96.SCARTO["SPY"], sec=0.0)
    assert np.abs(x - B["saved"]).max() < 1e-9


def test_116_torna_con_la_serie_salvata(dati):
    B = dati[1][116]
    assert np.abs(P.x_base(B, B["spy"]) - B["saved"]).max() < 1e-9


def test_stop_giocattolo():
    idx = pd.date_range("2020-01-01", periods=8, freq="B")
    C = np.array([100, 100, 99, 96, 95, 100, 100, 100.0]); O = np.array([100, 100, 99, 96.5, 95, 100, 100, 100.0])
    class I: pass
    i = I(); i.C, i.O = C, O; i.Cp = np.r_[np.nan, C[:-1]]; i.r = np.nan_to_num(i.C / i.Cp - 1)
    q = np.array([0, 1, 1, 1, 1, 1, 0, 0.0]); c = np.zeros(8)
    B = {"idx": idx, "q": q, "c": c, "tipo": "chiusura"}
    x0 = P.x_chiusura(q, i, c)
    x, st = P.applica_stop(B, x0, i, "fisso", 0.03)           # entrata alla chiusura del giorno 0 (100); chiusura 96 al giorno 3 = -4% -> stop
    assert st["stop"] == 1
    assert abs(x[4] - ((95 / 96 - 1) - P.SC - P.SEC)) < 1e-12   # uscita all'apertura del giorno 4
    assert x[5] == 0 and x[6] == 0
    x, st = P.applica_stop(B, x0, i, "fisso", 0.06)           # mai -6%: nessuno stop
    assert st["stop"] == 0 and np.allclose(x, x0)


def test_conti_mai_sotto_zero_e_minimo_massimo():
    d = pd.read_csv(RIS / "riepilogo.csv")
    assert (d["conto_min"] > 0).all() and (d["min_giorno"] > -0.40).all() and d["nan"].sum() == 0
    assert len(d) == 72


def test_quadratura_delle_basi():
    q = pd.read_json(RIS / "controlli.json")["quadratura"] if False else __import__("json").load(open(RIS / "controlli.json"))["quadratura"]
    assert all(abs(v["scarto"]) < 0.02 for v in q.values())


def test_nessun_dato_dopo_il_2024():
    s = pd.read_csv(RIS / "serie_giornaliere.csv.gz", index_col=0, parse_dates=True)
    assert s.index.max() <= pd.Timestamp("2024-12-31")


def test_il_registro_ha_una_riga_per_ogni_variante():
    assert len(pd.read_csv(P.REGISTRO)) >= 72
