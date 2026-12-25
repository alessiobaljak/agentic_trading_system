"""Prova 187 bis, calcolo (REGOLE_BIS.md, AMBIGUITA_BIS.md). Modello, conto e lettura della 184 importati senza modificarli. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_187.bis_prova tavole | modelli V2,V0,S [processi] | controllo_v2 | mensili | lettura"""
import glob, json, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np, pandas as pd
from stock.ricerca import aste, dati_comuni as dc
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_184 import prova as P
from stock.ricerca.prova_187 import gemelli as G, bis_gemelli as B
from stock.ricerca.vault import controlla_serie

RIS = B.RIS; D = G.D / "bis"; F = G.D                                    # D: tavole e previsioni; F: liste dei gemelli
P184D = G.DATI / "p184"
GEM = ["gm_oggi", "gm_scarto", "gm_r21", "gm_som"]; SET = ["st_oggi", "st_scarto", "st_r21", "st_som"]
ANNI = range(2018, 2025); MIN_DATO = 5


# ------------------------------------------------------------------ prezzi
def prezzi_partenza():
    from stock.ricerca.prova_006 import prova as p6
    from stock.ricerca.prova_176.prova import barre, gruppo
    cal = P.spy_barre().index; P5 = p6.carica()[0]; P15, _ = barre("sviluppo", gruppo("sviluppo")); G5 = aste.leggi_grezze(("grezze1500",))
    A5 = aste.pannelli(P5, ("aste500",), grezze=G5); A15 = aste.pannelli(P15, ("aste1500", "aste500"), grezze=G5)
    unisci = lambda a, b: a.reindex(cal).combine_first(b.reindex(cal))
    return dict(cal=cal, chiusure=unisci(P5["Close"], P15["Close"]), ap=unisci(A5["ap"], A15["ap"]), notte=unisci(A5["notte"], A15["notte"]), giorno=unisci(A5["giorno"], A15["giorno"]), grezze=G5)


def prezzi_completo():
    """Come la parte dei prezzi di prova_184.prova.tavola_completo (copiata)."""
    from stock.ricerca.prova_176.completo_sviluppo import C as CD, E as ELENCO
    u = pd.read_csv(ELENCO, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False); S = set(u.simbolo); b = pd.read_parquet(G.DATI / "p176d_barre.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "v_a"]); b = b[b.col.isin(S)]
    v = pd.concat([pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close", "Volume"], dtype={"simbolo": str}, keep_default_na=False) for f in sorted(glob.glob(str(G.DATI / "p167" / "all_*.csv.gz")))]); v = v[v.simbolo.isin(S)]; v["ora"] = pd.to_datetime(v.ora.astype(str).str[:10])
    n = b.rename(columns={"col": "simbolo", "data": "ora", "o_a": "Open", "c_a": "Close", "v_a": "Volume"}); d = pd.concat([v, n[["simbolo", "ora", "Open", "Close", "Volume"]]]).drop_duplicates(["ora", "simbolo"])
    K = P.spy_barre().index; PX = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1) for c in ("Open", "Close", "Volume")}; ix = dict(index=K, columns=PX["Close"].columns); del d, v
    Gz = aste.leggi_grezze(("grezze1500",)).reindex(**ix).combine_first(b.pivot(index="data", columns="col", values="c_r").reindex(**ix)); orig = aste.leggi; na = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CD / "aste_*.parquet"))]).drop_duplicates(["sim", "g"])
    del b, n
    aste.leggi = lambda cart: {k: x.reindex(index=x.index.union(K)).combine_first(na.pivot(index="g", columns="sim", values=k)) for k, x in orig(cart).items()}
    try: A = aste.pannelli(PX, ("aste1500", "aste500"), grezze=Gz)
    finally: aste.leggi = orig
    return dict(cal=K, chiusure=PX["Close"], ap=A["ap"])


