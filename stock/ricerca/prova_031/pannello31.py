"""Il pannello della prova 31: quello della prova 18 con `ammessi` e `top100` dell'universo per valore di borsa (VERIFICA.md punto 8)."""
import numpy as np, pandas as pd
from pathlib import Path
from stock.ricerca.prova_018 import fabbrica as fb

RIS = Path(__file__).parent / "risultati"


def pannello31(pann=None):
    pann = pann or fb.Pannello.da_dati()
    z = np.load(RIS / "universo.npz", allow_pickle=True)
    assert list(z["simboli"]) == list(pann.simboli) and (pd.DatetimeIndex(z["date"]) == pann.date).all()
    rango = z["rango"]
    storia = pd.DataFrame(pann.C).notna().cumsum().shift(1).fillna(0).to_numpy() >= fb.MIN_STORIA
    pann.extra.pop("Cf", None)
    pann.ammessi = (rango >= 0) & storia
    pann.top100 = (rango >= 0) & (rango < 100)
    return pann
