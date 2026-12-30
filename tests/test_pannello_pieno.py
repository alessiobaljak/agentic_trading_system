"""I cinque giorni del 2022 riempiti (backlog P72): si riempiono solo le celle vuote, il pannello di partenza non cambia, niente dopo il 2022."""
import numpy as np
import pandas as pd

from research.programma7 import pannello_pieno as pp


def test_riempie_solo_le_celle_vuote():
    d = pd.read_csv(pp.FILE)
    assert len(d) == 237 and set(d["data"]) == {"2022-02-26", "2022-02-27", "2022-02-28", "2022-04-01", "2022-04-02"} and (d["close"] > 0).all()
    r = d.iloc[0]
    t0 = int(r["giorno"]) - 1
    pan = {"t0": t0, "simboli": [r["simbolo"], "ALTRA"], "close": np.array([[1.0, 2.0], [np.nan, 3.0]]), "quote_volume": np.array([[1.0, 2.0], [np.nan, 3.0]])}
    pieno = pp.riempi(pan)
    assert pieno["close"][1, 0] == r["close"] and pieno["quote_volume"][1, 0] == r["quote_volume"] and pieno["close"][1, 1] == 3.0
    assert np.isnan(pan["close"][1, 0])
    pan["close"][1, 0] = 9.0
    assert pp.riempi(pan)["close"][1, 0] == 9.0