# ------------------------------------------------------------------ colonne dei gemelli
def somiglianza_settore():
    """Per (lista, società): media dei coseni di testo con le società dello stesso settore che hanno testo (AMBIGUITA_BIS punto 10)."""
    sett = G.settori(); cal = G.calendario(); fine = pd.Series(cal, index=cal.to_period("M")).groupby(level=0).max()
    TUTTI = B.documenti(); Tt = TUTTI[TUTTI.n > 0].reset_index(drop=True); X = G.matrice(Tt); t = Tt.t.to_numpy()
    for uni in ("partenza", "completo"):
        U = pd.read_parquet(F / f"bis_universo_{uni}.parquet"); R = []
        for ms, u in U.groupby("m"):
            m = pd.Period(ms); taglio = fine[m] + pd.Timedelta(minutes=930); k = int(np.searchsorted(t, taglio.as_unit("ns").to_datetime64(), "right")); filtro = np.flatnonzero(t[:k] > (taglio - pd.Timedelta(days=365)).as_unit("ns").to_datetime64()); ciks = np.unique(u.cik[u.cik >= 0])
            tutti = TUTTI[(TUTTI.t <= taglio) & TUTTI.cik.isin(ciks)].drop_duplicates("cik", keep="last"); tutti = tutti[(fine[m] - tutti.t.dt.normalize()).dt.days <= 455]; v = Tt.iloc[:k]; ult = v[v.acc.isin(set(tutti.acc))].sort_values("cik"); c = ult.cik.to_numpy()
            if len(c) < 100 or len(filtro) < 100: continue
            V, pieno = G.vettori(X, filtro, ult.index.to_numpy()); c = c[pieno]; V = V[np.flatnonzero(pieno)]; C = (V @ V.T).toarray(); s = np.array([sett.get(int(x), "") for x in c]); M = (s[:, None] == s[None, :]) & (s != ""); np.fill_diagonal(M, False); n = M.sum(1)
            R.append(pd.DataFrame({"mese": ms, "cik": c, "som": np.where(n > 0, (C * M).sum(1) / np.maximum(n, 1), 0)}))
        pd.concat(R, ignore_index=True).to_parquet(D / f"som_settore_{uni}.parquet")


def adiacenza(uni, mese, ciks, tipo, sett):
    """Matrice (società della lista x società della lista) 1 dove la seconda è gemella della prima; somiglianza media di ognuna. ciks = società della lista, ordinate."""
    pos = {c: i for i, c in enumerate(ciks)}; A = np.zeros((len(ciks), len(ciks)), "float32"); som = np.zeros(len(ciks)); ha = np.zeros(len(ciks), bool)
    if tipo == "testo":
        e = LISTE[uni].get(mese)
        if e is None: return A, som, ha
        i = e.cik.map(pos).to_numpy(); j = e.gemello.map(pos).to_numpy(); A[i, j] = 1; ha[i] = True; s = e.groupby("cik").coseno.mean(); som[[pos[c] for c in s.index]] = s.to_numpy()
    else:
        s = np.array([sett.get(int(c), "") for c in ciks]); A = ((s[:, None] == s[None, :]) & (s != "")[:, None]).astype("float32"); np.fill_diagonal(A, 0); ha = s != ""
        q = SOM.get(uni, {}).get(mese)
        if q is not None:
            for c, v in q.items():
                if c in pos: som[pos[c]] = v
    return A, som, ha


LISTE, SOM = {}, {}


def carica_liste(uni):
    LISTE[uni] = dict(tuple(pd.read_parquet(F / f"bis_gemelli_{uni}.parquet").groupby("mese")))
    f = D / f"som_settore_{uni}.parquet"
    if f.exists(): SOM[uni] = {m: dict(zip(x.cik, x.som)) for m, x in pd.read_parquet(f).groupby("mese")}


def media_gemelli(V, A):
    """V: valori (righe = giorni, colonne = società, NaN = manca); A: adiacenza. Ritorna media e numero dei gemelli col dato."""
    ok = np.isfinite(V).astype("float32"); n = ok @ A.T; s = np.where(np.isfinite(V), V, 0).astype("float32") @ A.T
    return s / np.maximum(n, 1), n


