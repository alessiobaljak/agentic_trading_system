"""Prova 254: controllo dei dati (prezzi e capitalizzazione), senza rendimenti della strategia. Uso: python3 -m stock.ricerca.prova_254.controllo"""
import numpy as np, pandas as pd
from stock.ricerca.prova_254 import liste as l

o = pd.read_pickle(l.P / "pannello.pkl"); az, soc = l.conti(); T = o["T"]; C = T["c_a"]; cik = o["cik"]; F = l.frazionamenti(T); spy = l.spy_yahoo()
per = {c: x for c, x in az.groupby("cik")}
for g in ("2017-05-15", "2020-11-12", "2024-05-15"):
    s = C.index[C.index <= g][-1]; R = []
    for k, c in cik.items():
        if pd.isna(c) or c not in per or not C.at[s, k] > 0: continue
        x = per[c]; x = x[x.accettato < s + pd.Timedelta(hours=16)]
        if x.empty or (s - x.accettato.iloc[-1]).days > 400: continue
        prima = F[k][:x.accettato.iloc[-1].normalize()]; R.append((k, c, T["c_r"].at[s, k] * x.azioni.iloc[-1] * F.at[s, k] / prima.iloc[-1] / 1e9))
    u = pd.DataFrame(R, columns=["k", "cik", "mld"]).sort_values("mld", ascending=False).drop_duplicates("cik")
    print(g, "prime 25:", " ".join(f"{a}:{b:.0f}" for a, _, b in u.head(25).itertuples(index=False)))
    print("   nomi noti:", " ".join(f"{k}:{u[u.cik == cik[k]].mld.max():.0f}" for k in ("AAPL", "V", "CI", "DFS", "STZ", "SPG", "GOOGL", "META", "BRK.B", "TSLA", "NVDA", "MA", "BKNG") if k in cik.index and not pd.isna(cik[k])))
# prezzi: buchi dentro la vita di una serie e salti enormi fra le serie grandi
grandi = T["dollari"].rolling(63, min_periods=1).mean().rank(axis=1, ascending=False) <= 800
r = C / C.shift(1) - 1; salti = r.where(grandi.shift(1, fill_value=False)).stack(); salti = salti[salti.abs() > 0.6]
print("salti oltre 60% fra le 800 più scambiate:", len(salti), " ".join(f"{k}@{g.date()}:{v:+.2f}" for (g, k), v in salti.head(40).items()))
buchi = (C.isna() & C.ffill().notna() & C.bfill().notna() & grandi.ffill()).sum().sum()
print("giorni mancanti dentro la vita di una serie grande:", int(buchi))
print("SPY: sedute", len(spy.loc["2016":]), "buchi", int(spy.loc["2016":].isna().sum().sum()), "annuo composto", round(float((spy.Adj.loc["2016":].iloc[-1] / spy.Adj.loc[:"2015-12-31"].iloc[-1]) ** (252 / len(spy.loc["2016":])) - 1), 4))
