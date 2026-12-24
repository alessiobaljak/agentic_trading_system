"""Prova 176: T5 della 175 sui titoli dal 501 al 1.500 (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_176.prova giorni_c | dati [et] | anno <Y> [et] | conto [et]"""
import glob, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste, dati_comuni as dc
from stock.ricerca.vault import PeriodoChiuso, aperta
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
RIS = Path(__file__).with_name("risultati"); DATI = Q.DATI


def gruppo(et):
    if et != "sviluppo":
        if not aperta(176): raise PeriodoChiuso("176 non aperta")
        from stock.ricerca import chiuso_gruppo1 as cg; cg.attiva()
    a, b = dc.universo_mensile(1500), dc.universo_mensile(500); k = pd.MultiIndex.from_frame(b[["mese", "simbolo"]]); u = a[~pd.MultiIndex.from_frame(a[["mese", "simbolo"]]).isin(k)]
    return u if et == "sviluppo" else u[pd.to_datetime(u.mese) >= "2024-12-01"]


def giorni_c():
    """Barre giornaliere aggiustate dal 1/9/2023 all'11/12/2026 dei titoli del gruppo 2025-2026."""
    from stock.ricerca.scarica_opzioni import chiedi
    S = sorted(gruppo("chiuso").simbolo.unique()); c = DATI / "p176"; c.mkdir(exist_ok=True); print(len(S))
    def uno(i):
        f = c / f"g_{i:03d}.parquet"
        if f.exists(): return
        R, tok = [], None
        while True:
            p = dict(symbols=",".join(S[i * 50:(i + 1) * 50]), timeframe="1Day", start="2023-09-01", end="2026-12-12", limit=10000, adjustment="all", feed="sip")
            if tok: p["page_token"] = tok
            j = chiedi("v2/stocks/bars", p)
            for s, L in (j.get("bars") or {}).items(): R += [(s, x["t"][:10], x["o"], x["c"], x["v"]) for x in L]
            tok = j.get("next_page_token")
            if not tok: break
        pd.DataFrame(R, columns=["simbolo", "ora", "Open", "Close", "Volume"]).to_parquet(f)
    with ThreadPoolExecutor(5) as ex: list(ex.map(uno, range((len(S) + 49) // 50)))
    (DATI / "univ1500c.txt").write_text("\n".join(S)); print("fatto")


def barre(et, u):
    S = set(u.simbolo)
    if et == "sviluppo": d = pd.concat([pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close", "Volume"], dtype={"simbolo": str}, keep_default_na=False) for f in sorted(glob.glob(str(DATI / "p167" / "all_*.csv.gz")))])
    else: d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "p176" / "g_*.parquet")))])
    d = d[d.simbolo.isin(S)]; t = pd.to_datetime(d.ora.astype(str).str[:10]); d = d.assign(ora=t); spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize(); cal = spy.index
    if et != "sviluppo": cal = cal[cal >= "2023-09-01"]
    return {c: d.drop_duplicates(["ora", "simbolo"]).pivot(index="ora", columns="simbolo", values=c).reindex(cal).astype("float32" if c == "Volume" else "float64").sort_index(axis=1) for c in ("Open", "Close", "Volume")}, spy.reindex(cal)


def finestre(cart, coppie):
    R = {k: [] for k in coppie}
    for f in sorted(glob.glob(str(DATI / cart / "*.parquet"))):
        d = pd.read_parquet(f, columns=["sim", "min", "vw", "v"]); g = pd.Timestamp(Path(f).stem); m = d["min"] % 60; d["pv"] = d.vw.astype(float) * d.v
        for k, (a, b, n) in coppie.items(): x = d[(m >= a) & (m <= b)].groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size")); x = x[x.n >= n]; R[k].append((x.pv / x.v).rename(g))
    return {k: pd.DataFrame(v) for k, v in R.items()}


