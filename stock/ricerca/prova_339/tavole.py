"""Prova 339: le tavole giorni x serie (solo fino al 31/12/2024): c e o corrette (con correggi()), r grezza, v scambi in dollari; calendario, SPY, IWM, fondi e titoli di prova."""
import re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
FINE = pd.Timestamp("2024-12-31")


def totale(nome, colonna):
    d = pd.read_csv(DATI / nome)
    s = d.set_index(pd.to_datetime(d.iloc[:, 0]))
    return s[s.index <= FINE]


def tavole():
    spy = totale("SPY.csv", None); iwm = totale("yahoo_IWM.csv", None)
    spy_a = spy["Adj Close"]; K = spy_a[spy_a.index >= "2016-01-04"].index
    iwm_a = iwm["AdjClose"].reindex(K).ffill(); iwm_r = iwm["Close"].reindex(K).ffill()
    p = pd.read_parquet(DATI / "barre_tutte.parquet")
    assert p.data.max() <= FINE
    nomi = p.groupby("col", sort=True).simbolo.last()
    prova = nomi.str.match(r"^(CBX|IGZ|ZBZX)$")
    p = p[p.data.isin(K) & ~p.col.isin(set(nomi.index[prova]))]
    p = p[~((p.simbolo == "IBO") & (p.data < "2019-01-01"))]
    T = {}
    for k, n in (("o_a", "o"), ("c_a", "c"), ("c_r", "r"), ("dollari", "v")):
        T[n] = p.pivot(index="data", columns="col", values=k).reindex(K).astype("float64" if n != "v" else "float32")
    del p
    C, O = T["c"], T["o"]
    base = np.array([x.split("~")[0] for x in C.columns]); R = pd.read_csv(ELENCO, keep_default_na=False); mappa = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g > FINE or g not in K: continue
        for col in C.columns[base == {"UTX": "RTX"}.get(s, s)]:
            if T["r"].at[g, col] > 0: mappa.setdefault(s, col)
    cc, oo = correggi(pd.DataFrame({s: C[c] for s, c in mappa.items()}), pd.DataFrame({s: O[c] for s, c in mappa.items()}))
    for s, c in mappa.items(): C[c] = cc[s]; O[c] = oo[s]
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False)
    fondi = set(t.simbolo[t.nome.str.contains(r"\bFund\b|\bETF\b|\bETN\b|\bFunds\b", regex=True, flags=re.I)])
    return dict(T=T, K=K, spy=spy_a.reindex(K), iwm=iwm_a, iwm_r=iwm_r, nomi=nomi, fondi=fondi)
