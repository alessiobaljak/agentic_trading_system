"""Prova 359: controllo dei prezzi (nessun rendimento di strategia)."""
import numpy as np, pandas as pd
from base import P, barre, casi, giorni_spy

b = barre()
z = casi(b)
g = giorni_spy().index
d = pd.read_parquet(P / "casi_barre.parquet")
A = pd.read_csv(P / "aste.csv", parse_dates=["data"]).drop_duplicates(["simbolo", "data"]).set_index(["simbolo", "data"]).prezzo
serie = {c: x.set_index("data") for c, x in b[b.col.isin(z.col)].groupby("col")}
alp = {k: x.set_index("data") for k, x in d.groupby(["finestra", "simbolo"])}
R, senza = [], []
for x in z.itertuples():
    e = x.effettiva
    k = g.searchsorted(e, side="right") - 1
    entra = g[g.searchsorted(e - pd.Timedelta(14, "D"), side="right") - 1]
    s = serie[x.col]
    a = alp.get((str(e.date()), x.simbolo))
    for nome, t in (("entra", entra), ("E", g[k]), ("uscita", g[k + 5])):
        casa = s.c_r.get(t, np.nan)
        fuori = np.nan if a is None else a.c.get(t, np.nan)
        asta = A.get((x.simbolo, t), np.nan)
        if np.isnan(casa):
            senza.append((x.simbolo, str(e.date()), nome, str(s.index.max().date())))
        R.append((x.simbolo, e, nome, casa, fuori, asta))
r = pd.DataFrame(R, columns=["simbolo", "E", "quando", "casa", "alpaca", "asta"])
r.to_csv(P / "controllo_prezzi.csv", index=False)
v = r.dropna(subset=["casa"])
da = (v.alpaca / v.casa - 1).abs()
st = (v.asta / v.casa - 1).abs()
print("prezzi", len(v), "| Alpaca manca", int(v.alpaca.isna().sum()), "| diversi oltre 0,5%:", int((da > 0.005).sum()))
print("aste trovate", int(v.asta.notna().sum()), "| distanza media", round(float(st.mean() * 100), 4), "% | oltre 0,5%:", int((st > 0.005).sum()), "| oltre 2%:", int((st > 0.02).sum()))
print(v[da > 0.005][["simbolo", "E", "quando", "casa", "alpaca"]].head(6).to_string(index=False))
print("senza barra:", senza[:12], len(senza))
m = b[b.col.isin(z.col)].sort_values(["col", "data"])
salto = np.log(m.c_a / m.groupby("col").c_a.shift()).abs()
vicino = np.zeros(len(m), bool)
for x in z.itertuples():
    vicino |= ((m.col == x.col) & (m.data >= x.effettiva - pd.Timedelta(14, "D")) & (m.data <= x.effettiva + pd.Timedelta(10, "D"))).to_numpy()
print("mosse di un giorno oltre il 40% nelle tenute:", int((salto[vicino] > np.log(1.4)).sum()))
print(m[vicino & (salto > np.log(1.4)).to_numpy()][["simbolo", "data", "c_a", "c_r"]].to_string(index=False))
i = pd.read_parquet(P / "iwm_all.parquet").set_index("data").c
ra = pd.read_parquet(P / "iwm_raw.parquet").set_index("data").c
f = (i / ra).dropna()
print("IWM sedute", len(i), "| scatti di dividendo", int((f.pct_change().abs() > 0.001).sum()))
