"""Prova 149: controllo indipendente di azioni e raggruppamenti: flottante dichiarato / (prezzo × azioni) alla data del flottante. Nessun rendimento."""
import gzip, json, pickle
import pandas as pd
from stock.ricerca.prova_149 import segnali as G, lega as L

cal, serie = pickle.load(open(L.DATI / "serie.pkl", "rb"))
s = pd.read_csv(L.DATI / "segnali.csv.gz", parse_dates=["T", "filed"])
s = s[(s.prezzo >= 1) & (s.volume_dollari >= 200000) & s.motivo.fillna("").eq("") & (s.rapporto < 0.75)]
righe, B = [], {}
for cik, g in s.groupby("cik"):
    d = serie[cik]; ft = G.fattore(d); c = d["c"].dropna()
    b = B.setdefault(cik, G.bilanci(cik))
    fl = json.load(gzip.open(L.DATI / "fatti" / f"{cik}.json.gz", "rt"))["dei"].get("EntityPublicFloat", [])
    for r in g.itertuples():
        x = [y for y in fl if y["filed"] <= str(r.T.date()) and y["val"] > 0]
        if not x:
            continue
        y = max(x, key=lambda y: (y["end"], y["filed"]))
        t = pd.Timestamp(y["end"])
        prima = c[c.index <= t]
        a = b[b.azioni.notna() & (b.filed <= r.T)]
        if not len(prima) or (t - prima.index[-1]).days > 7:
            continue
        n = a.iloc[(a.copertina - t).abs().argsort().iloc[0]]                     # azioni con la copertina più vicina
        cap = prima.iloc[-1] * n.azioni * ft(n.copertina) / ft(prima.index[-1])
        righe.append((cik, r.simbolo, r.T.date(), y["val"] / cap))
o = pd.DataFrame(righe, columns=["cik", "simbolo", "T", "flottante_su_valore"])
o.to_csv(G.RIS / "controllo_flottante.csv", index=False)
print("righe", len(o), "di", len(s), o.flottante_su_valore.describe().round(2).to_dict())
print("oltre 1,5:", int((o.flottante_su_valore > 1.5).sum()), "società", o[o.flottante_su_valore > 1.5].cik.nunique())
print(o[o.flottante_su_valore > 1.5].sort_values("flottante_su_valore", ascending=False).drop_duplicates("cik").head(14).to_string(index=False))
