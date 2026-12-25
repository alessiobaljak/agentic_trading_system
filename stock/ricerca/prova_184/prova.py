"""Prova 184 (REGOLE.md, AMBIGUITA.md): la 176 V2 con le notizie della SEC, il settore, i gemelli e le vendite allo scoperto. Solo sviluppo, fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_184.prova tavole | modelli V2,C,V0 [processi] | conto"""
import glob, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste, dati_comuni as dc
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_176.completo_conto import nuove
from stock.ricerca.prova_176.completo_sviluppo import C as CD, E as ELENCO
from stock.ricerca.prova_176.conto_finale import prudente
from stock.ricerca.prova_176.conto_vero import conto as conto_azioni
from stock.ricerca.prova_176.prova import barre, finestre, gruppo
from stock.ricerca.prova_184.scarica import simbolo, moduli
from stock.ricerca.vault import FINE_SVILUPPO, controlla_serie

QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = Q.DATI; D = DATI / "p184"
NOT = ["stanotte", "distanza", "ora_solita", "usciti", "da_ultimi", "altro_8k", "emissione", "notti_prima"]
NEUTRO = dict(stanotte=0, distanza=15, ora_solita=0, usciti=0, da_ultimi=120, altro_8k=0, emissione=0, notti_prima=0)
SG = ["sett_media", "sett_scarto", "gem_media", "gem_scarto"]; VS = ["corto_q", "corto_d"]; VERA = ["stanotte_v", "distanza_v"]
COLONNE = {"V2": T.F, "C": T.F + ["legata"], "V0": T.F + NOT, "V1": T.F + SG, "V2bis": T.F + NOT + SG + VS, "D": T.F + VERA + NOT[2:]}
ANNI = range(2018, 2025)


# ------------------------------------------------------------------ colonne nuove
def legame(Z):
    """Società dell'ultimo modulo 3/4/5 con quel simbolo depositato prima di g, non più vecchio di 540 giorni."""
    m = moduli(); m = m.groupby(["sim", "data", "cik"]).size().rename("n").reset_index().sort_values(["sim", "data", "n", "cik"], ascending=[True, True, False, True]).drop_duplicates(["sim", "data"])
    z = pd.DataFrame({"g": Z.g.to_numpy().astype("datetime64[ns]"), "sim": Z.sim.str.split("~").str[0].map(simbolo).to_numpy(), "i": np.arange(len(Z))}).sort_values("g", kind="stable")
    m["data"] = m.data.astype("datetime64[ns]"); r = pd.merge_asof(z, m.sort_values("data"), left_on="g", right_on="data", by="sim", allow_exact_matches=False, tolerance=pd.Timedelta(days=540))
    return r.sort_values("i").cik.fillna(-1).to_numpy("int64")


def depositi():
    d = pd.read_parquet(D / "depositi.parquet"); d["t"] = d.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None).astype("datetime64[ns]"); d = d[d.t < FINE_SVILUPPO + pd.Timedelta(days=1)]
    voci = d["items"].str.split(","); k = d.form == "8-K"; d["e"] = k & voci.map(lambda v: "2.02" in v); d["o"] = k & ~d.e; d["m"] = d.form.str.startswith("424B") | (k & voci.map(lambda v: "3.02" in v))
    return d.sort_values(["cik", "t"])


