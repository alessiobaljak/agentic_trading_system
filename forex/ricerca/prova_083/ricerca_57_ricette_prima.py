"""Ricerca 57: i motivi A e B delle ricette, stesso programma dei pesi, sugli anni prima (2008-2015) con i cambi della Banca centrale europea: spese medie del 2016-2020 e margine pagati, differenza dei tassi non contata
perche' prima del 2016 non c'e'. Serve a vedere se il motivo c'era anche prima, non a giudicare. Il motivo della Fed anche 1999-2007."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import ricette as rc, modello as mo
from forex.ricerca.prova_083.lungo import Lungo, sh
from forex.ricerca.prova_083.ricerca_24_fed_prima import D as VECCHIE
TUTTE = rc.PAESI; Q = Lungo(TUTTE, "1999-06-01"); l = mo.cambi(Q.G); px = pd.DataFrame({p: np.exp(l["USD"] - l[p[3:]]) for p in TUTTE}); D = {p: pd.DataFrame({"c": px[p], "n": 999}) for p in TUTTE}
c = ar.calendario_economico(); prog = [d for d in sorted(set(c[(c.Currency == "USD") & c.Event.str.contains("^Federal Funds Rate", regex=True)].giorno)) if d not in map(pd.Timestamp, ("2008-01-22", "2008-10-08", "2020-03-03", "2020-03-16"))]; FED = pd.DatetimeIndex([pd.Timestamp(x) for x in VECCHIE] + prog); g = rc.lavorativi("1999-01-04")
def fed(gg, dopo): k = gg.searchsorted(FED); s = pd.Series(0.0, gg); [s.__setitem__(slice(gg[i + dopo[0]], gg[i + dopo[1] - 1]), -1.0) for i in k if i > 0]; return s
rc.dopo_fed = fed; rc.lavorativi = lambda a="": g; o = {}
def prima(C):
    W, _ = rc.pesi(C, {p: D[p] for p in C["coppie"]}, g); return Q.conto(W.reindex(Q.g))[0]
def tabella(ricette, stampa=True):
    o = {}
    for r, C in ricette.items():
        n = prima(C); y = n.groupby(n.index.year).sum() * 100
        for u, w in (("2000", "2007"), ("2008", "2015"), ("2016", "2020"), ("2008", "2020")): z = n[u:w]; k = (1 + z).cumprod(); o[(r, f"{u}-{w}")] = {"Sharpe": sh(z), "t": round(sh(z) * np.sqrt(len(z) / 260), 1), "medio l'anno": round(z.mean() * 26000, 1), "discesa": round((k / k.cummax() - 1).min() * 100, 1), "anni in perdita": [int(a) for a, b in y.items() if int(u) <= a <= int(w) and b < 0]}
        if stampa: print(r, {int(a): round(b) for a, b in y.items()})
    return pd.DataFrame(o).T.to_string()
if __name__ == "__main__": print(tabella({"A e B (sei valute)": rc.BASE, "solo A (tre valute)": {**rc.BASE, "coppie": rc.TRE, "paniere": rc.TRE, "sorprese": 0.0, "fuori": 0.0}}))
