"""Revisione 029: nelle candele a un minuto 2000-2012 il prezzo è di vendita o d'acquisto? Confronto con le due colonne degli archivi degli scambi."""
import sys; sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from forex.revisioni.repro.p028_conti import R, T, COPPIE, grezzi
righe = []
for c in COPPIE:
    g = grezzi(c)
    for f in sorted((T / "tick").glob(f"tick_{c}_*.parquet")):
        d = pd.read_parquet(f); d = d[d.utc.notna()].set_index("utc").sort_index(kind="stable"); m = d.groupby(d.index.floor("min")).agg(b1=("bid", "first"), a1=("ask", "first"), bl=("bid", "last"), al=("ask", "last"), bh=("bid", "max"), ah=("ask", "max")); k = m.join(g, how="inner")
        uguale = lambda u, v: float((np.abs(u / v - 1) < 2e-6).mean() * 100)
        alto = np.maximum(k.b1, k.a1); basso = np.minimum(k.b1, k.a1)
        righe.append(dict(coppia=c, mese=f.stem[-6:], minuti=len(k), prima_piu_alta=float((d.bid > d.ask).mean() * 100), uguali=float((d.bid == d.ask).mean() * 100), candela_colonna1=uguale(k.o, k.b1), candela_colonna2=uguale(k.o, k.a1), candela_prezzo_alto=uguale(k.o, alto), candela_prezzo_basso=uguale(k.o, basso), chiusura_basso=uguale(k.c, np.minimum(k.bl, k.al)), chiusura_alto=uguale(k.c, np.maximum(k.bl, k.al))))
d = pd.DataFrame(righe); d.to_csv(T / "lato_prezzo.csv", index=False); d["anno"] = d.mese.str[:4]
print(d.groupby("anno")[["prima_piu_alta", "uguali", "candela_colonna1", "candela_colonna2", "candela_prezzo_alto", "candela_prezzo_basso", "chiusura_alto", "chiusura_basso"]].mean().round(1).to_string())
print(d[d.mese.between("200811", "200912")].pivot(index="mese", columns="coppia", values="prima_piu_alta").round(1).to_string())