def colonne(Z, cik, oggi, uni, U, px, tipo, sett):
    """Le 4 colonne per le righe di Z (g, sim). oggi: movimento del titolo (NaN se manca). U: universo delle liste (m, simbolo, cik)."""
    cal = px["cal"]; C = px["chiusure"].reindex(cal); col = {s: i for i, s in enumerate(C.columns)}; Cv = C.to_numpy("float64")
    R21 = np.full(Cv.shape, np.nan); R21[22:] = Cv[21:-1] / Cv[:-22] - 1                     # in g: chiusura g-1 / chiusura g-22 - 1
    out = np.zeros((len(Z), 4), "float32"); gi = cal.get_indexer(Z.g); meseg = (Z.g.dt.to_period("M") - 1).astype(str).to_numpy()
    gruppi = pd.Series(np.arange(len(Z))).groupby(meseg).indices
    for mese, righe in gruppi.items():
        u = U[(U.m == mese) & (U.cik >= 0)]
        if not len(u): continue
        ciks = np.unique(u.cik.to_numpy()); pos = {c: i for i, c in enumerate(ciks)}; A, som, ha = adiacenza(uni, mese, ciks, tipo, sett)
        if not ha.any(): continue
        k = np.array([pos.get(c, -1) for c in cik[righe]]); giorni, gr = np.unique(gi[righe], return_inverse=True)
        # movimento di oggi per società: media delle sue righe di quel giorno (anche le società senza lista propria)
        V = np.full((len(giorni), len(ciks)), np.nan); x = pd.DataFrame({"d": gr, "c": k, "o": oggi[righe]}); x = x[(x.c >= 0)].dropna().groupby(["d", "c"]).o.mean()
        V[x.index.get_level_values(0), x.index.get_level_values(1)] = x.to_numpy()
        # 21 sedute: media dei simboli della società nell'universo della lista
        su = u[u.simbolo.isin(col)]; W = pd.DataFrame(R21[np.ix_(giorni, su.simbolo.map(col).to_numpy())]); Rc = W.T.groupby(su.cik.map(pos).to_numpy()).mean().T.reindex(columns=range(len(ciks))).to_numpy()
        mo, no = media_gemelli(V, A); mr, nr = media_gemelli(Rc, A)
        v = (k >= 0); v[v] = ha[k[v]]; i, d, c = righe[v], gr[v], k[v]; s = (no[d, c] >= MIN_DATO) & (nr[d, c] >= MIN_DATO); i, d, c = i[s], d[s], c[s]; o = oggi[i]
        out[i, 0] = mo[d, c]; out[i, 1] = np.where(np.isfinite(o), o - mo[d, c], 0); out[i, 2] = mr[d, c]; out[i, 3] = som[c]
    return out, R21


def tavole():
    D.mkdir(parents=True, exist_ok=True)
    if not (D / "som_settore_completo.parquet").exists(): somiglianza_settore()
    sett = G.settori()
    for nome, col in (("partenza", ["g", "sim", "y", "nspy", "giorni", "giu", "gr", "P1"] + T.F), ("completo", ["g", "sim", "y", "yb", "nspy", "giorni", "giu", "ch", "P1", "V2"] + T.F)):
        Z = pd.read_parquet(P184D / f"tav_{nome}.parquet", columns=list(dict.fromkeys(col))).reset_index(drop=True)
        px = prezzi_partenza() if nome == "partenza" else prezzi_completo(); carica_liste(nome); U = pd.read_parquet(F / f"bis_universo_{nome}.parquet")
        a = px["ap"].reindex(index=px["cal"]).stack(); oggi = Z.P1.to_numpy() / a.reindex(pd.MultiIndex.from_frame(Z[["g", "sim"]])).to_numpy() - 1; oggi = np.where(np.isfinite(oggi), oggi, np.nan); del a
        cik = P.legame(Z)
        for nomi, tipo in ((GEM, "testo"), (SET, "settore")):
            X, R21 = colonne(Z, cik, oggi, nome, U, px, tipo, sett)
            for j, k in enumerate(nomi): Z[k] = X[:, j]
        # per le correlazioni: rendimento del titolo e media del settore (senza il titolo) nell'universo del giorno
        ccol = {s: i for i, s in enumerate(px["chiusure"].columns)}; si = Z.sim.map(ccol).fillna(-1).to_numpy(int); gi = px["cal"].get_indexer(Z.g); r21 = np.where(si >= 0, R21[gi, np.maximum(si, 0)], np.nan)
        s = pd.Series(cik).map(sett).to_numpy(); Z["own_oggi"] = oggi.astype("float32"); Z["own_r21"] = r21.astype("float32")
        for nk, v in (("sm_oggi", oggi), ("sm_r21", r21)):
            x = pd.DataFrame({"g": Z.g.to_numpy(), "s": s, "v": v}); gg = x.groupby(["g", "s"]).v; tot = gg.transform("sum").to_numpy(); n = gg.transform("count").to_numpy() - np.isfinite(v)
            Z[nk] = np.where(n >= MIN_DATO, (tot - np.where(np.isfinite(v), v, 0)) / np.maximum(n, 1), np.nan).astype("float32")
        Z.to_parquet(D / f"tav_{nome}.parquet", compression="zstd"); print(nome, Z.shape, Z.g.min().date(), Z.g.max().date(), {k: round(float((Z[k] != 0).mean()), 3) for k in ("gm_oggi", "gm_r21", "st_oggi", "st_r21")}, flush=True)
        del Z, px


# ------------------------------------------------------------------ modelli (un_modello della 184, puntato su cartella e colonne di qui)
def lavoro(v, a):
    """v = V2, V0, S (settore, misura accanto), V2s1, V0s1, R01..R20 (rimescolati)."""
    P.D = D; P.COLONNE = {"V2": T.F, "V0": T.F + GEM, "S": T.F + SET}; P.NOT = GEM
    f = D / f"pred_{v}_{a}.parquet"
    if f.exists(): return v, a, "c'era"
    r = P.un_modello(v, a)
    x = pd.read_parquet(f)
    if v.startswith("R") or v.endswith("s1"): x = x[x.tav == 1]
    x.assign(p=x.p.astype("float64")).to_parquet(f, compression="zstd", index=False)
    return r


