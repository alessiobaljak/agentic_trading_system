"""Prove automatiche della prova 154 (nessun rendimento di strategia stampato).

    python3 -W ignore -m stock.ricerca.prova_154.verifiche_prova154
"""
from __future__ import annotations

import copy
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_154 import prova as P


def nessun_dato_dal_2025(D):
    for f in list(P.DATI.glob("quote_*.csv")) + list(P.DATI.glob("yahoo_*.csv")):
        d = pd.read_csv(f, index_col=0, parse_dates=True)
        assert d.index.max() <= pd.Timestamp("2024-12-31"), f.name
    sp = json.loads((P.DATI / "splits.json").read_text())
    assert all(g <= "2024-12-31" for x in sp.values() for g in x)
    for f in P.RIS.glob("serie.csv"):
        assert pd.read_csv(f, index_col=0, parse_dates=True).index.max() <= pd.Timestamp("2024-12-31")
    assert D["cal"].max() <= pd.Timestamp("2024-12-31")


def segnale_senza_t0(D):
    """Cambiare a caso le quote da T0 in poi non cambia le scelte di quel T0."""
    rng = np.random.default_rng(1)
    for cad, rit in (("M", 0), ("S", 0), ("M", 12)):
        base = P.segnali(D, cad, rit)
        for s in base[120::25]:
            t0 = s["t0"]
            E = dict(D)
            for k in ("rett", "patr", "storia"):
                E[k] = D[k].copy()
                E[k][t0:] = rng.uniform(1, 1e9, E[k][t0:].shape)
            nuovo = [x for x in P.segnali(E, cad, rit) if x["t0"] == t0][0]
            assert (nuovo["lunghi"], nuovo["corti"]) == (s["lunghi"], s["corti"]), (cad, rit, D["cal"][t0])


def frazionamento_non_e_flusso(D):
    cal = pd.bdate_range("2020-01-01", periods=6)
    g = pd.DataFrame({"nav": [90, 90, 30, 30, 30, 30], "quote": [1e6, 1e6, 3e6, 3e6, 3.3e6, 3.3e6]}, index=cal)
    q = P.serie_quote(g, cal, {str(cal[2].date()): 3.0}, "X")["rett"]
    assert np.allclose(q.pct_change().dropna().to_numpy(), [0, 0, 0, 0.1, 0])
    for s, giorno in (("SPSM", "2017-10-16"), ("SPLG", "2017-10-16"), ("XES", "2020-03-30"), ("XLF", "2016-09-19")):
        t = D["cal"].get_loc(pd.Timestamp(giorno))
        i = P.FONDI.index(s)
        assert abs(D["rett"][t, i] / D["rett"][t - 1, i] - 1) < 0.1, (s, D["rett"][t, i] / D["rett"][t - 1, i] - 1)


def conto_a_mano(D):
    """Un mese di V1 senza costi contro il conto fatto a mano; con i costi il rendimento è più basso."""
    seg = P.segnali(D, "M", 0)
    ordini = P.ordini_di(seg, "V1", T=len(D["cal"]))
    d = P.simula(D, ordini, "2019-03-01", "2019-03-29", senza_costi=True)
    t0 = D["cal"].searchsorted(pd.Timestamp("2019-03-01")) - 1
    w = ordini[t0]
    cresce = np.prod(1 + D["rend"][t0 + 1:t0 + 1 + len(d)], axis=0)
    assert abs(np.prod(1 + d["netto"]) - (1 + (w * (cresce - 1)).sum())) < 1e-12
    assert np.isclose(w[P.ISSO], 0.5) and np.isclose(w[:P.N][w[:P.N] > 0].sum(), 0.5) and np.isclose(w[w < 0].sum(), -0.5)
    c = P.simula(D, ordini, "2019-03-01", "2019-03-29")
    assert np.prod(1 + c["netto"]) < np.prod(1 + d["netto"]) and c["costi"].iloc[0] > 0
    assert not (w[:P.N][~D["presta"]] < 0).any()


def main():
    D = P.carica()
    for f in (nessun_dato_dal_2025, segnale_senza_t0, frazionamento_non_e_flusso, conto_a_mano):
        f(D)
        print("passa:", f.__name__)


if __name__ == "__main__":
    main()
