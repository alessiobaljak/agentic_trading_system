"""Prova 219: universo, annunci, sorprese (nessun rendimento qui). Letture in AMBIGUITA.md."""
import re
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.legame import legame, attacca
from stock.ricerca.prova_184.scarica import moduli
from stock.ricerca.prova_215.comune import fondi
from stock.ricerca.rettifiche import correggi

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p219"
NY = "America/New_York"; FINE = pd.Timestamp("2024-12-31")


def spy(tipo):
    d = pd.read_csv(DATI / f"alpaca_SPY_1Day_2016-01-01_2024-12-31_{tipo}.csv.gz")
    d.index = pd.to_datetime(d.ora.astype(str).str[:10])
    return d[d.index <= FINE]


def pannelli():
    """Tavole giorni x serie: CA (corretta), CR (grezza), DV (dollari), CS (corretta per i soli frazionamenti, se scaricata)."""
    S = spy("all"); cal = S.index
    def lungo(adj, col):
        return pd.concat([pd.read_parquet(f, columns=["sim", "g"] + col).astype({"sim": str}) for f in sorted((D / "barre").glob(f"{adj}_*.parquet"))], ignore_index=True).drop_duplicates(["sim", "g"])
    r = lungo("raw", ["c", "v", "vw"]); a = lungo("all", ["c"])
    sim = sorted(set(r.sim) & set(a.sim)); ic = pd.Index(sim)
    def tav(g, s, v):
        M = np.full((len(cal), len(sim)), np.nan, np.float32); i = cal.get_indexer(g); j = ic.get_indexer(s); ok = (i >= 0) & (j >= 0); M[i[ok], j[ok]] = v[ok]
        return pd.DataFrame(M, index=cal, columns=sim)
    CR = tav(r.g, r.sim, r.c.to_numpy()); DV = tav(r.g, r.sim, (r.v * r.vw.astype(float)).to_numpy("float32")); CA = tav(a.g, a.sim, a.c.to_numpy())
    CA = CA.where(CA > 0); CR = CR.where(CR > 0)
    CA = correggi(CA.astype("float64"), mercato=S.Close.pct_change())
    CS = None
    if (D / "split.parquet").exists():
        s = pd.read_parquet(D / "split.parquet").astype({"sim": str}).drop_duplicates(["sim", "g"])
        CS = CR.copy(); x = tav(s.g, s.sim, s.c.to_numpy())
        for c in set(s.sim) & set(sim): CS[c] = x[c]
    return cal, S.Close.astype(float), spy("raw").Close.reindex(cal).astype(float), CA, CR, DV, CS


def societa(DV):
    """Per ogni mese, la societa' (numero SEC) di ogni serie con barre in quel mese: solo da legame.attacca()."""
    L = legame(); F = fondi(); mesi = DV.index.to_period("M").to_timestamp(); R = []
    for m, g in DV.groupby(mesi):
        s = [c for c in g.columns[g.notna().any().to_numpy()] if c not in F]
        x = attacca(pd.DataFrame({"g": m + pd.Timedelta(days=14), "sim": s}), L)
        R.append(x.dropna(subset=["cik"]).assign(mese=m))
    d = pd.concat(R, ignore_index=True)
    return d[["mese", "sim", "cik"]].astype({"cik": "int64"})


def classifiche(cal, CR, DV, soc):
    """Per ogni seduta i: societa' ordinate per media dei dollari delle 60 sedute fino a i-2 (almeno 40). Rende {i: DataFrame(cik, j, med, prezzo, posto)}."""
    V = DV.fillna(np.nan).astype("float64")
    med = V.rolling(60, min_periods=40).mean().to_numpy()
    P = CR.to_numpy(); col = {s: j for j, s in enumerate(DV.columns)}
    per_mese = {m: (g.sim.map(col).to_numpy(), g.cik.to_numpy()) for m, g in soc.groupby("mese")}
    out = {}
    for i in range(62, len(cal)):
        j, cik = per_mese[cal[i - 2].to_period("M").to_timestamp()]
        v = med[i - 2, j]; ok = np.isfinite(v)
        o = np.argsort(-v[ok], kind="stable"); j2, c2, v2 = j[ok][o], cik[ok][o], v[ok][o]
        _, primo = np.unique(c2, return_index=True); primo.sort()
        primo = primo[:1500]
        out[i] = pd.DataFrame({"cik": c2[primo], "j": j2[primo], "med": v2[primo], "prezzo": P[i - 2, j2[primo]], "posto": np.arange(1, len(primo) + 1)}).set_index("cik")
    return out


