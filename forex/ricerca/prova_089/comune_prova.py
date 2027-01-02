"""Il giro comune: guide spente dal controllo dell'orologio, segnali, pesi, previsioni."""
import pandas as pd
from forex.ricerca.prova_089 import comune as C, segnali as S


def spente() -> dict:
    t = pd.read_csv(C.QUI / "controllo_orologio.csv")
    y = t.groupby(["guida", "anno"])["legame_ok"].all()
    out = {}
    for (s, a), ok in y.items():
        if not ok:
            out.setdefault(s, []).append(int(a))
    assert "SPXUSD" not in out
    return out


def giro(serie, usati=tuple(range(16)), **k):
    c = S.costruisci(serie, spente(), **k)
    ex = S.esempi(c)
    W, mese = S.pesi(c, ex, list(usati))
    F, valida = S.previsioni(c, W, mese)
    return c, ex, W, mese, F, valida
