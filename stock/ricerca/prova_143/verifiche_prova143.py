"""Prova 143: verifiche sui conti e sui dati. Uso dalla radice: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_143.verifiche_prova143"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import contanti
from stock.ricerca.prova_143 import offerte as O
from stock.ricerca.prova_143 import prova as P

QUI = Path(__file__).resolve().parent
G = pd.bdate_range("2020-03-02", periods=10)


def barre(prezzi):
    return pd.DataFrame({"o": prezzi, "c": prezzi}, index=G[: len(prezzi)], dtype=float)


def offerta(tipo, **k):
    base = {"tipo": tipo, "simbolo": "ZZZ", "nome": "finta", "ingresso": G[1], "prezzo": 10.0, "sconto": 0.1, "scadenza": G[3],
            "uscita": G[8], "finale": 12.0, "b": barre([10.0] * 10), "ricevuto": None, "br": None, "rapporto": None,
            "div": pd.Series(dtype=float, index=pd.DatetimeIndex([]))}
    base.update(k)
    return base


def senza_interessi(f):
    vero = contanti.contanti_giornalieri
    contanti.contanti_giornalieri = lambda i: pd.Series(0.0, index=pd.DatetimeIndex(i))
    try:
        return f()
    finally:
        contanti.contanti_giornalieri = vero


def conto_vuoto_rende_i_contanti():
    k = P.conto([], {}, G, set(), {})
    assert np.allclose(k["r"].values, contanti.contanti_giornalieri(G).values * (np.arange(len(G)) > 0))


def offerta_in_contanti():
    k = senza_interessi(lambda: P.conto([offerta("contanti")], {}, G, set(), {}))
    atteso = 40_000 - 990 * 1.0005 + 99 * 12 - 100
    assert abs(k["eq"].iloc[-1] - atteso) < 1e-9
    x = P.per_offerta(offerta("contanti"))
    assert abs(x["guadagno"] - (atteso - 40_000)) < 0.01


def scambio():
    o = offerta("scambio", ricevuto="YYY", br=barre([5.0] * 10), rapporto=2.2, finale=None)
    k = senza_interessi(lambda: P.conto([o], {}, G, set(), {}))
    v = 99 * 2.2 * 5.0
    atteso = 40_000 - 990 * 1.0005 + v * (1 - 0.0005 - P.TASSA_SEC) - 100
    assert abs(k["eq"].iloc[-1] - atteso) < 1e-9


def senza_debito_salta_e_con_fondi_si_indebita():
    o = offerta("contanti", prezzo=500.0, b=barre([500.0] * 10), finale=500.0)
    k = senza_interessi(lambda: P.conto([o], {}, G, set(), {}, iniziale=10_000.0))
    assert len(k["saltate"]) == 1 and abs(k["eq"].iloc[-1] - 10_000) < 1e-9
    etf = {"SPY": barre([100.0] * 10)}
    k = senza_interessi(lambda: P.conto([o], etf, G, set(), {"SPY": 1.0}, iniziale=100_000.0))
    assert not k["saltate"] and k["esposizione_max"] > 1.4
    k = senza_interessi(lambda: P.conto([o], etf, G, set(), {"SPY": 1.0}, iniziale=10_000.0))
    assert len(k["saltate"]) == 1 and k["esposizione_max"] <= 2


def cento_dollari():
    a = senza_interessi(lambda: P.conto([offerta("contanti")], {}, G, set(), {}, spesa=0.0))["eq"].iloc[-1]
    b = senza_interessi(lambda: P.conto([offerta("contanti")], {}, G, set(), {}))["eq"].iloc[-1]
    assert abs(a - b - 100) < 1e-9


def niente_periodo_chiuso():
    for f in (QUI / "risultati").glob("*.csv"):
        t = f.read_text()
        assert "2025-" not in t and "2026-" not in t.replace("2026-12-22", ""), f
    for f in (QUI / "dati" / "barre").glob("*.csv"):
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        assert not len(d) or d.index.max() <= pd.Timestamp("2024-12-31"), f
    assert not (QUI / "dati_chiuso").exists()


def operazioni_coerenti():
    o = pd.read_csv(QUI / "risultati" / "operazioni.csv", parse_dates=["ingresso", "uscita"])
    t = pd.read_csv(QUI / "dati" / "offerte_prezzi.csv", parse_dates=["data"])
    e = pd.read_csv(QUI / "esiti.csv", parse_dates=["scadenza"])
    s = pd.read_csv(QUI / "scambi.csv", parse_dates=["data"])
    assert (o.tipo == "contanti").sum() == len(e) and (o.tipo == "scambio").sum() == len(s)
    for r in o[o.tipo == "contanti"].itertuples():
        x = t[(t.simbolo == r.simbolo) & (t.giorno_d1 == f"{r.ingresso:%Y-%m-%d}")].iloc[0]
        assert r.ingresso > x.data and x.sconto >= 0.01 and x.guadagno_al_minimo > 100
    for r in s.itertuples():
        x = o[(o.tipo == "scambio") & (o.simbolo == r.simbolo_madre)].iloc[0]
        assert x.ingresso > r.data


def criterio_dalle_serie():
    r = pd.read_csv(QUI / "risultati" / "rendimenti_giornalieri.csv", index_col=0)
    j = json.loads((QUI / "risultati" / "risultati.json").read_text())
    for v in P.VARIANTI:
        eq = (1 + r[v]).cumprod()
        assert abs(eq.iloc[-1] ** (252 / len(r)) - 1 - j[v]["annuo_conto"]) < 1e-6
        assert abs((eq / eq.cummax().clip(lower=1) - 1).min() - j[v]["discesa"]) < 2e-3


if __name__ == "__main__":
    prove = [conto_vuoto_rende_i_contanti, offerta_in_contanti, scambio, senza_debito_salta_e_con_fondi_si_indebita, cento_dollari,
             niente_periodo_chiuso, operazioni_coerenti, criterio_dalle_serie]
    for f in prove:
        f()
        print("ok", f.__name__)
    print(len(prove), "verifiche passate")