def notizie(Z, cik, cal, notte, nspy):
    """Le 8 colonne (più le due della data vera, solo per la diagnostica). cal: sedute fino al 31/12/2024; notte: giorni x titoli (riga = giorno in cui la notte finisce)."""
    ng = np.timedelta64(1, "D"); H = np.timedelta64(1, "h")
    feste = pd.to_datetime(["2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25"])
    calx = np.array(cal.append(pd.bdate_range("2025-01-01", "2025-12-31").difference(feste)), dtype="datetime64[ns]"); ncal = len(cal)
    exc = notte.sub(nspy, axis=0).reindex(cal); col = {s: i for i, s in enumerate(exc.columns)}; exc = exc.to_numpy("float64")
    gi = np.searchsorted(calx, Z.g.to_numpy().astype("datetime64[ns]"))
    out = {c: np.full(len(Z), v, "float32") for c, v in NEUTRO.items()}; out["stanotte_v"] = out["stanotte"].copy(); out["distanza_v"] = out["distanza"].copy()
    dep = depositi(); dep = {c: (x.t.to_numpy(), x.e.to_numpy(), x.o.to_numpy(), x.m.to_numpy()) for c, x in dep[dep.cik.isin(np.unique(cik))].groupby("cik")}
    gruppi = pd.DataFrame({"cik": cik, "sim": Z.sim.to_numpy(), "i": gi}).groupby(["cik", "sim"], sort=False).indices; ii = gi
    for (c, s), righe in gruppi.items():
        if c < 0 or c not in dep: continue
        t, e, o, m = dep[c]; te, to, tm = t[e], t[o], t[m]; de = te.astype("datetime64[D]"); ora = (te - de) / H
        cls = np.where(ora < 9.5, -1, np.where(ora >= 16, 1, 0))
        tieni = []; ult = None
        for k, x in enumerate(de):
            if ult is None or (x - ult) / ng >= 45: tieni.append(k); ult = x
        tieni = np.array(tieni, int); tdd = te[tieni]
        # notte che contiene il comunicato
        xi = np.searchsorted(calx, de.astype("datetime64[ns]")); sed = (xi < len(calx)) & (calx[np.minimum(xi, len(calx) - 1)] == de.astype("datetime64[ns]")); nn = np.where(sed & (cls >= 0) & ~((cls == 0) & (ora < 9.5)), xi, xi - 1)
        val = np.full(len(te), np.nan); j = col.get(s)
        if j is not None:
            ok = (nn >= 0) & (nn + 1 < ncal) & (de.astype("datetime64[ns]") >= calx[0]); val[ok] = exc[nn[ok] + 1, j]
        fine = nn + 1; visti = {}
        for r in righe:
            i = ii[r]; g = calx[i]; taglio = g + np.timedelta64(930, "m"); p1 = calx[max(i - 1, 0)] + 16 * H; p2 = calx[max(i - 2, 0)] + 16 * H
            k = np.searchsorted(te, taglio, "right"); out["usciti"][r] = k - np.searchsorted(te, p1, "right") > 0
            out["altro_8k"][r] = min(3, np.searchsorted(to, taglio, "right") - np.searchsorted(to, p1, "right"))
            out["emissione"][r] = np.searchsorted(tm, taglio, "right") - np.searchsorted(tm, p2, "right") > 0
            da = int((g.astype("datetime64[D]") - de[k - 1]) / ng) if k else 10**6; out["da_ultimi"][r] = min(da, 120)
            n4 = np.searchsorted(tdd, taglio, "right"); os_ = 0
            if n4 >= 4:
                u = cls[tieni[n4 - 4:n4]]; os_ = 1 if (u == 1).sum() >= 3 else (-1 if (u == -1).sum() >= 3 else 0)
            out["ora_solita"][r] = os_
            def arriva(data, o_):
                jj = np.searchsorted(calx, data.astype("datetime64[ns]")); notti = {1: (jj,), -1: (jj - 1,), 0: (jj - 1, jj)}[o_]
                return min(max(jj - i, -15), 15), float(any(abs(i - q) <= 1 for q in notti))
            if n4 >= 4 and da > 45:
                out["distanza"][r], out["stanotte"][r] = arriva(de[tieni[n4 - 4]] + np.timedelta64(364, "D"), os_)
            if k < len(te):
                out["distanza_v"][r], out["stanotte_v"][r] = arriva(de[k], int(cls[k]))
            if k:
                v = val[:k][fine[:k] <= i][-8:]; v = v[~np.isnan(v)]
                if len(v) >= 4: out["notti_prima"][r] = v.mean()
    return out


