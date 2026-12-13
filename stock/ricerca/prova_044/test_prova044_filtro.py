import pandas as pd
from stock.ricerca.prova_044 import prova as p


def test_10_12b_finestra():
    primo = pd.Timestamp("2020-06-01")
    moduli = [["10-12B", "2020-03-01", "a"], ["10-12B/A", "2018-01-01", "b"], ["10-12B", "2020-06-02", "c"]]
    assert p.trova_10_12b(moduli, primo)[2] == "a"        # troppo vecchio e dopo il primo giorno: fuori
    assert p.trova_10_12b([["10-12B", "2018-01-01", "b"]], primo) is None
    assert p.trova_10_12b(None, primo) is None


def test_azioni_senza_sguardo_avanti(monkeypatch):
    idx = pd.DatetimeIndex(["2020-06-22"]).tz_localize("America/New_York")
    monkeypatch.setattr(p.dc, "barre_alpaca", lambda *a, **k: pd.DataFrame({"Close": [10.0]}, index=idx))
    g = pd.Timestamp("2020-06-22")
    v, px, mot = p.filtro_valore("X", g, [[100, "2020-07-30", "e"]], None)
    assert pd.isna(v) and mot == "azioni solo dopo il giorno"
    v, px, mot = p.filtro_valore("X", g, [[100, "2020-06-01", "e"], [999, "2020-07-30", "e"]], None)
    assert v == 1000.0
