"""Controlli del periodo chiuso della prova 60: solo le varianti scritte, nessun dato dopo l'11/12/2026, apertura segnata."""
import json

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_060 import chiuso as C
from stock.ricerca.prova_060 import prova as P


def test_apertura_segnata_con_le_due_varianti():
    assert vault.aperta(60)
    motivo = json.loads(vault.APERTURE.read_text(encoding="utf-8"))["60"]["motivo"]
    assert "solo 60-V1 e 60-V5" in motivo


def test_solo_le_varianti_scritte():
    assert C.VARIANTI == (1, 5)
    assert P.VARIANTI[1]["finestre"] == [21] and P.VARIANTI[1]["target"] == 0.15 and P.VARIANTI[1]["tetto"] == 1.5
    assert P.VARIANTI[5]["finestre"] == [21] and P.VARIANTI[5]["target"] == 0.20 and P.VARIANTI[5]["tetto"] == 2.0
    r = json.loads((P.RIS / "chiuso_risultati.json").read_text(encoding="utf-8"))
    assert [n[:2] for n in r["varianti"]] == ["V1", "V5"]
    assert all(len(v["criteri"]) == 4 for v in r["varianti"].values())


def test_nessun_dato_dopo_l_11_dicembre_2026():
    assert C.ULTIMO == pd.Timestamp("2026-12-11")
    d = C.carica_nuovo()
    for k in ("SPY", "DFF", "DTB3"):
        assert d[k].index.max() <= C.ULTIMO
    for v in C.VARIANTI:
        x = pd.read_csv(P.RIS / f"chiuso_V{v}.csv", index_col=0, parse_dates=True)
        assert x.index.min() == C.INIZIO_CHIUSO and x.index.max() <= C.ULTIMO


def test_i_contanti_nuovi_sono_la_funzione_ufficiale_sul_2016_2024():
    from stock.ricerca.contanti import contanti_giornalieri
    idx = pd.bdate_range("2016-01-04", "2024-12-31")
    assert float((C.contanti_nuovi(idx) - contanti_giornalieri(idx)).abs().max()) < 1e-12
