"""I segnali della prova 87: soldi che entrano ed escono dai fondi, per gruppo di fondi.

tipico(fondi)      per ogni fondo: (quote di oggi - quote di ieri) / quote di ieri, cioe' il flusso del giorno in rapporto al patrimonio (il cambio non entra mai), diviso per la sua oscillazione degli ultimi 500 giorni, tagliato a 4;
                   poi la media dei fondi del gruppo, di nuovo divisa per la sua oscillazione degli ultimi 500 giorni
somma(x, finestre) per ogni finestra la somma degli ultimi giorni, portata alla stessa scala; poi la media delle finestre
Tutto usa solo il passato; `base.noti` sposta al secondo giorno lavorativo dopo."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca.prova_087 import flussi

EUROPA = "EZU EWG EWQ EWI EWP EWN EWO EWK FEZ EUFN IEV IEUR IEUS EWU EWUS EWL EWD EFNL EIRL EDEN ENOR".split()      # comprati da americani: tutti i fondi americani dedicati all'Europa, senza copertura
AMERICA = [f"uk_{k}" for k in "251900 253743 253740 253713 253741 251920 251873 253744 253745 251714 251715 251716 251750 251832 251833 251803".split()]      # comprati da europei: borsa, immobili e titoli americani, senza copertura
PROPRI = {"AUD": ["EWA"], "CAD": ["EWC"], "JPY": ["EWJ", "SCJ"], "NZD": ["ENZL"], "MXN": ["EWW"], "ZAR": ["EZA"], "SGD": ["EWS"], "CHF": ["EWL"], "TRY": ["TUR"]}
FINESTRE = (5, 10, 21, 42, 63, 126)


@lru_cache(None)
def giorni_di_borsa() -> pd.DatetimeIndex:
    """I giorni in cui la borsa americana era aperta (quelli del fondo più vecchio)."""
    return flussi.fondo("EWJ").index


def _scala(x: pd.Series, n: int = 500) -> pd.Series: return x / x.rolling(n, min_periods=120).std()


def tipico(fondi: list) -> pd.Series:
    g = giorni_di_borsa(); t = {}
    for n in fondi:
        q = flussi.fondo(n)["quote"].ffill(); q = q.reindex(g.union(q.index)).ffill().where(lambda s: s.index <= q.index[-1]).reindex(g); t[n] = _scala(q.diff() / q.shift(1)).clip(-4, 4)
    return _scala(pd.DataFrame(t).replace([np.inf, -np.inf], np.nan).mean(axis=1))


def somma(x: pd.Series, finestre=FINESTRE) -> pd.Series:
    return sum(x.rolling(h, min_periods=max(1, h // 2)).sum() / (1.5 * h ** .5) for h in finestre) / len(finestre) * 1.2
