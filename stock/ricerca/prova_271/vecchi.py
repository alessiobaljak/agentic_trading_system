"""Prova 271: società sparite il cui simbolo è stato riusato (o rinominato): barre con il giorno di validità (asof). La serie si chiama SIMBOLO~ ."""
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_271.scarica import barre, OUT

# simbolo, giorno in cui valeva, società (numero SEC): da mappa.csv le serie senza barre nel periodo, più quelle cercate a mano senza esito
CERCA = [("S", "2016-02-01", None), ("TE", "2016-02-01", None), ("STI", "2016-02-01", None), ("FTI", "2016-02-01", None), ("GPT", "2016-02-01", None), ("IHS", "2016-02-01", None), ("DYN", "2016-04-01", None),
         ("SFR", "2016-02-01", None), ("TIME", "2016-02-01", None), ("TGE", "2018-08-01", None), ("SG", "2018-12-03", None),
         ("COG", "2021-01-04", 858470), ("TYC", "2016-02-01", 833444), ("HSP", "2015-06-01", None), ("PCL", "2016-01-05", None), ("BRCM", "2016-01-05", None)]

if __name__ == "__main__":
    m = pd.read_csv(OUT / "mappa.csv", keep_default_na=False); cik = dict(zip(m.sim, m.cik))
    E = pd.read_parquet(OUT / "extra.parquet"); P, R = [], []
    for s, g, c in CERCA:
        r = barre([s], g, "raw")
        if not len(r): print(s, "niente", end="; "); continue
        a = barre([s], g, "all"); x = r.merge(a[["sim", "g", "c"]].rename(columns={"c": "ca"}), on=["sim", "g"], how="left")
        nuovo = s + "~"; P.append(x.assign(sim=nuovo)); c = c or cik.get(s)
        if c: R.append((int(c), nuovo, x.g.min(), x.g.max(), g))
        print(s, len(x), str(x.g.min())[:10], str(x.g.max())[:10], round(float(x.c.iloc[0]), 2), c, end="; ", flush=True)
    E = pd.concat([E[~E.sim.str.endswith("~")]] + P, ignore_index=True)
    for k in ("o", "c", "v", "ca"): E[k] = E[k].astype("float32")
    E.to_parquet(OUT / "extra.parquet", index=False)
    pd.DataFrame(R, columns=["cik", "sim", "da", "a", "asof"]).to_csv(OUT / "vecchi.csv", index=False)
