"""La borsa americana di giorno e le valute di rischio il giorno dopo: pezzi del giorno, durate, valute una per una."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.valute7 import *
from forex.ricerca.prova_084.unioni1 import borsa

if __name__ == "__main__":
    b7 = Banco(P7); R = np.nan_to_num(np.clip(b7.R / b7.vol, -5, 5)); tt = lambda x: round(float(x.mean() / x.std() * np.sqrt(len(x))), 1); ris = np.array([0, 0, 1, 1, -1, -1, .5])
    for a, c in ((9.5, 16), (9.5, 12), (12, 14), (14, 16), (15, 16), (16, 16.5), (2, 9.5), (19, 2)):
        x = borsa(a, c) if a != 19 else borsa(2, 9.5) * 0; z = b7.zeta(x[:, None]); print(f"{a}-{c}", "verso seguire, per valuta (EUR GBP AUD NZD JPY CHF CAD):", [tt((z[:, 0] * R[:, i])[60:]) for i in range(7)], "paniere rischio, ritardi 0-5:", [tt((np.roll(z, k, 0) * ris * R).sum(1)[60:]) for k in range(6)], "anni", [tt((z * ris * R).sum(1)[ANNI == y]) for y in range(2016, 2021)])
    x = borsa(); z = b7.zeta(x[:, None])[:, 0]; J = b7.J; e0 = prendi(E, idx(19), J); ore = [19, 21, 23, 1, 3, 5, 7, 9, 11, 13, 15, 16.5]; print("dentro il giorno, contro:", {f"{p}-{q}": tt(np.nan_to_num(-(z[:, None] * ris) * (prendi(E, idx(q), J) - prendi(E, idx(p), J)) * b7.seg / b7.vol).sum(1)[60:]) for p, q in zip(ore[:-1], ore[1:])})
