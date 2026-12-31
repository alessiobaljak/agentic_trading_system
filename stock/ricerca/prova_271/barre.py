"""Prova 271: mette insieme le barre giornaliere già in casa (raw e all, solo fino al 31/12/2024, volume sopra zero).
Scrive dati/p271/barre.parquet: sim, g, o, c, v (raw), ca (chiusura all)."""
import glob, os, re
from multiprocessing import get_context
from pathlib import Path
import numpy as np, pandas as pd

DATI = Path(__file__).resolve().parents[1] / "dati"; OUT = DATI / "p271"; FINE = pd.Timestamp("2024-12-31")


def nomi(k):
    R = {}
    for n in sorted(os.listdir(DATI)):                                    # il file che finisce nel 2024 viene dopo di quello che finisce nel 2026
        m = re.match(rf"alpaca_(.+?)_1Day_2015-01-01_(2024-12-31|2026-12-12)_{k}\.csv\.gz$", n)
        if m and (m.group(2) == "2024-12-31" or m.group(1) not in R): R[m.group(1)] = n
    return R


def leggi(a):
    s, fr, fa = a
    def uno(f, col):
        try: d = pd.read_csv(DATI / f, usecols=lambda c: c in col)
        except (ValueError, pd.errors.EmptyDataError): return None
        if "ora" not in d or not len(d): return None
        d["g"] = pd.to_datetime(d.ora.str[:10]); d = d[(d.g <= FINE) & (d.Volume > 0)]
        return d.drop(columns="ora").drop_duplicates("g", keep="last")
    r = uno(fr, {"ora", "Open", "Close", "Volume"})
    if r is None or not len(r): return None
    x = r.rename(columns={"Open": "o", "Close": "c", "Volume": "v"})
    q = uno(fa, {"ora", "Close", "Volume"}) if fa else None
    x = x.merge(q[["g", "Close"]].rename(columns={"Close": "ca"}), on="g", how="left") if q is not None else x.assign(ca=np.nan)
    return x.assign(sim=s)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    R, A = nomi("raw"), nomi("all")
    with get_context("fork").Pool(1) as p: P = [x for x in p.imap(leggi, [(s, f, A.get(s)) for s, f in R.items()], chunksize=50) if x is not None]
    d = pd.concat(P, ignore_index=True); del P
    pr, pa = (pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "p025bis" / "barre" / f"{k}_*.parquet")))]).drop_duplicates(["sim", "g"]) for k in ("raw", "all"))
    pr = pr[(pr.g <= FINE) & (pr.v > 0)].rename(columns={"v": "v"}); pr = pr.merge(pa[["sim", "g", "c"]].rename(columns={"c": "ca"}), on=["sim", "g"], how="left")
    # chiusura all mancante: si prende da p025bis; titoli senza alcun file giornaliero: da p025bis (senza apertura)
    d = d.merge(pr[["sim", "g", "ca"]].rename(columns={"ca": "ca2"}), on=["sim", "g"], how="left"); d["ca"] = d.ca.fillna(d.ca2); d = d.drop(columns="ca2")
    solo = pr[~pr.sim.isin(set(d.sim))].assign(o=np.nan)
    d = pd.concat([d, solo[["sim", "g", "o", "c", "v", "ca"]]], ignore_index=True)
    for k in ("o", "c", "ca"): d[k] = d[k].astype("float32")
    d["v"] = d.v.astype("float32"); d["sim"] = d.sim.astype("category")
    d.sort_values(["sim", "g"]).to_parquet(OUT / "barre.parquet", index=False, compression="zstd")
    s = d.groupby("sim", observed=True).ca.apply(lambda x: x.isna().all())
    print("righe", len(d), "titoli", d.sim.nunique(), "senza all", int(s.sum()), "da p025bis", solo.sim.nunique(), "MB", round((OUT / "barre.parquet").stat().st_size / 1e6))