def settore(Z, cik, oggi):
    s = pd.read_csv(D / "settori.csv", dtype=str, keep_default_na=False); s = {int(c): v.zfill(4)[:2] for c, v in zip(s.cik, s.sic) if v}
    z = pd.DataFrame({"g": Z.g.to_numpy(), "s": pd.Series(cik).map(s).to_numpy(), "o": oggi}); gr = z.groupby(["g", "s"]).o; tot = gr.transform("sum").to_numpy(); n = gr.transform("count").to_numpy(); v = ~np.isnan(oggi)
    na = n - v; media = (tot - np.where(v, oggi, 0)) / np.where(na > 0, na, 1); ok = z.s.notna().to_numpy() & (np.nan_to_num(na) >= 5)
    return np.where(ok, media, 0).astype("float32"), np.where(ok & v, oggi - media, 0).astype("float32")


def gemelli(Z, oggi, chiusure, cal):
    R = chiusure.reindex(cal).pct_change(fill_method=None); col = {s: i for i, s in enumerate(R.columns)}; R = R.to_numpy("float32"); gm = np.zeros(len(Z), "float32"); gs = np.zeros(len(Z), "float32"); j = Z.sim.map(col).fillna(-1).to_numpy(int); pos = {g: i for i, g in enumerate(cal)}
    for g, righe in Z.groupby("g", sort=False).indices.items():
        i = pos[g]
        if i < 201: continue
        righe = righe[j[righe] >= 0]; W = R[max(i - 252, 0):i][:, j[righe]]; W = np.where(np.isfinite(W), W, np.nan); ok = (~np.isnan(W)).sum(0) >= 200; righe, W = righe[ok], W[:, ok]
        if len(righe) < 11: continue
        W = W - np.nanmean(W, 0); W = np.nan_to_num(W); nor = np.sqrt((W * W).sum(0)); W /= np.where(nor > 0, nor, 1); Cm = W.T @ W; np.fill_diagonal(Cm, -np.inf)
        top = np.argpartition(-Cm, 10, axis=1)[:, :10]; o = oggi[righe]; og = o[top]; nv = (~np.isnan(og)).sum(1); media = np.nansum(og, 1) / np.maximum(nv, 1); v = (nv > 0) & ~np.isnan(o)
        gm[righe] = np.where(v, media, 0); gs[righe] = np.where(v, o - media, 0)
    return gm, gs


def scoperto(Z, cal):
    q = pd.concat([pd.read_parquet(f).assign(g=pd.Timestamp(Path(f).stem)) for f in sorted(glob.glob(str(D / "finra" / "*.parquet")))]); q = q.drop_duplicates(["g", "sim"]).pivot(index="g", columns="sim", values="q").reindex(cal).astype("float32")
    u = q.shift(1); m = q.shift(2).rolling(20, min_periods=10).mean(); base = Z.sim.str.split("~").str[0].map(simbolo)
    gi = cal.get_indexer(Z.g); sj = q.columns.get_indexer(base); ok = sj >= 0
    out = []
    for M in (u, u - m):
        v = np.zeros(len(Z), "float32"); v[ok] = np.nan_to_num(M.to_numpy()[gi[ok], sj[ok]]); out.append(v)
    return out


def aggiungi(Z, ap, chiusure, notte, cal, nspy):
    """Tutte le colonne nuove per una tavola con g, sim, P1; ap: asta d'apertura giorni x titoli."""
    Z = Z.reset_index(drop=True); a = ap.reindex(index=cal).stack(); oggi = (Z.P1.to_numpy() / a.reindex(pd.MultiIndex.from_frame(Z[["g", "sim"]])).to_numpy() - 1)
    oggi = np.where(np.isfinite(oggi), oggi, np.nan); cik = legame(Z); Z["legata"] = (cik >= 0).astype("float32"); print("legame", round(float(Z.legata.mean()), 3), "oggi noto", round(float(np.mean(~np.isnan(oggi))), 4), flush=True)
    for k, v in notizie(Z, cik, cal, notte, nspy).items(): Z[k] = v
    print("notizie fatte", flush=True)
    Z["sett_media"], Z["sett_scarto"] = settore(Z, cik, oggi); Z["gem_media"], Z["gem_scarto"] = gemelli(Z, oggi, chiusure, cal); print("gemelli fatti", flush=True)
    Z["corto_q"], Z["corto_d"] = scoperto(Z, cal); return Z


