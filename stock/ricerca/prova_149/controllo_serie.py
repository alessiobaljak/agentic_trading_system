"""Prova 149: salti e buchi nelle serie delle società con almeno un segnale (nelle 253 sedute dopo). Controllo dei dati."""
import pickle
import numpy as np
import pandas as pd
from stock.ricerca.prova_149 import segnali as G, lega as L

cal, serie = pickle.load(open(L.DATI / "serie.pkl", "rb"))
s = pd.read_csv(L.DATI / "segnali.csv.gz", parse_dates=["T"])
s = s[(s.prezzo >= 1) & (s.volume_dollari >= 200000) & s.motivo.fillna("").eq("") & ((s.rapporto < 0.75) | s.rapporto.between(1, 2))]
righe = []
for cik, g in s.groupby("cik"):
    d = serie[cik]
    dentro = np.zeros(len(cal), bool)
    for T in g["T"]:
        i = cal.get_loc(T)
        dentro[i + 1:i + 254] = True
    x = d[["c", "c_s", "c_a"]].dropna()
    pos = cal.get_indexer(x.index)
    r = x["c_a"].pct_change()
    buco = np.r_[0, np.diff(pos)]
    for k in np.where((((r > 1.5) | (r < -0.8)).to_numpy() | (buco > 20)) & dentro[pos])[0]:
        righe.append((cik, d.attrs["simboli"], x.index[k - 1].date(), x.index[k].date(), int(buco[k]), round(float(r.iloc[k]), 2),
                      round(float(x["c"].iloc[k - 1]), 3), round(float(x["c"].iloc[k]), 3), round(float(x["c_s"].iloc[k] / x["c_s"].iloc[k - 1] - 1), 2)))
o = pd.DataFrame(righe, columns=["cik", "simboli", "prima", "dopo", "buco", "resa_all", "grezzo_prima", "grezzo_dopo", "resa_split"])
o.to_csv(G.RIS / "salti.csv", index=False)
print(len(o), "salti o buchi;", "con buco>20:", int((o.buco > 20).sum()))
print(o.to_string(index=False, max_rows=40))
d = []
for cik, g in s.groupby("cik"):
    x = serie[cik][["c", "c_s", "c_a"]].dropna()
    diff = (x["c_a"].pct_change() - x["c_s"].pct_change()).abs()
    for t in diff[diff > 0.15].index:
        i = x.index.get_loc(t)
        d.append((cik, serie[cik].attrs["simboli"], t.date(), round(float(x["c_a"].pct_change().iloc[i]), 2),
                  round(float(x["c_s"].pct_change().iloc[i]), 2), round(float(x["c"].iloc[i - 1]), 3), round(float(x["c"].iloc[i]), 3)))
pd.DataFrame(d, columns=["cik", "simboli", "giorno", "resa_all", "resa_split", "grezzo_prima", "grezzo"]).to_csv(G.RIS / "rettifiche_grandi.csv", index=False)
print("rettifica «all» diversa da «split» oltre 15 punti:", len(d))
for r in d[:30]:
    print(r)
