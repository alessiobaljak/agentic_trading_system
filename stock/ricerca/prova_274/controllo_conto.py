"""Prova 274: ricontrollo del conto con una strada diversa (media semplice dei rendimenti apertura-apertura, senza spese) e due conteggi.
Uso: python3 -m stock.ricerca.prova_274.controllo_conto"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_274 import membri as M, pannello as P
from stock.ricerca.prova_274.aste_scarica import giorni_di_ribilancio
from stock.ricerca.prova_274 import segnali as G

QUI = Path(__file__).parent
p, _ = P.pannello()
gg = giorni_di_ribilancio(p)
T = pd.read_parquet(P.C / "membri_V1.parquet"); T["mese"] = pd.PeriodIndex(T.mese, freq="M")
x = p[p.col.isin(set(T.col)) & (p.g >= "2016-05-01")]
O = x.pivot(index="g", columns="col", values="o_a"); C = x.pivot(index="g", columns="col", values="c_a")
mesi = sorted(gg)
tot, R = 1.0, []
for i, m in enumerate(mesi):
    g0 = gg[m]
    a = O.loc[g0]
    if i + 1 < len(mesi):
        g1 = gg[mesi[i + 1]]
        fine = C.loc[g0:g1 - pd.Timedelta(days=1)].ffill().iloc[-1]
        b = O.loc[g1].fillna(fine)
    else:
        b = C.loc[g0:].ffill().iloc[-1]
    r = (b / a - 1)[list(T[T.mese == m].col)].fillna(0.0)
    R.append(r.mean()); tot *= 1 + r.mean()
s = pd.read_csv(QUI / "serie.csv", index_col=0, parse_dates=True)
eq = (1 + s.V1).cumprod(); dd = eq / np.maximum.accumulate(np.maximum(eq, 1)) - 1
print(f"altra strada V1: totale {tot - 1:.1%} (conto {eq.iloc[-1] - 1:.1%}); discesa peggiore del conto {dd.min():.1%} fondo {dd.idxmin():%Y-%m-%d}, cima {eq[:dd.idxmin()].idxmax():%Y-%m-%d}")
S = pd.read_parquet(P.C / "segnali.parquet")
d = G.voci(); ip = d[d.tag == "ResearchAndDevelopmentInProcess"]; ip = ip[ip.value > 0][["adsh", "value", "data"]]
A = T.drop_duplicates(["cik", "deposito"]).merge(S[["cik", "depositato", "adsh", "periodo", "rs"]], left_on=["cik", "deposito"], right_on=["cik", "depositato"])
q = A.merge(ip, on="adsh"); q = q[(q.data == q.periodo) & (q.value >= .2 * q.rs)]
print(f"segnali V1 usati {len(A)}; con ricerca comprata (voce a parte) almeno un quinto della spesa: {q.adsh.nunique()}")
tutte = set(S[S.aumento & (S.depositato >= "2015-01-01")].cik)
con = set(P.attacca(p[p.g.isin(set(M.fine_mese(p).values()))][["g", "sim"]]).cik.dropna())
z = S[S.cik.isin(tutte - con)].sort_values("ricavi", ascending=False).drop_duplicates("cik")
print("senza prezzi", len(z), "di cui moduli esteri", int(z.modulo.isin(["20-F", "40-F"]).sum()), "| i più grandi:", "; ".join(z.nome.head(12)))
