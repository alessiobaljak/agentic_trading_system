"""Controlli del periodo chiuso della prova 61: solo le varianti scritte, nessun dato dopo l'11/12/2026, apertura segnata."""
import json

import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_061 import chiuso as C
from stock.ricerca.prova_061 import prova as P


def test_apertura_segnata_con_le_due_varianti():
    assert vault.aperta(61)
    motivo = json.loads(vault.APERTURE.read_text(encoding="utf-8"))["61"]["motivo"]
    assert "solo 61-V1 e 61-V2" in motivo


def test_solo_le_varianti_scritte():
    assert C.VARIANTI == (1, 2)
    assert P.VARIANTI[1]["L"] == [252] and P.VARIANTI[2]["L"] == [126]
    r = json.loads((P.RIS / "chiuso_risultati.json").read_text(encoding="utf-8"))
    assert [n[:2] for n in r["varianti"]] == ["V1", "V2"]
    assert all(len(v["criteri"]) == 4 for v in r["varianti"].values())


def test_nessun_dato_dopo_l_11_dicembre_2026():
    assert C.ULTIMO == pd.Timestamp("2026-12-11")
    d = C.carica_nuovo()
    assert d["SPY"].index.max() <= C.ULTIMO and d["DFF"].index.max() <= C.ULTIMO and d["DTB3"].index.max() <= C.ULTIMO
    assert all(f.index.max() <= C.ULTIMO for f in d["fondi"].values())
    for v in C.VARIANTI:
        x = pd.read_csv(P.RIS / f"chiuso_V{v}.csv", index_col=0, parse_dates=True)
        assert x.index.min() == C.INIZIO_CHIUSO and x.index.max() <= C.ULTIMO