def spy_barre():
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize(); return spy


def tavola_partenza():
    """Le stesse righe di insieme.leggi (500 poi 501-1.500), con P1 e le colonne nuove."""
    pezzi = []
    for gr, f in enumerate(("p176_500_sviluppo", "p176_sviluppo")): pezzi.append(pd.read_parquet(DATI / f"{f}.parquet", columns=I.COL + ["P1"]).assign(gr=gr))
    Z = pd.concat(pezzi, ignore_index=True); spy = spy_barre(); cal = spy.index
    from stock.ricerca.prova_006 import prova as p6
    P5 = p6.carica()[0]; u = gruppo("sviluppo"); P15, _ = barre("sviluppo", u)
    G5 = aste.leggi_grezze(("grezze1500",)); A5 = aste.pannelli(P5, ("aste500",), grezze=G5); A15 = aste.pannelli(P15, ("aste1500", "aste500"), grezze=G5)
    unisci = lambda a, b: a.reindex(cal).combine_first(b.reindex(cal))
    chiusure = unisci(P5["Close"], P15["Close"]); notte = unisci(A5["notte"], A15["notte"]); ap = unisci(A5["ap"], A15["ap"])
    nspy = spy["Open"] / spy["Close"].shift(1) - 1
    Z = aggiungi(Z, ap, chiusure, notte, cal, nspy); Z.to_parquet(D / "tav_partenza.parquet"); print(Z.shape, Z.g.min().date(), Z.g.max().date())


