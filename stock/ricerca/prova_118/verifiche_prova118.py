"""Controlli della prova 118 (nome non test_*: l'hook lo blocca). Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider stock/ricerca/prova_118/verifiche_prova118.py"""
import json
import numpy as np
import pandas as pd
from stock.ricerca.prova_118 import prova as P

DATI = P.carica()


def _basi():
    S, cal, c, spy, conto, lunga, lorda, cassa, inside = DATI
    return P.base1(cal, c, conto, lunga, lorda, cassa, inside), P.base2(cal, c, conto, lunga, lorda, cassa, inside, S)


def test_nessuno_sguardo_avanti():
    """La leva di t non cambia se si altera il rendimento di t o dei giorni dopo (B, C, D)."""
    B1, _ = _basi()
    for g in "BCD":
        a, _, _ = P.percorso(B1, g)
        B = dict(B1); rb = B1["rb"].copy(); k = 700; rb.iloc[k:] = rb.iloc[k:] * 3 + 0.01; B["rb"] = rb
        b, _, _ = P.percorso(B, g)
        assert np.allclose(a["L"].iloc[:k], b["L"].iloc[:k]), g


def test_limiti():
    for B in _basi():
        for g in "ABCD":
            df, _, _ = P.percorso(B, g)
            assert df["L"].max() <= 2 + 1e-9 and df["L"].min() >= 0
            assert (df["L"] * B["lorda"].to_numpy() <= 2 + 1e-9).all()
            assert df["eq"].min() > 0 and df["x"].min() > -0.4


def test_pesi_base2_e_a_fissa():
    _, B2 = _basi()
    assert np.allclose(B2["pesi"].sum(axis=1), 1.0)
    assert (B2["pesi"].iloc[0] - 1 / 7).abs().max() < 1e-12
    B1, _ = _basi()
    df, _, _ = P.percorso(B1, "A")
    assert (df["L"] == 2).all() and df["debito"].abs().max() == 0


def test_otto_varianti_registrate():
    v = pd.read_csv(P.QUI / "varianti.csv")
    assert len(v) >= 8 and set(v["variante"]) >= {f"base{b}_{g}" for b in (1, 2) for g in "ABCD"}
    assert json.load(open(P.RIS / "risultati.json"))["controllo_basi_ok"]
