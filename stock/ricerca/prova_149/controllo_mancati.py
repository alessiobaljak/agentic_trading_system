"""Prova 149: raggruppamenti che Alpaca non ha nella rettifica. Trovato DOPO il primo calcolo (AVRO, +1116% il 21/6/2024).
Per ogni coppia di moduli di seguito con le azioni (corrette per i frazionamenti di Alpaca) scese sotto 0,75 volte, nei periodi tenuti, cerca il
salto del prezzo rettificato nella finestra. Scrive risultati/sospetti_raggruppamenti.csv."""
import pickle
import numpy as np
import pandas as pd
from stock.ricerca.prova_149 import segnali as G, lega as L

cal, serie = pickle.load(open(L.DATI / "serie.pkl", "rb"))
s = pd.read_csv(L.DATI / "segnali.csv.gz", parse_dates=["T"])
s = s[(s.prezzo >= 1) & (s.volume_dollari >= 200000) & s.motivo.fillna("").eq("") & ((s.rapporto < 0.75) | s.rapporto.between(1, 2))]
righe = []
for cik, g in s.groupby("cik"):
    d = serie[cik]; ft = G.fattore(d)
    x = d[["o_s", "c_s", "c"]].dropna()
    primo, ultimo = g["T"].min(), g["T"].max() + pd.Timedelta(days=375)
    b = G.bilanci(cik)
    b = b[b.azioni.notna()].drop_duplicates("copertina").sort_values("copertina")
    r = x["c_s"] / x["c_s"].shift()
    for a, z in zip(b.iloc[:-1].itertuples(), b.iloc[1:].itertuples()):
        if z.copertina < primo or a.copertina > ultimo:
            continue
        sa, sz = a.azioni * ft(a.copertina), z.azioni * ft(z.copertina)
        if sz / sa >= 0.75:
            continue
        w = r[(r.index > a.copertina - pd.Timedelta(days=15)) & (r.index <= z.copertina + pd.Timedelta(days=15))].dropna()
        if not len(w):
            continue
        t = w.idxmax(); i = x.index.get_loc(t)
        righe.append({"cik": cik, "simbolo": "/".join(d.attrs["simboli"]), "da": a.copertina.date(), "a": z.copertina.date(),
                      "azioni_dopo_su_prima": round(sz / sa, 3), "giorno": t.date(), "salto": round(float(w.max()), 2),
                      "salto_apertura": round(float(x["o_s"].iat[i] / x["c_s"].iat[i - 1]), 2), "prima": round(float(x["c"].iat[i - 1]), 3),
                      "dopo": round(float(x["c"].iat[i]), 3)})
o = pd.DataFrame(righe)
o.to_csv(G.RIS / "sospetti_raggruppamenti.csv", index=False)
print(len(o), "coppie;", "con salto >1,5:", int((o.salto > 1.5).sum()))
print(o[o.salto > 1.5].sort_values("salto", ascending=False).to_string(index=False))

# seconda rete: aperture almeno 1,8 volte la chiusura di prima (rettificata per i frazionamenti) senza l'esplosione dei volumi di una notizia
righe = []
for cik, g in s.groupby("cik"):
    d = serie[cik]
    x = d[["o_s", "c_s", "c", "o", "v"]].dropna()
    r = x["o_s"] / x["c_s"].shift()
    media = x["v"].shift().rolling(20, min_periods=5).mean()
    for t in r[r > 1.8].index:
        if not (g["T"].min() < t <= g["T"].max() + pd.Timedelta(days=375)):
            continue
        i = x.index.get_loc(t)
        righe.append({"cik": cik, "simbolo": "/".join(d.attrs["simboli"]), "giorno": t.date(), "apertura": round(float(r[t]), 2),
                      "prima": round(float(x["c"].iat[i - 1]), 3), "apre": round(float(x["o"].iat[i]), 3),
                      "volume_su_media": round(float(x["v"].iat[i] / media[t]), 2)})
q = pd.DataFrame(righe)
q.to_csv(G.RIS / "salti_apertura.csv", index=False)
print("aperture > 1,8:", len(q), "senza esplosione dei volumi (< 3 volte):", int((q.volume_su_media < 3).sum()))
print(q[q.volume_su_media < 3].sort_values("apertura", ascending=False).to_string(index=False))
print("con volumi esplosi e salto > 5:")
print(q[(q.volume_su_media >= 3) & (q.apertura > 5)].to_string(index=False))
