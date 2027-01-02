"""Passo 1: per ogni anno gli indicatori di ogni serie (un anno per volta), i candidati e la lista di cosa manca per massimo e minimo.
Nessun rendimento."""
import json, re, warnings
import pandas as pd
from comune import *

cand, manca, tab = {}, {}, []
for Y in ANNI:
    f = T / f"pan_{Y}.parquet"
    p = universo(indicatori(casa(f"{Y-1}-01-01", f"{Y}-12-31")))
    p = p[p.data.dt.year == Y]
    q = p[p.ok & (p.c_r > 5) & (p.azioni21 >= 250_000) & (p.crsi < 10)]
    q = q[q.simbolo.str.fullmatch(r"[A-Z]+(\.[A-Z]+)?")]
    cand[Y] = sorted(q.col.unique())
    s = p[["col", "simbolo", "data", "o_a", "c_a", "c_a_orig", "c_r", "dollari", "crsi", "vol100", "azioni21", "dol21", "ok"]].copy()
    for k in ("crsi", "vol100", "azioni21", "dol21"):
        s[k] = s[k].astype("float32")
    s.to_parquet(f, index=False, compression="zstd")
    # cosa manca di massimo e minimo nella finestra da agosto dell'anno prima a gennaio dell'anno dopo
    da, a = pd.Timestamp(f"{Y-1}-08-01"), min(pd.Timestamp(f"{Y+1}-01-31"), FINE)
    c = casa(da, a, cand[Y])
    h = pd.read_parquet(D / "p176d_barre.parquet", columns=["col", "data", "h_a", "l_a"],
                        filters=[("data", ">=", da), ("data", "<=", a), ("col", "in", cand[Y])]).dropna().drop_duplicates(["col", "data"])
    m = c.merge(h, on=["col", "data"], how="left")
    inc = m.col[m.h_a.isna()].unique()
    sim = c[c.col.isin(inc)].drop_duplicates("col").simbolo
    sim = sorted(x for x in set(sim) if re.fullmatch(r"[A-Z]+(\.[A-Z]+)?", x))
    if (T / f"barre_{Y}.parquet").exists():
        gia = set(pd.read_parquet(T / f"barre_{Y}.parquet", columns=["simbolo"]).simbolo)
        sim = [x for x in sim if x not in gia]
    manca[Y] = sim
    tab.append((Y, len(q), len(cand[Y]), len(inc), len(sim), int(m.h_a.isna().sum())))
    print(Y, "giorni-titolo con crsi<10", len(q), "serie", len(cand[Y]), "con buchi in p176d", len(inc), "simboli da scaricare", len(sim), flush=True)
json.dump({str(k): [str(x) for x in v] for k, v in cand.items()}, open(T / "candidati.json", "w"))
json.dump({str(k): v for k, v in manca.items()}, open(T / "manca.json", "w"))
