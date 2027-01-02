"""Australiano e neozelandese hanno la loro alba alle 17-19 di New York: quali ore tornano indietro per loro? Lo stesso per ogni valuta, pezzi di due ore."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *

if __name__ == "__main__":
    b7 = Banco(P7); h = np.asarray(loc.hour); R = np.nan_to_num(np.clip(b7.R / b7.vol, -5, 5)); tt = lambda x: x.mean() / x.std() * np.sqrt(len(x)); w = morb(comp("EURUSD"))
    for o in (24, 48, 72):
        q = {}
        for a in range(0, 24, 2): z = segnale(b7, (h >= a) & (h < a + 2), o); q[f"{a}-{a + 2}"] = dict(zip(P7, [round(tt((z * R)[60:, i]), 1) for i in range(7)])) | {"tutte": round(tt((z * R)[60:].sum(1)), 1)}
        z = segnale(b7, w, o); q["voto"] = dict(zip(P7, [round(tt((z * R)[60:, i]), 1) for i in range(7)])) | {"tutte": round(tt((z * R)[60:].sum(1)), 1)}; print("memoria", o); print(pd.DataFrame(q).to_string())
    for v in ("XAUUSD", "GBPUSD"): x = comp(v); [scrivi(f"voto {v} soglia {c}, 5", Banco(P5).conto(segnale(b7, morb(x, c))[:, COL], 1)) for c in (.15, .2, .25, .3)]