def modelli(vv, processi="2"):
    lavori = [(v, a) for v in vv.split(",") for a in ANNI]
    with ProcessPoolExecutor(int(processi), max_tasks_per_child=1) as ex:
        for x in as_completed([ex.submit(lavoro, v, a) for v, a in lavori]): print(*x.result(), flush=True)


def previsioni(v, tav):
    return pd.concat([pd.read_parquet(D / f"pred_{v}_{a}.parquet").query("tav == @tav") for a in ANNI], ignore_index=True)


def allinea(Z, v, tav):
    p = previsioni(v, tav).set_index(["g", "sim"]).p; r = p.reindex(pd.MultiIndex.from_frame(Z[["g", "sim"]])).to_numpy(); assert not np.isnan(r).any(); return r


def controllo_v2():
    R = []
    s0 = pd.read_parquet(D / "tav_completo.parquet", columns=["g", "sim", "V2"])
    for a in ANNI:
        s = pd.read_parquet(G.DATI / f"p176_v2b_{a}.parquet", columns=["g", "sim", "V2"]); n = pd.read_parquet(D / f"pred_V2_{a}.parquet")
        x = s.merge(n[n.tav == 0], on=["g", "sim"], how="outer"); c = s0[s0.g.dt.year == a].merge(n[n.tav == 1], on=["g", "sim"], how="outer")
        R.append(dict(anno=a, righe_partenza=len(x), differenza_partenza=float((x.V2 - x.p).abs().max()), mancanti=int((x.V2.isna() | x.p.isna()).sum()), righe_completo=len(c), differenza_completo=float((c.V2 - c.p).abs().max()), mancanti_completo=int((c.V2.isna() | c.p.isna()).sum())))
    R = pd.DataFrame(R); R.to_csv(RIS / "controllo_v2.csv", index=False); print(R.to_string(index=False))
    assert (R[["differenza_partenza", "differenza_completo"]] < 1e-6).all().all() and (R[["mancanti", "mancanti_completo"]] == 0).all().all(), "V2 non ritrovata"


# ------------------------------------------------------------------ mensili
N_TITOLI, SPY_C, COMM_100, COMM_ALTRE, COMM_SPY, SEC = 100, .5, .0002, .0005, .0001, .0000206


def simula(cal, pesi, rend, spy_r, costi):
    """pesi: {indice del ribilancio: indici delle colonne scelte}; rend: giorni x titoli (NaN = 0); costi: {indice: costo per lato di ogni titolo}. Capitale 1, ribilancio alla chiusura."""
    primo = min(pesi); v = None; spy = cassa = 0.0; righe = []; eq = 1.0; giro = []
    R = np.nan_to_num(rend)
    for t in range(primo, len(cal)):
        prima = eq
        if t > primo:
            v = v * (1 + R[t]); spy *= 1 + spy_r[t]; eq = v.sum() + spy
        else: v = np.zeros(R.shape[1])
        if t in pesi:
            w = np.zeros(R.shape[1]); w[pesi[t]] = (1 - SPY_C) / N_TITOLI; d = w * eq - v; ds = SPY_C * eq - spy
            c = float((np.abs(d) * costi[t]).sum() + abs(ds) * COMM_SPY + SEC * (np.maximum(-d, 0).sum() + max(-ds, 0)))
            giro.append(float(np.abs(d).sum() / eq)); eq -= c; v = w * eq; spy = SPY_C * eq
        righe.append(eq / prima - 1)
    # il primo acquisto si paga sul primo giorno di rendimento
    r = pd.Series(righe[1:], index=cal[primo + 1:]); r.iloc[0] = (1 + righe[0]) * (1 + r.iloc[0]) - 1
    return r, float(np.mean(giro[1:]))


