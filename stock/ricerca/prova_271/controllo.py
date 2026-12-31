"""Prova 271: le posizioni di V1 con il movimento più grande (per cercare prezzi sbagliati) e il peso di ciascun lato. Non cambia nulla."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_271.conto import Mercato, simula
from stock.ricerca.prova_271.prova import gruppi
from stock.ricerca.prova_271.universo import OUT

M = pd.read_parquet(OUT / "mesi.parquet")
mk = Mercato(set((OUT / "servono.txt").read_text().split())); G = gruppi(M, 500, False, mk.cal)
R = []
for i, (t, m, sims) in enumerate(G):
    u = G[i + 1][0] if i + 1 < len(G) else len(mk.cal) - 1
    for lato, L in (("lungo", sims[:20]), ("corto", sims[-20:])):
        for s in L:
            j = mk.ix[s]
            if not mk.barra[t, j]: continue
            fine = mk.es[u, j] if i + 1 < len(G) and mk.barra[u, j] else mk.chiusa[u, j]
            R.append((str(mk.cal[t])[:7], lato, s, fine / mk.es[t, j] - 1))
P = pd.DataFrame(R, columns=["mese", "lato", "sim", "r"])
P.to_csv(OUT / "posizioni.csv", index=False)
print("media mensile per lato", P.groupby("lato").r.mean().round(4).to_dict())
# conteggi per mese: si aggiungono i corti non apribili della V1 (stessa simulazione, non è una variante)
ix = lambda a: np.array([[mk.ix[s] for s in a]])
_, st = simula(mk, [(t, ix(s[:20]), ix(s[-20:])) for t, m_, s in G], 1.00, 0.30, 0.30)
c = pd.read_csv(Path(__file__).parent / "conteggi.csv")
c["corti_non_apribili_V1_nel_mese_dopo"] = [st["vuoti_mese"].get(str(pd.Period(m_, "M") + 1), 0) for m_ in c.m]
c.to_csv(Path(__file__).parent / "conteggi.csv", index=False)
b = M[~M.fondo & M.cik.notna() & (M.c >= 5) & (M.n >= 15) & (M.m < pd.Period("2024-12", "M"))].sort_values("dol", ascending=False).drop_duplicates(["m", "cik"])
b = b[(b.groupby("m").cumcount() < 700) & b.az.isna()]
print("senza numero fra i 700 più scambiati: società diverse", b.cik.nunique(), "| media al mese", round(len(b) / b.m.nunique(), 1), "| corti vuoti al mese, media e massimo", round(float(c.iloc[:, -1].mean()), 1), int(c.iloc[:, -1].max()))
for r in P.reindex(P.r.abs().sort_values(ascending=False).index).head(10).itertuples():
    j = mk.ix[r.sim]; t = int(mk.cal.searchsorted(pd.Timestamp(r.mese + "-01")))
    print(r.mese, r.lato, r.sim, f"{r.r:+.2f} asta {mk.es_g[t, j]:.2f} chiusura {mk.grezza[t, j]:.2f}")
