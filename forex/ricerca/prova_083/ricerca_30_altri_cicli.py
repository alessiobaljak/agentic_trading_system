"""Ricerca 30: gli stessi giorni-dopo per tutti gli appuntamenti ricorrenti del calendario economico, su tre bersagli; 2007-2013 contro 2014-2020."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083 import modello as mo
c = ar.calendario_economico(); G = mo.lavorativi(); G = G[(G >= "2006-01-01") & (G <= ar.FINE)]
COP = "USDSEK USDNOK USDPLN USDZAR USDSGD USDMXN EURPLN EURHUF EURCZK EURSEK EURNOK AUDUSD".split(); z, _ = mo.unita(COP); z = (-z).reindex(G)
def n(x): x = x - x.rolling(500, min_periods=100).mean().shift(1); return (x / x.rolling(250, min_periods=60).std()).fillna(0).to_numpy()
B = {"PANIERE": n(z[COP[:6]].mean(axis=1)), "CE": n(z[COP[6:9]].mean(axis=1)), "SC": n(z[COP[9:11]].mean(axis=1)), "ZAR/AUD": n(z.USDZAR + z.AUDUSD)}
k = c.groupby(["Currency", "Event"]).giorno.nunique(); k = k[(k >= 60)]; righe = []
for (v, e) in k.index:
    d = pd.DatetimeIndex(sorted(set(c[(c.Currency == v) & (c.Event == e)].giorno))); i = G.searchsorted(d); i = np.unique(i[(i > 120) & (i + 19 < len(G))])
    if len(i) < 60 or len(i) > 230: continue
    for b, x in B.items():
        s = np.cumsum(x)
        for a in (-5, -3, 0, 1, 2, 3, 5, 8):
            for l in (3, 5, 7, 10):
                y = s[i + a + l] - s[i + a]; w = G[i].year <= 2013; t = lambda q: q.mean() / q.std() * np.sqrt(len(q)) if len(q) > 15 else 0; righe.append((v, e, len(i), b, a + 1, a + l, round(t(y), 1), round(t(y[w]), 1), round(t(y[~w]), 1), round(y.mean(), 2)))
d = pd.DataFrame(righe, columns="val ev n bers da a t t1 t2 media".split()); print(len(d), "eventi", d.ev.nunique()); d["as"] = d.t.abs()
top = d.sort_values("as", ascending=False).drop_duplicates(["val", "ev", "bers"]).head(40); print(top.drop(columns="as").to_string()); print("quota con |t|>2, >3, >3.5:", [(round((d["as"] > q).mean(), 3)) for q in (2, 3, 3.5)])
