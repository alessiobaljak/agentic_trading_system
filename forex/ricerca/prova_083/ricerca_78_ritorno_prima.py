"""Ricerca 78: il ritorno dopo la fine del mese c'era anche prima del 2014? La borsa di allora non e' fra i dati: si usa al suo posto il cambio fra australiano e yen (cambi BCE), che nel 2015-2020 le somiglia."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo, ricette as rc
G = mo.lavorativi(); G = G[G <= ar.FINE]; da, fi = rc.dal_fondo(G); l = mo.cambi(G); z, _ = mo.unita("USDDKK USDSEK USDNOK USDPLN USDZAR USDMXN USDSGD AUDJPY".split(), G); z = z.fillna(0); E = -z[["USDDKK", "USDSEK", "USDNOK", "USDPLN"]].mean(axis=1); S = -z[rc.PAESI].mean(axis=1); u = np.log(ar.indici().USD.dropna()).reindex(G, method="ffill").to_numpy(); aj = (l.AUD - l.JPY).to_numpy(); ult = np.flatnonzero(fi == -1); ult = ult[(ult > 60) & (ult + 12 < len(G))]
# residuo dell'australiano-yen rispetto al dollaro del paniere, per non confondere borsa e dollaro
c = {"EUROPA": np.concatenate([[0], np.cumsum(E.to_numpy())]), "SEI": np.concatenate([[0], np.cumsum(S.to_numpy())])}; an = G[ult].year
def mese(x, a): return np.array([x[i + a] - x[i - int(da[i])] for i in ult])
k = np.isfinite(mese(u, -1)) & (G[ult] >= "2014-12-01"); print("legame borsa-australiano/yen nel mese 2015-2020", round(np.corrcoef(mese(u, -1)[k], mese(aj, -1)[k])[0, 1], 2))
for a, b in ((-3, 0), (-1, 0), (0, 3), (0, 6), (1, 6)):
    for p, cc in c.items():
        y = np.array([cc[i + b + 1] - cc[i + a + 1] for i in ult]); o = {}
        for n, x in {"borsa": u, "aud/jpy": aj}.items():
            m = mese(x, a); s = m / np.nanstd(m); own = np.array([cc[i + a + 1] - cc[i - int(da[i]) + 1] for i in ult]); r = np.clip(s, -2, 2) * y; rr = {}
            for q, w in ((1999, 2004), (2005, 2010), (2011, 2015), (2016, 2020)): h = (an >= q) & (an <= w) & np.isfinite(r); rr[f"{q}-{w}"] = round(r[h].mean() / r[h].std() * np.sqrt(h.sum()), 1) if h.sum() > 20 else None
            o[n] = rr
        print(f"{a}..{b} {p}", o)