def dati(et="sviluppo"):
    from stock.ricerca.prova_006 import prova as p6
    u = gruppo(et); P, spy = barre(et, u); _, elig, scambi = p6.prepara(P, u); c = "" if et == "sviluppo" else "c"
    G = aste.leggi_grezze(("grezze1500",) if et == "sviluppo" else ("grezze1500", "grezze1500c")).reindex(index=elig.index, columns=elig.columns); storia = P["Close"].notna().cumsum(); ins = pd.DataFrame(False, index=elig.index, columns=elig.columns); me = elig.index.to_period("M").to_timestamp()
    for m, x in u.groupby("mese"): ins.loc[me == pd.Timestamp(m), [c0 for c0 in x.simbolo if c0 in ins.columns]] = True
    elig = ins & (G >= 5) & (storia >= 60) & P["Close"].notna()                     # come la 13, ma prezzo minimo sul prezzo non aggiustato
    A = aste.pannelli(P, ("aste1500", "aste500") if et == "sviluppo" else ("aste1500", "aste500", "aste500c", "aste1500c"), grezze=G); print(A["conteggi"], flush=True); ix = dict(index=elig.index, columns=elig.columns)
    P1 = finestre("ore1545_1500" + c, {"P1": (40, 44, 2)})["P1"].reindex(**ix); Z, _ = M0.pannello(P, spy, elig, P1, A); q = finestre("quarti_1500" + c, {15: (28, 29, 1), 30: (13, 14, 1)}); mi = pd.MultiIndex.from_frame(Z[["g", "sim"]]); pr = lambda D: D.stack().reindex(mi).to_numpy()
    Z["giu"] = pr(P1 / (A["ch"].shift(1) / A["k"]) - 1); p = lambda s: s.groupby(Z.g).rank(pct=True) - .5; Z["giu_r"] = p(Z.giu); Z["prezzo"] = p(Z.P1)
    for k in (15, 30): Z[f"q{k}"] = p(pd.Series(-(Z.P1.to_numpy() / pr(q[k].reindex(**ix)) - 1), index=Z.index)).fillna(0)
    Z["yb"] = pr(A["notte_barre"].shift(-1)); V = pd.concat([pd.read_parquet(f, columns=["sim", "g", "ap", "ap_n", "ch", "ch_n"]) for k in (("aste1500", "aste500") if et == "sviluppo" else ("aste1500c", "aste500c")) for f in glob.glob(str(DATI / k / "*.parquet"))]).drop_duplicates(["sim", "g"]).set_index(["g", "sim"])
    Z["usd_ch"] = (V.ch * V.ch_n).reindex(mi).to_numpy(); d1 = pd.Series(elig.index, index=elig.index).shift(-1); Z["usd_ap"] = (V.ap * V.ap_n).reindex(pd.MultiIndex.from_arrays([Z.g.map(d1), Z.sim])).to_numpy()
    if et != "sviluppo": Z = Z[Z.g >= "2024-12-31"]
    Z = Z[Z.g >= "2017-01-01"]
    for k in T.F: Z[k] = Z[k].astype("float32")
    Z.to_parquet(DATI / f"p176_{et}.parquet"); print(Z.shape, Z.g.min().date(), Z.g.max().date(), "titoli al giorno", round(len(Z) / Z.g.nunique()))


def modelli(a):
    """I 5 modelli della 175 per l'anno a, allenati sui 500 grandi fino all'anno prima, salvati."""
    import joblib
    from sklearn.ensemble import HistGradientBoostingRegressor
    B = pd.read_parquet(DATI / "p175_sviluppo.parquet", columns=["g", "sim", "y", "nspy"] + T.F)
    if a > 2025: C = pd.read_parquet(DATI / "p175_chiuso.parquet", columns=["g", "sim", "y", "nspy"] + T.F); B = pd.concat([B, C[C.g > B.g.max()]], ignore_index=True)
    y = B.g.dt.year; gt = np.sort(B.g[y < a].unique()); tr = B[(y < a) & (B.g <= gt[-6]) & B.y.notna()]; t = (tr.y - tr.nspy).clip(-.05, .05)
    L = [HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(tr[T.F], t) for s in range(1, 6)]
    (DATI / "p176").mkdir(exist_ok=True); joblib.dump(L, DATI / "p176" / f"m_{a}.joblib", compress=3); print(a, len(tr), flush=True)


def anno(a, et="sviluppo"):
    import joblib
    L = joblib.load(DATI / "p176" / f"m_{a}.joblib"); te = pd.read_parquet(DATI / f"p176_{et}.parquet"); te = te[te.g.dt.year == a]; p = sum(m.predict(te[T.F]) for m in L) / 5
    te[["g", "sim", "y", "yb", "nspy", "giorni", "giu", "P1", "ch", "usd_ch", "usd_ap", "notte252", "oggi"]].assign(T5=p).to_parquet(DATI / f"p176_{et}_{a}.parquet"); print(a, len(te), flush=True)


def conto(et="sviluppo"):
    pd.set_option("display.width", 240, "display.max_columns", 20); Z = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / f"p176_{et}_20*.parquet")))], ignore_index=True); R, S = {}, {}
    for n in (25, 50): x = Q.rend(Q.posizioni(Z, Z.T5, n), n); R[f"T5|{n}"] = Q.riga(x); S[f"T5|{n}"] = x; print("T5", n, (100 * x.groupby(x.index.year).sum()).round(1).to_dict())
    f = Q.posizioni(Z, Z.T5, 25)
    for e in (1e-4, 2e-4, 5e-4): R[f"T5|25 +{1e4*e:g}pb per lato"] = Q.riga(Q.rend(f, 25, extra=e))
    R["T5|25 con le barre"] = Q.riga(Q.rend(f, 25, y="yb")); so = (f.usd_ch < 5e4) | (f.usd_ap < 5e4); print("posizioni con un'asta sotto 50.000 $:", round(100 * so.mean(), 1), "%"); g = f[~so]; r = g.assign(r=g.lato * g.y.fillna(0)).groupby(["g", "lato"]).r.mean().unstack(); R["T5|25 senza aste sottili"] = Q.riga(.5 * r.sum(axis=1)); R["T5|25 senza notti oltre 40%"] = Q.riga(Q.rend(f[f.y.abs().fillna(0) <= .4], 25))
    R["solo la 13 (notte252)|25"] = Q.riga(Q.rend(Q.posizioni(Z, Z.notte252, 25), 25)); R["oggi|25"] = Q.riga(Q.rend(Q.posizioni(Z, Z.oggi, 25), 25)); R = pd.DataFrame(R).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); print(R.round(2).to_string())


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "anno": [anno(int(y), a[2]) for y in a[1].split(",")]
    elif a[0] == "modelli": [modelli(int(y)) for y in a[1].split(",")]
    else: {"dati": dati, "conto": conto, "giorni_c": giorni_c}[a[0]](*a[1:])