def tavola_completo():
    """Copia della logica di prova_176/completo_conto.py, tenendo le colonne d'ingresso."""
    u = pd.read_csv(ELENCO, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False); S = set(u.simbolo); b = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "v_a"]); b = b[b.col.isin(S)]
    v = pd.concat([pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close", "Volume"], dtype={"simbolo": str}, keep_default_na=False) for f in sorted(glob.glob(str(DATI / "p167" / "all_*.csv.gz")))]); v = v[v.simbolo.isin(S)]; v["ora"] = pd.to_datetime(v.ora.astype(str).str[:10]); n = b.rename(columns={"col": "simbolo", "data": "ora", "o_a": "Open", "c_a": "Close", "v_a": "Volume"}); d = pd.concat([v, n[["simbolo", "ora", "Open", "Close", "Volume"]]]).drop_duplicates(["ora", "simbolo"])
    spy = spy_barre(); K = spy.index; P = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1) for c in ("Open", "Close", "Volume")}; col = P["Close"].columns; ix = dict(index=K, columns=col); del d, v
    G = aste.leggi_grezze(("grezze1500",)).reindex(**ix).combine_first(b.pivot(index="data", columns="col", values="c_r").reindex(**ix)); orig = aste.leggi; na = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CD / "aste_*.parquet"))]).drop_duplicates(["sim", "g"])
    del b, n
    aste.leggi = lambda cart: {k: x.reindex(index=x.index.union(K)).combine_first(na.pivot(index="g", columns="sim", values=k)) for k, x in orig(cart).items()}
    try: A = aste.pannelli(P, ("aste1500", "aste500"), grezze=G)
    finally: aste.leggi = orig
    P1 = Q.leggi1545().reindex(**ix).combine_first(finestre("ore1545_1500", {"p": (40, 44, 2)})["p"].reindex(**ix)).combine_first(nuove("p1", {"p": (40, 44, 2)})["p"].reindex(**ix)); cq = {15: (28, 29, 1), 30: (13, 14, 1)}; q0, q1, q2 = finestre("quarti", cq), finestre("quarti_1500", cq), nuove("q", cq); q = {k: q0[k].reindex(**ix).combine_first(q1[k].reindex(**ix)).combine_first(q2[k].reindex(**ix)) for k in cq}; me = K.to_period("M").to_timestamp(); L = []
    for gr in (500, 1500):
        ins = pd.DataFrame(False, **ix)
        for m, y in u[u.gruppo == gr].groupby("mese"): ins.loc[me == m, [s for s in y.simbolo if s in col]] = True
        el = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna(); Z, _ = M0.pannello(P, spy, el, P1, A); Z = Z[Z.g >= "2018-01-01"].reset_index(drop=True); mi = pd.MultiIndex.from_frame(Z[["g", "sim"]]); pr = lambda D_: D_.stack().reindex(mi).to_numpy(); p = lambda x: x.groupby(Z.g).rank(pct=True) - .5; Z["giu"] = pr(P1 / (A["ch"].shift(1) / A["k"]) - 1); Z["giu_r"] = p(Z.giu); Z["prezzo"] = p(Z.P1)
        for k in (15, 30): Z[f"q{k}"] = p(pd.Series(-(Z.P1.to_numpy() / pr(q[k]) - 1), index=Z.index)).fillna(0)
        Z["yb"] = pr(A["notte_barre"].shift(-1)); V2 = np.zeros(len(Z))
        for a in ANNI:
            r = (Z.g.dt.year == a).to_numpy(); V2[r] = sum(m.predict(Z.loc[r, T.F].to_numpy("float32")) for m in joblib().load(DATI / "p176" / f"v2_{a}.joblib")) / 5
        for k in T.F: Z[k] = Z[k].astype("float32")
        L.append(Z[["g", "sim", "y", "yb", "nspy", "giorni", "giu", "ch", "P1"] + T.F].assign(V2=V2)); print(gr, len(Z), round(len(Z) / Z.g.nunique()), flush=True)
    Z = pd.concat(L, ignore_index=True); Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0
    V = pd.read_parquet(DATI / "p176d" / "tavola.parquet")
    uguali = len(V) == len(Z) and bool((V.g.to_numpy() == Z.g.to_numpy()).all() and (V.sim.to_numpy() == Z.sim.to_numpy()).all())
    print("tavola completa: righe", len(Z), "salvata", len(V), "stesse righe", uguali, flush=True); assert uguali
    for k in ("V2", "y", "yb", "giu", "ch", "P1"):
        dif = np.nanmax(np.abs(Z[k].to_numpy() - V[k].to_numpy())); buchi = int((Z[k].isna().to_numpy() != V[k].isna().to_numpy()).sum()); print("  differenza massima", k, dif, "buchi diversi", buchi); assert dif < 1e-6 and buchi == 0
    del V
    Z = aggiungi(Z, A["ap"], P["Close"], A["notte"], K, spy["Open"] / spy["Close"].shift(1) - 1); Z.to_parquet(D / "tav_completo.parquet"); print(Z.shape)


def joblib():
    import joblib as j
    return j


