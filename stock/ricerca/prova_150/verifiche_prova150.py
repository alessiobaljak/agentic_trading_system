"""Verifiche della prova 150. Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_150.verifiche_prova150"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_150 import prova as P

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"


def serie():
    return pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)


def yahoo(s):
    return pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True)


def verifica_periodo_chiuso():
    for f in DATI.glob("*.csv"):
        assert pd.read_csv(f, index_col=0, parse_dates=True).index.max() <= pd.Timestamp("2024-12-31"), f.name
    assert serie().index.max() == pd.Timestamp("2024-12-31") and serie().index.min() == pd.Timestamp("2016-01-04")
    assert "150" not in json.loads((QUI.parent / "aperture.json").read_text())


def verifica_controllo_dati():
    t = pd.read_csv(RIS / "controllo_dati.csv")
    fuori = t[(t["diff_punti"].abs() >= 0.5) | (t["diff_div_punti"].abs() >= 0.5)]
    assert set(zip(fuori["simbolo"], fuori["anno"])) == {("XLU", 2016), ("SPY", 2016)}
    assert (t[t.simbolo != "SSO"]["n_div_yahoo"] == 4).all()


def a_mano(su, giu, sedute):
    """Conto rifatto a quote, senza il simulatore della prova."""
    d = {s: yahoo(s) for s in ("XLU", "SPY", "SSO")}
    cal = d["SPY"].index
    C = {s: d[s]["AdjClose"].to_numpy() for s in d}
    O = {s: (d[s]["Open"] * d[s]["AdjClose"] / d[s]["Close"]).to_numpy() for s in d}
    costo = {"SPY": 0.0002, "XLU": 0.0005, "SSO": 0.0005}
    tbill = P.contanti_giornalieri(cal).to_numpy()
    q, cassa, val, partito = {s: 0.0 for s in d}, 1.0, [], False
    for i, g in enumerate(cal):
        if partito:
            cassa += cassa * tbill[i] if cassa >= 0 else cassa * 0.0675 * (g - cal[i - 1]).days / 360
        if i > sedute and g.year >= 2015 and g.isocalendar()[1] != cal[i - 1].isocalendar()[1]:
            partito = True
            R = (C["XLU"][i - 1] / C["SPY"][i - 1]) / (C["XLU"][i - 1 - sedute] / C["SPY"][i - 1 - sedute]) - 1
            pesi = su if R > 0 else giu
            eq = cassa + sum(q[s] * O[s][i] for s in q)
            k = 0.0
            for _ in range(10):
                n = {s: pesi.get(s, 0.0) * (eq - k) / O[s][i] for s in q}
                k = sum(abs(n[s] - q[s]) * O[s][i] * costo[s] + max(0.0, q[s] - n[s]) * O[s][i] * 20.6e-6 for s in q)
            q, cassa = n, eq - k - sum(n[s] * O[s][i] for s in q)
        val.append(cassa + sum(q[s] * C[s][i] for s in q))
    return pd.Series(val, index=cal).pct_change().loc["2016":]


def verifica_conto_a_mano():
    x = serie()
    for v, (su, giu, sedute) in P.VARIANTI.items():
        m = a_mano(su, giu, sedute)
        assert np.abs(m - x[v]).max() < 1e-6, (v, np.abs(m - x[v]).max())


def verifica_nessuno_sguardo_avanti():
    """Con i dati tagliati al 30 giugno 2020 i rendimenti fino a quel giorno non cambiano."""
    C, O = P.dati("yahoo")
    c = P.contanti_giornalieri(C.index).to_numpy()
    for v in P.VARIANTI:
        for ora in ("apertura", "chiusura", "apertura_t2"):
            tutto = P.simula(v, C, O, c, ora)["x"].loc[:"2020-06-30"]
            n = int((C.index <= "2020-06-30").sum())
            corto = P.simula(v, C.iloc[:n], O.iloc[:n], c[:n], ora)["x"]
            assert np.abs(tutto - corto).max() < 1e-12, (v, ora)


def verifica_costi_tolgono():
    C, O = P.dati("yahoo")
    c = P.contanti_giornalieri(C.index).to_numpy()
    for v in P.VARIANTI:
        a, b = P.simula(v, C, O, c)["x"].loc["2016":], P.simula(v, C, O, c, costi=False)["x"].loc["2016":]
        assert P.annuo(a) < P.annuo(b) < P.annuo(a) + 0.06, v


def verifica_controllo_invertito():
    C, O = P.dati("yahoo")
    c = P.contanti_giornalieri(C.index).to_numpy()
    a, b = P.simula("V1", C, O, c)["pos"], P.simula("V6", C, O, c)["pos"]
    assert a.equals(b)                                                    # stesso segnale
    assert P.VARIANTI["V6"][:2] == (P.VARIANTI["V1"][1], P.VARIANTI["V1"][0])   # parti scambiate


def verifica_registro_e_criteri():
    r = list(csv.DictReader((QUI / "varianti.csv").open(encoding="utf-8")))
    assert [x["variante"] for x in r] == list(P.VARIANTI) + list(P.ACCANTO) and all(x["esito"] == "ok" for x in r)
    t = pd.read_csv(RIS / "riepilogo.csv").set_index("nome")
    assert not t["esame"].any() and not t.loc["V1", "criterio"]           # niente apertura del periodo chiuso, niente 15:45
    assert abs(t.loc["V1", "annuo"] - P.annuo(serie()["V1"])) < 1e-6


if __name__ == "__main__":
    prove = [v for k, v in list(globals().items()) if k.startswith("verifica_")]
    for p in prove:
        p()
        print("passa", p.__name__)
    print(f"{len(prove)} verifiche passate")
