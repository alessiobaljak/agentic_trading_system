"""Prova 134, controllo prima dei rendimenti: quanti titoli usciti dalla borsa hanno le barre, per anno (fra quelli dell'universo).
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_134.copertura
"""
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

P = Path(__file__).resolve().parent
x = pd.read_pickle(P / "dati" / "pulito.pkl")
b, cal, alias = x["barre"].sort_values(["seg", "p"]).copy(), x["cal"], x["alias"]
b["dol42"] = b.groupby("seg")["dollari"].transform(lambda s: s.rolling(42, min_periods=1).sum()) / 42
mese = cal.to_period("M")
ult = pd.Series(np.arange(len(cal)), index=mese).groupby(level=0).max()
f = b[b.p.isin(ult.values) & (b.c_r >= 10) & (b.dol42 >= 20e6)]
f = f.sort_values(["p", "dol42"], ascending=[True, False]).groupby("p").head(1000)
uni = set(f.seg)
s = b.groupby("seg").agg(p0=("p", "min"), p1=("p", "max"), simbolo=("simbolo", "first"), ent=("ent", "first"))
u = s.loc[sorted(uni)]
usc = u[u.p1 < len(cal) - 1].copy()
usc["anno"] = cal[usc.p1].year

ca = json.loads(gzip.open(P / "dati" / "azioni_societarie.json.gz", "rt").read())
acquisite = {}
for k in ("stock_mergers", "cash_mergers", "stock_and_cash_mergers"):
    for r in ca.get(k, []):
        d = r.get("effective_date") or r.get("process_date")
        if r.get("acquiree_symbol"):
            acquisite[r["acquiree_symbol"]] = d

tab = []
for anno in range(2016, 2025):
    vivi = int(((cal[u.p0.to_numpy()].year <= anno) & (cal[u.p1.to_numpy()].year >= anno)).sum())
    uu = usc[usc.anno == anno]
    rico = sum(any(n in acquisite for n in alias[e].split()) for e in uu.ent)
    tab.append({"anno": anno, "titoli_dell_universo_vivi": vivi, "usciti_nell_anno": len(uu), "quota": round(len(uu) / max(vivi, 1), 3),
                "di_cui_acquisizioni_note": rico})
t = pd.DataFrame(tab)
t.to_csv(P / "risultati" / "copertura_uscite.csv", index=False)
print(t.to_string(index=False))

NOTI = ("TWTR FRC SIVB ATVI ABMD MON TWX WFM LNKD YHOO CTXS CELG XLNX RHT TIF AGN RTN SGEN SPLK VMW PXD BBBY CTL ESRX AET COL CA STI "
        "BBT LLL HES MRO DFS CERN MXIM ALXN VAR NLSN MYL ETFC AMTD APC CXO NBL XEC").split()
presenti = {n for e in u.ent.unique() for n in alias[e].split()}
print("mancano dei", len(NOTI), "usciti o rinominati noti:", [n for n in NOTI if n not in presenti])
