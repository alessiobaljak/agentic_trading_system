"""Verifiche della prova 141. Lancio: PYTHONDONTWRITEBYTECODE=1 python3 /home/user/agentic_trading_system/stock/ricerca/prova_141/verifiche_prova141.py"""
from __future__ import annotations
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI, RIS = QUI / "dati", QUI / "risultati"
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca.prova_141 import prova as P  # noqa: E402


def verifica_periodo_chiuso():
    for f in DATI.glob("*.csv"):
        assert pd.read_csv(f, index_col=0, parse_dates=True).index.max() <= pd.Timestamp("2024-12-31"), f.name
    assert pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True).index.max() <= pd.Timestamp("2024-12-31")
    r = pd.read_csv(RIS / "riepilogo.csv").set_index("nome")
    assert not r.loc["V1", "criterio"]                       # quindi il periodo chiuso non si apre
    assert not (QUI / "dati_chiuso").exists()
    assert "141" not in json.loads((QUI.parent / "aperture.json").read_text())


def verifica_controllo_dati():
    t = pd.read_csv(RIS / "controllo_dati.csv")
    fuori = t[(t["diff_punti"].abs() >= 0.5) | (t["diff_div_punti"].abs() >= 0.5)]
    assert set(zip(fuori["simbolo"], fuori["anno"])) == {("DBMF", 2019), ("SPY", 2016), ("UPRO", 2021), ("BTAL", 2024)}
    y = pd.read_csv(DATI / "yahoo_DBMF.csv", index_col=0, parse_dates=True)
    assert abs(y.loc["2019-12-27", "Dividends"] - 2.29) < 0.01


def verifica_conto_a_mano():
    """V1 rifatta con quote di fondo (conto a parte, senza il simulatore): stessi giorni e stessi numeri."""
    d = {s: pd.read_csv(DATI / f"yahoo_{s}.csv", index_col=0, parse_dates=True) for s in ("SSO", "DBMF")}
    cal = d["DBMF"].index
    C = {s: d[s]["AdjClose"].reindex(cal) for s in d}
    O = {s: (d[s]["Open"] * d[s]["AdjClose"] / d[s]["Close"]).reindex(cal) for s in d}
    quote, cassa, valori = {"SSO": 0.0, "DBMF": 0.0}, 1.0, []
    for i, g in enumerate(cal):
        if i and g.month != cal[i - 1].month:
            eq = cassa + sum(quote[s] * O[s][g] for s in quote)
            costo = 0.0
            for _ in range(8):
                nuove = {s: 0.5 * (eq - costo) / O[s][g] for s in quote}
                costo = sum(abs(nuove[s] - quote[s]) * O[s][g] * 0.0005 + max(0.0, quote[s] - nuove[s]) * O[s][g] * 20.6e-6 for s in quote)
            quote, cassa = nuove, eq - costo - sum(nuove[s] * O[s][g] for s in quote)
        valori.append(cassa + sum(quote[s] * C[s][g] for s in quote))
    mano = pd.Series(valori, index=cal).pct_change()
    x = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V1"].loc["2020":]
    assert np.abs(mano.loc["2020":] - x).max() < 1e-6 and len(x) == 1258


def verifica_costi_tolgono():
    cal, n, g, _, _ = P.tabella(P.VARIANTI["V1"], "yahoo")
    c = P.contanti_giornalieri(cal).to_numpy()
    a, b = P.simula(P.VARIANTI["V1"], cal, n, g, c)[0], P.simula(P.VARIANTI["V1"], cal, n, g, c, costi=False)[0]
    assert P.annuo(a) < P.annuo(b) < P.annuo(a) + 0.002


def verifica_prima_del_primo_ordine_niente():
    x = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V1"].dropna()
    assert x.index[0] == pd.Timestamp("2019-06-03")


def verifica_registro():
    r = list(csv.DictReader((QUI / "varianti.csv").open(encoding="utf-8")))
    nomi = ["V1", "V2", "V3", "V4", "V5", "V6", "C_contanti", "C_AQMIX", "C_PQTIX"]
    assert [x["variante"] for x in r[:9]] == nomi and all(x["esito"].startswith("non eseguita") for x in r[:9])
    assert [x["variante"] for x in r[9:19]] == nomi + ["I_V1_alpaca"] and all(x["esito"] == "ok" and x["annuo_conto"] for x in r[9:19])


if __name__ == "__main__":
    prove = [v for k, v in list(globals().items()) if k.startswith("verifica_")]
    for p in prove:
        p()
        print("passa", p.__name__)
    print(f"{len(prove)} verifiche passate")