def mensili():
    px = prezzi_partenza(); cal = px["cal"]; C = px["chiusure"].reindex(cal); col = {s: i for i, s in enumerate(C.columns)}; Cv = C.to_numpy("float64")
    nt = px["notte"].reindex(index=cal, columns=C.columns).to_numpy("float64"); gn = px["giorno"].reindex(index=cal, columns=C.columns).to_numpy("float64"); aste_r = (1 + nt) * (1 + gn) - 1
    Gz = px["grezze"].reindex(index=cal, columns=C.columns).to_numpy("float64"); barre = np.full(Cv.shape, np.nan); barre[1:] = Cv[1:] / Cv[:-1] - 1
    senza = ~np.isfinite(Gz); senza[1:] |= ~np.isfinite(Gz[:-1])                                 # senza prezzo non aggiustato il fattore di frazionamento non si sa: si usa la barra
    rend = np.where(senza | ~np.isfinite(aste_r), barre, aste_r); lontani = int((np.abs(np.nan_to_num(rend - barre)) > .2).sum())
    spy = P.spy_barre(); spy_r = np.nan_to_num(spy.Close.pct_change().reindex(cal).to_numpy())
    sett = G.settori(); carica_liste("partenza"); U = pd.read_parquet(F / "bis_universo_partenza.parquet")
    um = dc.universo_mensile(1500); um = um.assign(m=pd.to_datetime(um.mese).dt.to_period("M").astype(str), posto=um.groupby("mese").cumcount()).set_index(["m", "simbolo"]).posto
    storia = np.cumsum(np.isfinite(Cv), 0); fine = pd.Series(np.arange(len(cal)), index=cal.to_period("M")).groupby(level=0).max()
    NOMI = ["V1", "V2", "V3"]; scelte = {f"{v}{b}": {} for v in NOMI for b in ("", "_base")}; costi = {}; corr = []; conti = []
    def finestra(t, a, b): return Cv[t - a] / Cv[t - b] - 1 if t >= b else np.full(Cv.shape[1], np.nan)
    for m, t in fine.items():
        mese, prima = str(m), str(m - 1); u = U[(U.m == mese)]; up = U[(U.m == prima) & (U.cik >= 0)]
        if not len(u) or not len(up): continue
        u = u[u.simbolo.isin(col)]; j = u.simbolo.map(col).to_numpy(); cik = u.cik.to_numpy()
        buono = (cik >= 0) & (Gz[t - 1, j] >= 5) & (storia[t - 1, j] >= 60) & np.isfinite(Cv[t, j])
        cst = np.full(Cv.shape[1], COMM_ALTRE); cento = um.loc[mese]; cst[[col[s] for s in cento[cento < 100].index if s in col]] = COMM_100; costi[t] = cst
        ciks = np.unique(up.cik.to_numpy()); pos = {c: i for i, c in enumerate(ciks)}; su = up[up.simbolo.isin(col)]; ks = su.simbolo.map(col).to_numpy(); kc = su.cik.map(pos).to_numpy(); k = np.array([pos.get(c, -1) for c in cik])
        fin = {"V1": finestra(t, 1, 22), "V2": finestra(t, 22, 253), "V3": finestra(t, 1, 22)}
        s_own = pd.Series(cik).map(sett).to_numpy()
        for tipo, suff in (("testo", ""), ("settore", "_base")):
            A, _, ha = adiacenza("partenza", prima, ciks, tipo, sett); v_ = (k >= 0); v_[v_] = ha[k[v_]]
            for v in NOMI:
                r = fin[v]; rc = pd.Series(r[ks]).groupby(kc).mean().reindex(range(len(ciks))).to_numpy()[None, :]; med, n = media_gemelli(rc, A)
                sig = np.full(len(u), np.nan); ok = v_.copy(); ok[ok] = n[0, k[ok]] >= MIN_DATO; sig[ok] = med[0, k[ok]]
                if v == "V3": sig = sig - r[j]
                val = buono & np.isfinite(sig)
                if val.sum() >= N_TITOLI:
                    x = pd.DataFrame({"s": sig[val], "sim": u.simbolo.to_numpy()[val], "j": j[val]}).sort_values(["s", "sim"], ascending=[False, True]); scelte[v + suff][t] = x.j.to_numpy()[:N_TITOLI]
                    if not suff:
                        own = r[j]; z = pd.DataFrame({"s": s_own, "v": own}); gg = z.groupby("s").v; n_ = gg.transform("count").to_numpy() - np.isfinite(own); sm = np.where(n_ >= MIN_DATO, (gg.transform("sum").to_numpy() - np.nan_to_num(own)) / np.maximum(n_, 1), np.nan)
                        d = dict(mese=mese, versione=v, proprio=pd.Series(sig[val]).corr(pd.Series(own[val]), method="spearman"), settore=pd.Series(sig[val]).corr(pd.Series(sm[val]), method="spearman"), titoli_col_segnale=int(val.sum()))
                        if v == "V3": d["base_di_settore"] = pd.Series(sig[val]).corr(pd.Series((sm - own)[val]), method="spearman")
                        corr.append(d)
    S = {}
    for v in NOMI:
        primo = min(scelte[v]); assert primo in scelte[v + "_base"]
        for n in (v, v + "_base"):
            sc = {t: x for t, x in scelte[n].items() if t >= primo}; mancano = [t for t in fine.values if t >= primo and t not in sc]; assert not mancano, (n, mancano)
            r, giro = simula(cal, sc, rend, spy_r, costi); controlla_serie(r, prova=187); S[n] = r
            peso = rend[np.arange(min(sc) + 1, len(cal))]; conti.append(dict(versione=n, primo_ribilancio=str(cal[primo].date()), giorni=len(r), scambio_medio_al_mese=giro))
    pd.DataFrame(S).to_csv(RIS / "serie_mensili.csv.gz", float_format="%.8f"); pd.DataFrame(corr).to_csv(RIS / "correlazioni_mensili.csv", index=False, float_format="%.4f"); pd.DataFrame(conti).to_csv(RIS / "mensili_conti.csv", index=False)
    print(pd.DataFrame(conti).to_string(index=False)); print(pd.DataFrame(corr).groupby("versione")[["proprio", "settore", "base_di_settore", "titoli_col_segnale"]].mean().round(3).to_string()); print("rendimenti d'asta lontani oltre 20% dalla barra", lontani)


