"""Prova 168: ordini limite di acquisto all'asta d'apertura (REGOLE.md). Uso: python3 -m stock.ricerca.prova_168.prova tabella|conto [sviluppo|chiuso]"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.vault import FINE_SVILUPPO, aperta, PeriodoChiuso
from stock.ricerca.contanti import contanti_giornalieri
QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = QUI.parent / "dati"
FASCE = [(25, 2.77e-4), (100, 4.06e-4), (250, 5.87e-4), (10 ** 9, 7.65e-4)]


def tabella(et="sviluppo"):
    """Una riga per titolo e giorno: riferimento, asta d'apertura, prezzo 9:31-9:35, asta di chiusura, posto per scambi, scarto medio passato."""
    if et != "sviluppo" and not aperta(168): raise PeriodoChiuso("168 non aperta")
    from stock.ricerca import dati_comuni as dc
    R = []
    for f in sorted(glob.glob(str(DATI / "p168" / "*.parquet"))):
        g = pd.Timestamp(Path(f).stem)
        if (g > FINE_SVILUPPO) != (et != "sviluppo"): continue
        d = pd.read_parquet(f); d["pv"] = d.vw.astype(float) * d.v
        a = d[(d["min"] >= 560) & (d["min"] <= 567)].groupby("sim").agg(n0=("v", "size"), pv=("pv", "sum"), v0=("v", "sum")); b = d[(d["min"] >= 571) & (d["min"] <= 575)].groupby("sim").agg(n1=("v", "size"), pw=("pv", "sum"), v1=("v", "sum"))
        x = a.join(b, how="outer"); x["P0"] = x.pv / x.v0; x["U1"] = x.pw / x.v1; x["g"] = g; R.append(x[["g", "n0", "v0", "P0", "n1", "U1"]].reset_index())
    T = pd.concat(R).rename(columns={"index": "sim"}); A = pd.concat([pd.read_parquet(f) for f in glob.glob(str(DATI / ("aste500" if et == "sviluppo" else "aste500c") / "*.parquet"))]).drop_duplicates(["sim", "g"])
    T = T.merge(A, on=["sim", "g"], how="left"); u = dc.universo_mensile(500) if et == "sviluppo" else pd.read_csv(DATI / "univ_chiuso.csv", dtype={"simbolo": str}, keep_default_na=False)
    u["m"] = pd.to_datetime(u.mese).dt.to_period("M"); u["posto"] = u.groupby("m").cumcount() + 1; T["m"] = T.g.dt.to_period("M"); T = T.merge(u[["m", "simbolo", "posto"]], left_on=["m", "sim"], right_on=["m", "simbolo"], how="inner").drop(columns=["simbolo", "m"])
    T["d"] = np.where((T.n0 >= 2) & (T.ap > 0), T.ap / T.P0 - 1, np.nan); T = T.sort_values(["sim", "g"])
    T["sc21"] = T.groupby("sim").d.transform(lambda z: z.abs().rolling(21, min_periods=5).mean().shift(1)); T.reset_index(drop=True).to_parquet(DATI / f"p168_tabella_{et}.parquet"); print(T.shape, T[["P0", "ap", "U1", "ch"]].notna().mean().round(3).to_dict())


def campione():
    from stock.ricerca.prova_013.scarica import giorni_campionati
    return pd.DatetimeIndex(giorni_campionati())


def operazioni(T, x):
    """Ordini eseguibili: ordine a P0*(1-x) al centesimo per difetto; eseguito se asta <= limite."""
    q = T[(T.n0 >= 2) & T.P0.gt(5) & T.sc21.notna()].copy(); q["lim"] = np.floor(q.P0 * (1 - x) * 100 + 1e-6) / 100
    q["fatto"] = q.ap.gt(0) & (q.ap <= q.lim + 1e-9); q["mezzo"] = np.select([q.posto <= a for a, _ in FASCE], [b for _, b in FASCE])
    return q


def giornate(q, n_ordini, conto, uscita, extra=0.0, meta_al_limite=False):
    z = q[q.groupby("g").sc21.rank(ascending=False, method="first") <= n_ordini]; f = z[z.fatto].copy(); f["quote"] = np.floor(1000 / f.lim)
    if meta_al_limite: f["quote"] = np.where(np.abs(f.ap - f.lim) < 1e-6, np.floor(f.quote / 2), f.quote)
    pu = f.U1 * (1 - f.mezzo - extra) if uscita == "U1" else f.ch * (1 - extra)
    f["r"] = pu / f.ap - 1; f = f[f.r.notna() & (f.r.abs() < .5)]; f["usd"] = f.quote * f.ap * f.r
    return (f.groupby("g").usd.sum() / conto).reindex(sorted(z.g.unique())).fillna(0.0), f


def riga(x, f):
    t = x.mean() / x.std() * np.sqrt(len(x)); a = x.groupby(x.index.year).sum(); att = x[x != 0]; p = lambda k: 100 * (x.groupby(x.index.to_period(k)).sum() > 0).mean()
    return dict(op_giorno=len(f) / len(x), op_pb=1e4 * f.r.mean(), op_med=1e4 * f.r.median(), vinte=100 * (f.r > 0).mean(), annuo=100 * x.mean() * 252, sharpe=x.mean() / x.std() * 252 ** .5, t=t, giorni=100 * (x > 0).mean(), giorni_att=100 * (att > 0).mean(), sett=p("W"), mesi=p("M"),
                peggiore=100 * x.min(), senza10=100 * x.sort_values().iloc[:-10].sum() / (len(x) / 252), anni_neg=int((a < 0).sum()))


def conto(et="sviluppo"):
    T = pd.read_parquet(DATI / f"p168_tabella_{et}.parquet"); T["g"] = pd.to_datetime(T.g); S, R = {}, {}
    if et == "sviluppo": T = T[~T.g.isin(campione())]
    for x in (.003, .005, .01):
        q = operazioni(T, x)
        for u in ("U1", "U2"):
            for n, c in ((40, 1e4), (400, 1e5)):
                s, f = giornate(q, n, c, u); k = f"x{x}|{u}|{n}"; S[k] = s; R[k] = riga(s, f)
                if k == "x0.005|U1|40":
                    print("V0 per anno %:", (100 * s.groupby(s.index.year).sum()).round(1).to_dict())
                    for nome, kw in {"uscita 5 pb peggiore": dict(extra=5e-4), "meta' al limite": dict(meta_al_limite=True)}.items(): print(nome, {a: round(b, 2) for a, b in riga(*giornate(q, n, c, u, **kw)).items() if a in ("op_pb", "annuo", "t", "giorni", "mesi")})
                    z = q[q.groupby("g").sc21.rank(ascending=False, method="first") <= n]; w = z[~z.fatto & z.ap.gt(0)]; r = w.U1 * (1 - w.mezzo) / w.ap - 1; print("controllo: stessi titoli comprati all'asta senza condizione, pb:", round(1e4 * r[r.abs() < .5].mean(), 2))
    R = pd.DataFrame(R).T; R.to_csv(RIS / f"varianti_{et}.csv"); pd.DataFrame(S).to_csv(RIS / f"serie_{et}.csv"); pd.set_option("display.width", 230, "display.max_columns", 20); print(R.round(2).to_string())


if __name__ == "__main__": {"tabella": tabella, "conto": conto}[sys.argv[1]](*sys.argv[2:])