def righe_eps():
    e = pd.concat([pd.read_parquet(D / "eps.parquet")] + ([pd.read_parquet(D / "eps_coda.parquet")] if (D / "eps_coda.parquet").exists() else []), ignore_index=True)
    e["pe"] = pd.to_datetime(e.period_end_date.astype(str).str[:10])
    for k in ("reported", "estimate"): e[k] = pd.to_numeric(e[k], errors="coerce")
    return e.drop_duplicates(["act_symbol", "pe"])[["act_symbol", "pe", "reported", "estimate"]]


def con_cik(e):
    """Simbolo di eps_history -> societa', con il simbolo scritto dalla societa' nei moduli 3/4/5 di allora (entro un anno dal trimestre)."""
    m = moduli().sort_values("data"); G = {s: (g.data.to_numpy(), g.cik.to_numpy()) for s, g in m.groupby("sim")}
    un = np.timedelta64(365, "D"); ciks = []
    for s, pe in zip(e.act_symbol, e.pe.to_numpy()):
        x = G.get(s)
        if x is None: ciks.append(-1); continue
        a, b = np.searchsorted(x[0], pe - un), np.searchsorted(x[0], pe + un)
        if a == b: ciks.append(-1); continue
        u, n = np.unique(x[1][a:b], return_counts=True); ciks.append(int(u[n.argmax()]))
    return e.assign(cik=ciks)


def annunci(cal, e):
    """Primo 8-K 2.02 fra fine trimestre + 8 e + 100 giorni. Rende una riga per (societa', 8-K) con l'indice del giorno di reazione (-1 = in seduta, escluso)."""
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet"); d = d[(d.form == "8-K")]
    d = d[d["items"].str.contains("2.02", regex=False)]; d = d[d["items"].str.split(",").map(lambda v: "2.02" in v)]
    d["t"] = d.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)
    d = d[d.t < FINE + pd.Timedelta(days=1)]
    G = {c: (g.t.to_numpy(), g.acc.to_numpy()) for c, g in d.sort_values("t").groupby("cik")}
    e = e[e.cik > 0].copy()
    e["completo"] = e.reported.notna() & e.estimate.notna()
    e = e.sort_values(["cik", "pe", "completo"], ascending=[True, True, False]).drop_duplicates(["cik", "pe"])
    T, A = [], []
    for c, pe in zip(e.cik, e.pe.to_numpy()):
        x = G.get(c); t = np.datetime64("NaT"); a = None
        if x is not None:
            k = np.searchsorted(x[0], pe + np.timedelta64(8, "D"))
            if k < len(x[0]) and x[0][k] < pe + np.timedelta64(101, "D"): t, a = x[0][k], x[1][k]
        T.append(t); A.append(a)
    e["t"] = T; e["acc"] = A; e = e.dropna(subset=["acc"])
    e = e.sort_values(["cik", "pe"]).drop_duplicates(["cik", "acc"], keep="last")
    g = e.t.dt.normalize(); minuti = e.t.dt.hour * 60 + e.t.dt.minute
    seduta = g.isin(cal)
    dopo = minuti >= 960; dentro = seduta & (minuti >= 570) & ~dopo
    k = np.where(seduta & ~dopo, cal.searchsorted(g), cal.searchsorted(g, side="right"))
    e["i"] = np.where(dentro | (k >= len(cal)), -1, k)
    return e