# ------------------------------------------------------------------ lettura
def serie_notte(Zc, Zp, v):
    out = {}
    for e, ee in ((0, "0"), (1e-4, "0,01%"), (2e-4, "0,02%")):
        out[("completo", ee)] = P.serie_completo(Zc, allinea(Zc, v, 1), e)[0]
        if Zp is not None: out[("partenza", ee)] = P.serie_partenza(Zp, allinea(Zp, v, 0), e)[0]
    return out


def leggi_tavole():
    Zp = pd.read_parquet(D / "tav_partenza.parquet", columns=["g", "sim", "y", "nspy", "giorni", "giu", "gr"]); Zp = Zp[Zp.g.dt.year >= 2018].reset_index(drop=True); Zp.loc[Zp.sim.isin(I.vietati()), "giu"] = -1.0
    return Zp, pd.read_parquet(D / "tav_completo.parquet", columns=P.BASE_C)


def per_anno(x): return {str(a): round(100 * float((1 + v).prod() - 1), 2) for a, v in x.groupby(x.index.year)}


def lettura():
    pd.set_option("display.width", 250, "display.max_columns", 40)
    Zp, Zc = leggi_tavole(); giorni = pd.DatetimeIndex(np.sort(Zc.g.unique())); con = contanti_giornalieri(giorni)
    spy_t = P.spy_barre().Close.pct_change(); spy_n = pd.read_parquet(G.DATI / "p172_sviluppo.parquet", columns=["g", "spy_cc"]).drop_duplicates("g").set_index("g").spy_cc.reindex(giorni).dropna()
    N = {v: serie_notte(Zc, Zp, v) for v in ("V2", "V0", "S")}
    for k in N["V0"]:                                                                      # il conto di partenza è oltre i contanti: si rimettono
        if k[0] == "partenza":
            for v in N: N[v][k] = N[v][k] + con.reindex(N[v][k].index)
    M = pd.read_csv(RIS / "serie_mensili.csv.gz", index_col=0, parse_dates=True)
    for k, x in [(f"{v}|{c}|{e}", s) for v, d in N.items() for (c, e), s in d.items()]: controlla_serie(x, prova=187)
    pd.DataFrame({f"{v}|{c}|{e}": s for v, d in N.items() for (c, e), s in d.items()} | {"SPY": spy_n}).to_csv(RIS / "serie_notte.csv.gz", float_format="%.7f")
    # tabella di tutte le serie
    def riga(nome, x, extra):
        c = contanti_giornalieri(x.index); return dict(serie=nome, **extra, dal=str(x.index[0].date()), giorni=len(x), annuo=P.annuo(x), discesa=P.discesa(x), sharpe_oltre_contanti=E.sharpe(x - c), anni_positivi=sum(v > 0 for v in per_anno(x).values()), anni=x.index.year.nunique(), **per_anno(x))
    T_ = [riga(v, s, dict(conto=c, spese=e)) for v, d in N.items() for (c, e), s in d.items()] + [riga("SPY", spy_n, dict(conto="notte", spese="-"))]
    for v in ("V1", "V2", "V3"):
        x = M[v].dropna()
        T_ += [riga(v, x, dict(conto="mensile", spese="regole")), riga(v + "_base", M[v + "_base"].dropna(), dict(conto="mensile", spese="regole")), riga("SPY", spy_t.reindex(x.index), dict(conto="stessi giorni di " + v, spese="-"))]
        T_ += [riga(v + " 2017-2024", x[x.index.year >= 2017], dict(conto="mensile", spese="regole")), riga(v + "_base 2017-2024", M[v + "_base"].dropna()[lambda s: s.index.year >= 2017], dict(conto="mensile", spese="regole"))]
    T_ = pd.DataFrame(T_); T_.to_csv(RIS / "versioni.csv", index=False, float_format="%.3f")
    # lettura delle quattro versioni (V0: elenco completo, 0,01%)
    def quattro(conto):
        X = {"V0": N["V0"][(conto, "0,01%")]} | {v: M[v].dropna() for v in ("V1", "V2", "V3")}
        Bs = {"V0": N["V2"][(conto, "0,01%")]} | {v: M[v + "_base"].dropna() for v in ("V1", "V2", "V3")}
        Sp = {"V0": spy_n} | {v: spy_t.reindex(X[v].index) for v in ("V1", "V2", "V3")}
        sh = [E.sharpe(x - contanti_giornalieri(x.index)) for x in X.values()]; d = {v: X[v] - Bs[v] for v in X}; shd = [E.sharpe(z) for z in d.values()]; L = []
        for v in X:
            x, b, s = X[v], Bs[v], Sp[v]; c = contanti_giornalieri(x.index)
            ed = E.esame(d[v], sharpe_versioni=shd, n_versioni=4); eb = E.esame(x, confronto=b, contanti=c, sharpe_versioni=sh, n_versioni=4); es = E.esame(x, confronto=s, contanti=c, sharpe_versioni=sh, n_versioni=4)
            df = P.differenze(x, b); ds = P.differenze(x.reindex(s.index), s)        # lo SPY della notte ha un giorno in meno (come nella 184)
            r = dict(conto=conto if v == "V0" else "mensile", versione=v, annuo=P.annuo(x), discesa=P.discesa(x), annuo_spy=P.annuo(s), discesa_spy=P.discesa(s), annuo_base=P.annuo(b), discesa_base=P.discesa(b),
                     punti_su_spy=ds["punti_composto"], anni_sopra_spy=ds["anni_sopra"], punti_su_base=df["punti_composto"], punti_su_base_media=df["punti_media"], anni_sopra_base=df["anni_sopra"], anni=x.index.year.nunique(),
                     senza2020_composto=df["senza2020_composto"], senza2020_media=df["senza2020_media"], anni_positivi=sum(z > 0 for z in per_anno(x).values()),
                     t_robusto=es["in_vigore"]["t_robusto"], t_differenza_base=P.t_robusto(d[v]),
                     prob_battere_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_esame_con_sconto=es["esame"]["sconto"]["probabilita"],
                     prob_battere_base=eb["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza_base_con_sconto=ed["esame"]["sconto"]["probabilita"],
                     prob_differenza_spy_con_sconto=E.esame(x - s, sharpe_versioni=[E.sharpe(X[k] - Sp[k]) for k in X], n_versioni=4)["esame"]["sconto"]["probabilita"],
                     passa_esame_e_spy=es["esame"]["passa_esame_e_confronto"], passa_esame_e_base=eb["esame"]["passa_esame_e_confronto"], motivi_esame="; ".join(es["esame"]["motivi"]) or "nessuno",
                     sopra_spy_discesa_non_peggiore=bool(P.annuo(x) > P.annuo(s) and P.discesa(x) >= P.discesa(s) - 1e-9))
            if v == "V0":
                r["c1"] = r["sopra_spy_discesa_non_peggiore"]; r["c2"] = bool(min(df["punti_composto"], df["punti_media"]) >= 2 and df["anni_sopra"] >= 5 and df["senza2020_composto"] > 0 and df["senza2020_media"] > 0)
                r["c3"] = bool(r["t_differenza_base"] >= 2); r["c4"] = bool(min(r["prob_battere_base"], r["prob_differenza_base_con_sconto"]) >= .8); r["c5"] = bool(r["discesa"] >= r["discesa_base"] - 1 - 1e-9)
            L.append(r)
        return L
    L = quattro("completo") + [r for r in quattro("partenza") if r["versione"] == "V0"]
    b = N["V2"][("completo", "0,01%")]; x = N["S"][("completo", "0,01%")]; acc = P.differenze(x, b)
    L.append(dict(conto="completo", versione="S (settore, misura accanto)", annuo=P.annuo(x), discesa=P.discesa(x), annuo_base=P.annuo(b), discesa_base=P.discesa(b), punti_su_base=acc["punti_composto"], punti_su_base_media=acc["punti_media"], anni_sopra_base=acc["anni_sopra"], senza2020_composto=acc["senza2020_composto"], senza2020_media=acc["senza2020_media"], t_differenza_base=P.t_robusto(x - b)))
    y = N["V0"][("completo", "0,01%")]; q = P.differenze(y, x)
    L.append(dict(conto="completo", versione="V0 meno S", punti_su_base=q["punti_composto"], punti_su_base_media=q["punti_media"], anni_sopra_base=q["anni_sopra"], senza2020_composto=q["senza2020_composto"], t_differenza_base=P.t_robusto(y - x)))
    L = pd.DataFrame(L); L.to_csv(RIS / "lettura.csv", index=False, float_format="%.4f")
    # riproduzione del conto della 176
    a = pd.read_csv(G.QUI.parent / "prova_176" / "risultati" / "serie_conto_finale.csv.gz", parse_dates=[2]); a.columns = ["et", "caso", "g", "r"]; a = a[(a.et == "sviluppo") & (a.caso == "10 mila $, leva 1, +1 pb per lato")].set_index("g").r
    print("conto V2 meno quello salvato della 176, massimo:", float((N["V2"][("completo", "0,01%")] - a).abs().max()))
    # correlazioni di V0 (elenco completo, 2018-2024)
    Zk = pd.read_parquet(D / "tav_completo.parquet", columns=["g", "gm_oggi", "gm_r21", "gm_som", "own_oggi", "own_r21", "sm_oggi", "sm_r21", "st_oggi", "st_r21"]); Zk = Zk[Zk.gm_som > 0]
    K = {}
    for nome, a_, b_ in (("oggi: gemelli-titolo", "gm_oggi", "own_oggi"), ("oggi: gemelli-settore", "gm_oggi", "sm_oggi"), ("21 sedute: gemelli-titolo", "gm_r21", "own_r21"), ("21 sedute: gemelli-settore", "gm_r21", "sm_r21")):
        z = Zk[["g", a_, b_]].dropna(); rk = z.groupby("g")[[a_, b_]].rank(); rk -= rk.groupby(z.g).transform("mean"); num = (rk[a_] * rk[b_]).groupby(z.g).sum(); den = np.sqrt((rk[a_] ** 2).groupby(z.g).sum() * (rk[b_] ** 2).groupby(z.g).sum()); K[nome] = float((num / den).mean())
    pd.Series(K, name="correlazione_media_per_giorno").to_csv(RIS / "correlazioni_v0.csv"); print(K)
    print(L[["conto", "versione", "annuo", "discesa", "annuo_spy", "annuo_base", "punti_su_base", "anni_sopra_base", "t_robusto", "t_differenza_base", "prob_battere_base", "prob_differenza_base_con_sconto", "c1", "c2", "c3", "c4", "c5"]].round(2).to_string(index=False))


def rimescolati():
    Zc = pd.read_parquet(D / "tav_completo.parquet", columns=P.BASE_C); b = P.serie_completo(Zc, allinea(Zc, "V2s1", 1), 1e-4)[0]; R = []
    for v in ["V0s1"] + [f"R{k:02d}" for k in range(1, 21)]:
        x = P.serie_completo(Zc, allinea(Zc, v, 1), 1e-4)[0]; df = P.differenze(x, b); t = P.t_robusto(x - b)
        r = dict(serie=v, annuo=P.annuo(x), discesa=P.discesa(x), discesa_v2=P.discesa(b), **df, t_differenza=t)
        r["c2"] = bool(min(df["punti_composto"], df["punti_media"]) >= 2 and df["anni_sopra"] >= 5 and df["senza2020_composto"] > 0 and df["senza2020_media"] > 0); r["c3"] = bool(t >= 2); r["c5"] = bool(r["discesa"] >= r["discesa_v2"] - 1 - 1e-9); r["passa"] = r["c2"] and r["c3"] and r["c5"]; R.append(r)
    R = pd.DataFrame(R); R.to_csv(RIS / "rimescolati.csv", index=False, float_format="%.4f"); v, m = R.iloc[0], R.iloc[1:]
    for k in ("punti_composto", "punti_media", "t_differenza"): print(k, "vera", round(float(v[k]), 2), "rimescolati mediana", round(float(m[k].median()), 2), "95°", round(float(m[k].quantile(.95)), 2), "massimo", round(float(m[k].max()), 2), "quanti sopra la vera", int((m[k] >= v[k]).sum()))
    print("passano 2,3,5:", int(m.passa.sum()), "su", len(m), "| la vera", bool(v.passa))


if __name__ == "__main__":
    a = sys.argv[1:]; {"tavole": tavole, "modelli": modelli, "controllo_v2": controllo_v2, "mensili": mensili, "lettura": lettura, "rimescolati": rimescolati}[a[0]](*a[1:])