# ------------------------------------------------------------------ modelli
def un_modello(v, a):
    """Come insieme.anni, con le colonne della versione v; previsioni sulle due tavole. v = V2..D, oppure «<nome>s1» (solo il seme 1) e «R01»..«R20» (rimescolati)."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    f = D / f"pred_{v}_{a}.parquet"
    if f.exists(): return v, a, "c'era"
    rim = v.startswith("R"); base = "V0" if rim else v.replace("s1", ""); semi = [1] if rim or v.endswith("s1") else range(1, 6); cols = COLONNE[base]
    leggi = sorted(set(["g", "sim", "y", "nspy"] + cols))
    B = pd.read_parquet(D / "tav_partenza.parquet", columns=leggi); Cz = pd.read_parquet(D / "tav_completo.parquet", columns=["g", "sim"] + cols)
    if rim:
        rng = np.random.default_rng(1000 + int(v[1:]))
        for Z in (B, Cz):
            gg = Z.g.to_numpy(); ordine = np.lexsort((rng.random(len(Z)), gg)); fermo = np.argsort(gg, kind="stable"); X = Z[NOT].to_numpy("float32"); Y = X.copy(); Y[fermo] = X[ordine]; Z[NOT] = Y
    y = B.g.dt.year; gt = np.sort(B.g[y < a].unique()); r = (y < a) & (B.g <= gt[-6]) & B.y.notna(); t = (B.y[r] - B.nspy[r]).clip(-.05, .05).to_numpy("float32"); X = B.loc[r, cols].to_numpy("float32")
    te = B[y == a]; tc = Cz[Cz.g.dt.year == a]; del B, Cz
    Xp = te[cols].to_numpy("float32"); Xc = tc[cols].to_numpy("float32"); pp = 0; pc = 0; L = []
    for s in semi:
        m = HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t); pp = pp + m.predict(Xp); pc = pc + m.predict(Xc); L.append(m)
    if v in ("V0", "V1", "V2bis"): joblib().dump(L, D / f"m_{v}_{a}.joblib", compress=3)
    pd.concat([pd.DataFrame({"tav": 0, "g": te.g, "sim": te.sim, "p": pp / len(semi)}), pd.DataFrame({"tav": 1, "g": tc.g, "sim": tc.sim, "p": pc / len(semi)})], ignore_index=True).to_parquet(f)
    return v, a, len(X)


def modelli(vv, processi="3"):
    lavori = [(v, a) for v in vv.split(",") for a in ANNI]
    with ProcessPoolExecutor(int(processi), max_tasks_per_child=1) as ex:
        for x in as_completed([ex.submit(un_modello, v, a) for v, a in lavori]): print(*x.result(), flush=True)


def previsioni(v, tav):
    return pd.concat([pd.read_parquet(D / f"pred_{v}_{a}.parquet").query("tav == @tav") for a in ANNI], ignore_index=True)


# ------------------------------------------------------------------ conto e lettura
BASE_C = ["g", "sim", "y", "yb", "nspy", "giorni", "giu", "ch", "P1"]


def serie_completo(Z, p, e):
    z = prudente(Z.assign(V2=p)); return conto_azioni(z, 1e4, 1, 25, e)


def serie_partenza(Z, p, e):
    f = Q.posizioni(Z, pd.Series(p, index=Z.index), 25); return Q.rend(f, 25, extra=e), f


def annuo(x): return 100 * ((1 + x).prod() ** (252 / len(x)) - 1)


def differenze(x, b):
    """Punti l'anno in più: composto e media per 252; anni con il composto dell'anno sopra."""
    an = lambda s: s.groupby(s.index.year).apply(lambda v: (1 + v).prod() - 1); d = an(x) - an(b); s = x.index.year != 2020
    return dict(punti_composto=annuo(x) - annuo(b), punti_media=25200 * (x - b).mean(), anni_sopra=int((d > 0).sum()), senza2020_composto=annuo(x[s]) - annuo(b[s]), senza2020_media=25200 * (x - b)[s].mean())


def t_robusto(d):
    n = max(3, int(round(len(d) * E.rapporto_robusto(d, 20)))); return E.sharpe(d) * (n / 252) ** .5


def discesa(x): return 100 * E.misure(x)["discesa_max"]


def leggi_tavole():
    Zp = pd.read_parquet(D / "tav_partenza.parquet", columns=["g", "sim", "y", "nspy", "giorni", "giu", "legata", "stanotte", "gr"]); Zp = Zp[Zp.g.dt.year >= 2018].reset_index(drop=True); Zp.loc[Zp.sim.isin(I.vietati()), "giu"] = -1.0
    Zc = pd.read_parquet(D / "tav_completo.parquet", columns=BASE_C + ["legata", "stanotte"]); return Zp, Zc


def allinea(Z, v, tav):
    p = previsioni(v, tav).set_index(["g", "sim"]).p; r = p.reindex(pd.MultiIndex.from_frame(Z[["g", "sim"]])).to_numpy(); assert not np.isnan(r).any(); return r


def conto():
    pd.set_option("display.width", 250, "display.max_columns", 40); Zp, Zc = leggi_tavole(); vers = ["V2", "C", "V0", "V1", "V2bis", "D"]
    spy = pd.read_parquet(DATI / "p172_sviluppo.parquet", columns=["g", "spy_cc"]).drop_duplicates("g").set_index("g").spy_cc; giorni = np.sort(Zc.g.unique()); spy = spy.reindex(giorni).dropna(); con = contanti_giornalieri(pd.DatetimeIndex(giorni))
    S, R, PP = {}, [], {}
    for e, ee in ((0, "0"), (1e-4, "0,01%"), (2e-4, "0,02%")):
        for v in vers:
            x, inv = serie_completo(Zc, allinea(Zc, v, 1), e); S[("completo", ee, v)] = x
            xp, _ = serie_partenza(Zp, allinea(Zp, v, 0), e); S[("partenza", ee, v)] = xp
        S[("completo", ee, "SPY")] = spy; S[("partenza", ee, "SPY")] = spy - con.reindex(spy.index)
    for k, x in S.items():
        controlla_serie(x, prova=184); tot = x if k[0] == "completo" else x + con.reindex(x.index); oc = tot - con.reindex(x.index); r = dict(conto=k[0], spese=k[1], versione=k[2], annuo=annuo(tot), sharpe_oltre_contanti=E.sharpe(oc), discesa=discesa(tot), giorni=len(x), giorni_buoni=100 * (tot > 0).mean())
        for a, g in tot.groupby(tot.index.year): r[str(a)] = 100 * ((1 + g).prod() - 1)
        if k[2] != "SPY": r |= differenze(tot, S[(k[0], k[1], "V2")] + (0 if k[0] == "completo" else con.reindex(x.index)))
        R.append(r)
    R = pd.DataFrame(R); R.to_csv(RIS / "versioni.csv", index=False, float_format="%.3f")
    pd.DataFrame({"|".join(k): x for k, x in S.items()}).to_csv(RIS / "serie.csv.gz", float_format="%.7f")
    # controllo di riproduzione della 176
    a = pd.read_csv(QUI.parent / "prova_176" / "risultati" / "serie_v2_sviluppo.csv", index_col=0, parse_dates=True)["principale, +1 pb per lato"]
    b = pd.read_csv(QUI.parent / "prova_176" / "risultati" / "serie_conto_finale.csv.gz", parse_dates=[2]); b.columns = ["et", "caso", "g", "r"]; b = b[(b.et == "sviluppo") & (b.caso == "10 mila $, leva 1, +1 pb per lato")].set_index("g").r
    rip = {"partenza": float((S[("partenza", "0,01%", "V2")] - a).abs().max()), "completo": float((S[("completo", "0,01%", "V2")] - b).abs().max())}
    # lettura
    L = []; sh = {t: {v: E.sharpe((S[(t, "0,01%", v)] - con) if t == "completo" else S[(t, "0,01%", v)]) for v in vers} for t in ("completo", "partenza")}
    for t in ("completo", "partenza"):
        tot = {v: S[(t, "0,01%", v)] + (0 if t == "completo" else con) for v in vers}; b2 = tot["V2"]
        d = {v: tot[v] - b2 for v in ("V0", "V1", "V2bis")}; shd = [E.sharpe(d[v]) for v in d]
        for v in ("V0", "V1", "V2bis"):
            ed = E.esame(d[v], sharpe_versioni=shd, n_versioni=3); ev = E.esame(tot[v], confronto=b2, contanti=con, sharpe_versioni=[sh[t][k] for k in d], n_versioni=3); es = E.esame(tot[v], confronto=spy, contanti=con, sharpe_versioni=[sh[t][k] for k in d], n_versioni=3)
            df = differenze(tot[v], b2)
            r = dict(conto=t, versione=v, annuo=annuo(tot[v]), annuo_spy=annuo(spy), discesa=discesa(tot[v]), discesa_spy=discesa(spy), discesa_v2=discesa(b2), **df, t_differenza=t_robusto(d[v]),
                     prob_differenza_con_sconto=ed["esame"]["sconto"]["probabilita"], prob_battere_v2=ev["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_battere_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"],
                     esame_contro_v2="; ".join(ev["esame"]["motivi"]) or "nessun motivo", esame_contro_spy="; ".join(es["esame"]["motivi"]) or "nessun motivo", t_robusto=es["in_vigore"]["t_robusto"], prob_con_sconto=es["esame"]["sconto"]["probabilita"], passa_esame_e_spy=es["esame"]["passa_esame_e_confronto"], passa_esame_e_v2=ev["esame"]["passa_esame_e_confronto"])
            r["c1"] = bool(r["annuo"] > r["annuo_spy"] and r["discesa"] >= r["discesa_spy"] - 1e-9)
            r["c2"] = bool(min(df["punti_composto"], df["punti_media"]) >= 2 and df["anni_sopra"] >= 5)
            r["c3"] = bool(r["t_differenza"] >= 2); r["c4"] = bool(min(r["prob_differenza_con_sconto"], r["prob_battere_v2"]) >= .8)
            r["c5"] = bool(r["discesa"] >= r["discesa_v2"] - 1 - 1e-9); r["c6"] = bool(df["senza2020_composto"] > 0 and df["senza2020_media"] > 0)
            L.append(r)
        L.append(dict(conto=t, versione="C", annuo=annuo(tot["C"]), discesa=discesa(tot["C"]), **differenze(tot["C"], b2), t_differenza=t_robusto(tot["C"] - b2)))
    L = pd.DataFrame(L); L.to_csv(RIS / "lettura.csv", index=False, float_format="%.4f")
    # risultati attesi stanotte, copertura
    St = []
    for t, Z, tav in (("completo", Zc, 1), ("partenza", Zp, 0)):
        for v in ("V2", "V0"):
            p = allinea(Z, v, tav)
            if t == "completo": z = prudente(Z.assign(V2=p)); zz = z[z.P1 * 1.01 <= 1e4 / 50]; f = Q.posizioni(zz, zz.V2, 25); f["peso"] = np.floor(200 / (f.P1 * 1.01)) * f.ch / 1e4
            else: f = Q.posizioni(Z, pd.Series(p, index=Z.index), 25); f["peso"] = 1 / 50
            f["r"] = f.lato * f.y.fillna(0); f["c"] = f.peso * f.r; x = S[(t, "0,01%", v)]; peg = x.nsmallest(10).index; w = f[f.g.isin(peg)]
            for lato, nome in ((1, "comprati"), (-1, "venduti")):
                for s in (0, 1):
                    q = f[(f.lato == lato) & (f.stanotte == s)]; St.append(dict(conto=t, versione=v, lato=nome, stanotte=s, quota_posizioni=100 * len(q) / (f.lato == lato).sum(), pb_lordi=1e4 * q.r.mean()))
            St.append(dict(conto=t, versione=v, lato="10 notti peggiori", stanotte=1, quota_posizioni=100 * w.stanotte.mean(), perdita_quota=100 * w[w.stanotte == 1].c.sum() / w.c.sum()))
    pd.DataFrame(St).to_csv(RIS / "stanotte.csv", index=False, float_format="%.3f")
    cop = pd.DataFrame({"partenza_500": Zp[Zp.gr == 0].groupby(Zp.g.dt.year).legata.mean(), "partenza_501_1500": Zp[Zp.gr == 1].groupby(Zp.g.dt.year).legata.mean(), "completo": Zc.groupby(Zc.g.dt.year).legata.mean(), "completo_stanotte": Zc.groupby(Zc.g.dt.year).stanotte.mean()}) * 100
    cop.to_csv(RIS / "copertura.csv", float_format="%.2f")
    print("riproduzione V2 (differenza massima sul conto)", rip); print(L[["conto", "versione", "annuo", "discesa", "punti_composto", "punti_media", "anni_sopra", "t_differenza", "prob_differenza_con_sconto", "prob_battere_v2", "c1", "c2", "c3", "c4", "c5", "c6"]].round(2).to_string(index=False))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "tavole": [{"partenza": tavola_partenza, "completo": tavola_completo}[x]() for x in a[1:]]
    else: {"modelli": modelli, "conto": conto}[a[0]](*a[1:])
