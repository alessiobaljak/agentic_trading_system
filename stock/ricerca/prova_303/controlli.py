"""Prova 303: controlli dei dati, prima di ogni rendimento della strategia."""
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_303.scarica import SIM, lente

D = Path(__file__).resolve().parents[1] / "dati" / "p303"


def main():
    y = pd.read_parquet(D / "yahoo.parquet"); ev = pd.read_parquet(D / "eventi.parquet")
    adj = y.pivot(index="g", columns="sim", values="adj"); cl = y.pivot(index="g", columns="sim", values="close")
    g = pd.read_parquet(D / "alpaca_grezze.parquet"); a = pd.read_parquet(D / "alpaca_corrette.parquet")
    g = g.pivot(index="g", columns="sim", values="c"); a = a.pivot(index="g", columns="sim", values="c")
    print("sedute yahoo", len(adj), "dal 2016", len(adj.loc["2016":]), "alpaca", len(g), "buchi yahoo", int(adj.isna().sum().sum()), "buchi alpaca", int(g.isna().sum().sum()))
    print("date uguali dal 2016:", adj.loc["2016":].index.equals(g.index))
    r = adj.pct_change().loc["2016-01-05":]; ra = a.pct_change().loc["2016-01-05":]
    diff = (r - ra.reindex(r.index)).stack()
    print("Yahoo contro Alpaca corretto: |diff| media %.5f%%, sopra 0,3%%: %d, sopra 1%%: %d" % (diff.abs().mean() * 100, (diff.abs() > 0.003).sum(), (diff.abs() > 0.01).sum()))
    diff[diff.abs() > 0.003].to_csv(D / "diff_alpaca.csv")
    print(diff[diff.abs() > 0.003].abs().sort_values(ascending=False).head(6).round(4).to_string())
    f = (g / cl.reindex(g.index)).round(2)
    print("rapporto chiusura grezza / Yahoo (mediana per fondo):", f.median().round(2).to_dict())
    u = pd.read_parquet(D / "aste50.parquet").dropna(subset=["ch"]).drop_duplicates(["sim", "scelta", "g"]); div = ev[ev.tipo == "dividends"].set_index(["g", "sim"]).valore
    ch = u.set_index(["sim", "scelta", "g"]).ch.astype(float)
    D50 = []
    for (s, t), x in ch.groupby(level=[0, 1]):
        x = x.droplevel([0, 1]).sort_index()
        if len(x) != 2 or x.isna().any(): D50.append((s, t, np.nan)); continue
        # dividendo di Yahoo riportato al prezzo vero del giorno (i frazionamenti successivi lo dividono)
        d = div.get((t, s), 0.0) * g.loc[t, s] / cl.loc[t, s]
        D50.append((s, t, (x.iloc[1] + d) / x.iloc[0] - 1 - r.loc[t, s]))
    d50 = pd.DataFrame(D50, columns=["sim", "g", "diff"]); d50.to_csv(D / "diff_aste.csv", index=False)
    v = d50["diff"].dropna().abs()
    print("aste, 50 sedute: coppie %d, mancanti %d, mediana %.4f%%, 99° %.3f%%, massimo %.3f%%, sopra 0,3%%: %d" % (
        len(v), int(d50["diff"].isna().sum()), v.median() * 100, v.quantile(0.99) * 100, v.max() * 100, (v > 0.003).sum()))
    segnalate(y, ev, r, g, cl, div)


def segnalate(y, ev, r, g, cl, div):
    """Le sedute in cui Yahoo e Alpaca corretto differiscono oltre lo 0,3%: si confrontano con le aste ufficiali."""
    f = D / "diff_alpaca.csv"; x = pd.read_csv(f, parse_dates=["g"]); x.columns = ["g", "sim", "diff"]
    fa = D / "aste_segnalate.parquet"; sed = r.index
    if not fa.exists():
        R = []
        for t in sorted(x.g.unique()):
            t = pd.Timestamp(t)
            for gg in (g.index[g.index.get_loc(t) - 1], t):
                j = lente("v2/stocks/auctions", dict(symbols=",".join(SIM), start=str(gg.date()), end=str(gg.date()) + "T23:59:00Z", limit=10000, feed="sip"))
                for s, L in (j.get("auctions") or {}).items():
                    for q in L: R.append((s, gg, t, scegli([z for z in (q.get("c") or []) if z["t"][:10] == q["d"]])[0]))
        pd.DataFrame(R, columns=["sim", "g", "scelta", "ch"]).to_parquet(fa)
    u = pd.read_parquet(fa).dropna(subset=["ch"]).drop_duplicates(["sim", "scelta", "g"]).set_index(["sim", "scelta", "g"]).ch.astype(float).sort_index()
    E = []
    for q in x.itertuples():
        v = u.loc[(q.sim, q.g)]
        d = div.get((q.g, q.sim), 0.0) * g.loc[q.g, q.sim] / cl.loc[q.g, q.sim]
        E.append((q.sim, q.g, (v.iloc[1] + d) / v.iloc[0] - 1 - r.loc[q.g, q.sim]))
    e = pd.DataFrame(E, columns=["sim", "g", "diff"]); e.to_csv(D / "diff_segnalate.csv", index=False)
    brutte = e[e["diff"].abs() > 0.003]
    print("segnalate", len(e), "Yahoo lontano dalle aste oltre 0,3%:", len(brutte))
    print(brutte.sort_values("diff", key=abs, ascending=False).head(8).to_string(index=False))


if __name__ == "__main__":
    main()
