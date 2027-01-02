"""Passo 3: massimo e minimo (come rapporti sulla chiusura), riscontro con la casa, ADX e condizioni del segnale; la barra del giorno dopo.
Un anno per volta. Scrive dati/p363/pool_ANNO.parquet (serie scaricate, giorni dell'universo) e dati/p363/conteggi.json. Nessun rendimento."""
import json, glob
import numpy as np, pandas as pd
from comune import *


def adx(h, l, c, n=10):
    su, giu = h.diff(), -l.diff()
    piu = su.where((su > giu) & (su > 0), 0.0)
    meno = giu.where((giu > su) & (giu > 0), 0.0)
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    liscia = lambda s: s.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    a = liscia(tr)
    pp, mm = 100 * liscia(piu) / a, 100 * liscia(meno) / a
    dx = 100 * (pp - mm).abs() / (pp + mm).where(pp + mm > 0)
    return liscia(dx)


def main():
    cand = json.load(open(T / "candidati.json"))
    cal = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).Date
    cal = pd.DatetimeIndex(cal[(cal >= "2015-08-01") & (cal <= FINE)])
    dopo = pd.Series(cal[1:], index=cal[:-1])
    conteggi = {}
    for Y in ANNI:
        cols = cand[str(Y)]
        da, a = pd.Timestamp(f"{Y-1}-08-01"), min(pd.Timestamp(f"{Y+1}-01-31"), FINE)
        c = casa(da, a, cols)
        h = pd.read_parquet(D / "p176d_barre.parquet", columns=["col", "data", "h_a", "l_a", "c_a"],
                            filters=[("data", ">=", da), ("data", "<=", a), ("col", "in", cols)]).dropna().drop_duplicates(["col", "data"])
        h["rh"], h["rl"] = h.h_a / h.c_a, h.l_a / h.c_a
        h = {k: g.set_index("data")[["rh", "rl", "c_a"]] for k, g in h.groupby("col")}
        files = glob.glob(str(T / "alp" / f"{Y}_*.parquet")) + ([str(T / f"barre_{Y}.parquet")] if (T / f"barre_{Y}.parquet").exists() else [])
        al = pd.concat([pd.read_parquet(f) for f in files]).drop_duplicates(["simbolo", "data"])
        al = al[(al.data >= da) & (al.data <= a)]
        al["rh"], al["rl"], al["c_a"] = al.h / al.c, al.l / al.c, al.c
        al = {k: g.set_index("data").sort_index()[["rh", "rl", "c_a"]] for k, g in al.groupby("simbolo")}
        righe, persi, fonte = [], [], {"p176d": 0, "alpaca": 0}
        incoerenti = 0
        for col, g in c.groupby("col", sort=False):
            g = g.set_index("data")
            scelta = None
            for nome, src in (("p176d", h.get(col)), ("alpaca", al.get(g.simbolo.iloc[0]))):
                if src is None:
                    continue
                com = g.index.intersection(src.index)
                if (nome == "p176d" and len(com) < len(g)) or len(com) < min(20, len(g)):
                    continue
                ra = (src.c_a[com].pct_change() - g.c_a_orig[com].pct_change()).abs()
                if (ra > 0.03).mean() > 0.03:
                    continue
                scelta = (nome, src.reindex(g.index))
                break
            if scelta is None:
                persi.append(col)
                continue
            fonte[scelta[0]] += 1
            x = g[["c_a", "o_a", "c_r"]].copy()
            x["rh"], x["rl"] = scelta[1].rh.clip(lower=1.0), scelta[1].rl.clip(upper=1.0)
            v = x.dropna(subset=["rh", "rl"])
            x["adx"] = adx(v.rh * v.c_a, v.rl * v.c_a, v.c_a)
            x["cade"] = 1 - x.rl * x.c_a / x.c_a.shift()
            x["dove"] = (1 - x.rl) / (x.rh - x.rl).where(x.rh > x.rl)
            l = x.rl * x.c_a
            incoerenti += int((x.o_a < l * 0.999).sum())
            l = np.minimum(l, x.o_a)
            d1 = dopo.reindex(x.index)
            x["d1"] = d1.to_numpy()
            x["l1"] = l.reindex(d1.to_numpy()).to_numpy()
            x["o1"] = x.o_a.reindex(d1.to_numpy()).to_numpy()
            x = x[x.index.year == Y]
            x["col"] = col
            righe.append(x.reset_index()[["col", "data", "d1", "l1", "o1", "adx", "cade", "dove"]])
        x = pd.concat(righe, ignore_index=True)
        p = pd.read_parquet(T / f"pan_{Y}.parquet")
        p = p[p.ok & (p.c_r > 5) & (p.azioni21 >= 250_000) & p.col.isin(set(x.col))]
        x = p.merge(x, on=["col", "data"], how="inner")
        x["segnale"] = (x.crsi < 10) & (x.adx > 30) & (x.cade >= 0.04) & (x.dove <= 0.25)
        prima = int(x.segnale.sum())
        dop = x[x.segnale].sort_values(["data", "crsi", "simbolo"]).duplicated(["data", "c_r", "dollari"])
        x.loc[dop[dop].index, "segnale"] = False
        x.to_parquet(P / f"pool_{Y}.parquet", index=False, compression="zstd")
        s = x[x.segnale]
        conteggi[Y] = dict(serie_candidate=len(cols), da_p176d=fonte["p176d"], da_alpaca=fonte["alpaca"], persi=len(persi), persi_cols=persi,
                           crsi10=int((x.crsi < 10).sum()), segnali=len(s), doppioni=prima - len(s), titoli=int(s.col.nunique()), giorni=int(s.data.nunique()),
                           senza_barra_dopo=int(s.l1.isna().sum()), apertura_sotto_minimo=incoerenti)
        print(Y, {k: v for k, v in conteggi[Y].items() if k != "persi_cols"}, flush=True)
    json.dump(conteggi, open(P / "conteggi.json", "w"))


main()
