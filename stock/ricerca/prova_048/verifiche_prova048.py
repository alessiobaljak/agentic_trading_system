"""Verifiche della prova 48: conti piccoli su dati inventati e controlli sui file prodotti.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_048.verifiche_prova048"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_048 import p48_esame as pe
from stock.ricerca.prova_048 import prova as pr

QUI = Path(__file__).resolve().parent
TAB0 = {(f, a): (0.0, 0.0) for f in ["rango 1-25", "rango 26-100", "rango 101-250", "rango 251-500"] for a in range(2016, 2025)}


def v_fascia_e_costi():
    assert pr.fascia(1) == "rango 1-25" and pr.fascia(26) == "rango 26-100" and pr.fascia(250) == "rango 101-250"
    assert pr.fascia(900) == "rango 251-500"
    tab = {("rango 1-25", 2020): (0.0002, 0.00002)}
    assert pr.costo_azione(5, 2020, False, tab) == 0.0002
    assert abs(pr.costo_azione(5, 2020, True, tab) - 0.00022) < 1e-12


def _finto():
    date = pd.date_range("2016-01-04", periods=6, freq="B")
    Cf = np.array([[10, 20], [11, 20], [12, 20], [12, 22], [12, 22], [12, 22]], float)
    spy = np.full(6, 100.0)
    return date, Cf, spy


def v_conto_senza_costi():
    date, Cf, spy = _finto()
    x, c = pr.conto(Cf, spy, date, [(0, 5, [0, 1], np.array([1, 2]))], TAB0, molt=0.0)
    assert abs(np.prod(1 + x) - 1.15) < 1e-9           # 0,5*20% + 0,5*10%, SPY fermo
    assert c["azioni_medie"] == 2 and c["giorni_sotto_margine"] == 0


def v_conto_copertura_e_costi():
    date, Cf, _ = _finto()
    spy = np.array([100, 110, 110, 110, 110, 110], float)
    x, _ = pr.conto(Cf, spy, date, [(0, 5, [0, 1], np.array([1, 2]))], TAB0, molt=0.0)
    assert abs(np.prod(1 + x) - 1.05) < 1e-9           # la vendita dello SPY toglie il 10%
    tab = {k: (0.001, 0.0) for k in TAB0}
    x1, c1 = pr.conto(Cf, spy, date, [(0, 5, [0, 1], np.array([1, 2]))], tab)
    assert abs(c1["costo_totale"] - (0.001 + 1.5e-4)) < 1e-9
    assert abs(x1.iloc[0] + (0.001 + 1.5e-4)) < 1e-9


def v_secondo_ordine_usa_il_conto():
    date, Cf, spy = _finto()
    r = np.array([1, 2])
    x, _ = pr.conto(Cf, spy, date, [(0, 2, [0], r), (2, 5, [1], r)], TAB0, molt=0.0)
    assert abs(np.prod(1 + x) - 1.2 * 1.1) < 1e-9      # +20% sul primo, poi tutto il conto sul secondo (+10%)


def v_trimestri_e_mensile():
    T = pd.Timestamp("2016-03-31")
    assert pr.trimestre_precedente(T, 1) == pd.Timestamp("2015-12-31")
    assert pr.trimestre_precedente(T, 4) == pd.Timestamp("2015-03-31")
    x = pd.Series([0.1, 0.1], index=pd.to_datetime(["2016-01-04", "2016-01-05"]))
    assert abs(pr.mensile(x).iloc[0] - 0.21) < 1e-12
    a, dd = pr.annuo_e_discesa(pd.Series([-0.1, 0.0]))
    assert abs(dd + 0.1) < 1e-12 and a < 0
    assert pe.sr0([0.5, 0.8, 1.2, 0.1, -0.2, 0.9], 6) > 0


def v_universo_senza_futuro():
    class P:
        D = np.zeros((300, 3))
        C = np.ones((300, 3))
        simbolo = np.array(["A", "B", "C"])
    P.D[:, 0], P.D[:, 1], P.D[280:, 2] = 2, 1, 1e9      # il terzo titolo scambia solo DOPO il giorno dell'ordine
    r = pr.universo_scambi(P, 280)
    assert list(r) == [1, 2, -1]


def v_file_prodotti():
    """Se la prova è stata eseguita: date degli ordini dopo il giorno noto, nessun dato dal 2025, 6 varianti registrate."""
    if not (QUI / "varianti.csv").exists():
        print("  (varianti.csv non c'è ancora: controlli sui file saltati)")
        return
    q = pd.read_csv(QUI / "mappa_quota.csv", parse_dates=["trimestre", "noto", "ordine"])
    assert ((q["noto"] - q["trimestre"]).dt.days == 46).all() and (q["ordine"] > q["noto"]).all()
    assert q["ordine"].max() <= pd.Timestamp("2024-12-31")
    g = pd.read_csv(QUI / "risultati/rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    assert g.index.max() <= pd.Timestamp("2024-12-31")
    assert set(pd.read_csv(QUI / "varianti.csv")["variante"]) == set(pr.NOMI.values())
    dep = pr.depositi()
    assert dep["FILING_DATE"].max() <= pd.Timestamp("2024-12-31")
    p = pd.read_csv(QUI / "risultati/portafogli.csv")
    assert p["rango_scambi"].between(1, 1000).all()


if __name__ == "__main__":
    n = 0
    for nome, f in list(globals().items()):
        if nome.startswith("v_") and callable(f):
            f()
            n += 1
            print("ok", nome)
    print(n, "verifiche passate")
