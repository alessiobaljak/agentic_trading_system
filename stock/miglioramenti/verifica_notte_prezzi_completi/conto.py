"""Conto della verifica (REGOLE.md): la 176 V2 nel 2018-2024 con le società che mancavano dal file dei prezzi. Un processo solo.
Uso: python3 -m stock.miglioramenti.verifica_notte_prezzi_completi.conto controllo | larghezza | conto | riallena"""
import glob, json, resource, sys, time
from pathlib import Path
import joblib
import numpy as np, pandas as pd
from stock.miglioramenti.verifica_notte_prezzi_completi import conta as C
from stock.ricerca import aste
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_176.completo_conto import nuove
from stock.ricerca.prova_176.completo_sviluppo import C as CD, E as ELENCO
from stock.ricerca.prova_176.conto_finale import prudente
from stock.ricerca.prova_176.conto_vero import conto
from stock.ricerca.prova_176.prova import finestre
from stock.ricerca.prova_188 import prova as P8
from stock.ricerca.prova_189.misura import riga

DATI, OUT, RIS = C.D, C.D / "p176d_v6", C.QUI / "risultati"
FINE = C.FINE
COLONNE = ["g", "sim", "y", "yb", "nspy", "giorni", "giu", "ch", "P1"]


def memoria():
    return f"memoria di punta {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB"


def barre_nuove(diagnosi):
    """Le società della 272 con prezzi rettificati (scorpori sbagliati corretti solo qui) e volume rettificato."""
    e = C.nuove()
    v = pd.read_parquet(OUT / "giorni_all.parquet")
    v["data"] = pd.to_datetime(v.g)
    e = e.merge(v[["sim", "data", "v"]].rename(columns={"v": "vol"}), on=["sim", "data"], how="left")
    diagnosi["barre senza volume rettificato"] = int(e.vol.isna().sum())
    c, o = (e.pivot(index="data", columns="sim", values=k) for k in ("c_a", "o_a"))
    c2, o2 = correggi(c, o)
    diagnosi["giorni-titolo cambiati da correggi"] = int(((c2 / c - 1).abs() > 1e-9).sum().sum())
    mi = pd.MultiIndex.from_frame(e[["data", "sim"]])
    e["c_a"], e["o_a"] = c2.stack().reindex(mi).to_numpy(), o2.stack().reindex(mi).to_numpy()
    return e[["sim", "data", "o_a", "c_a", "c_r", "vol"]]


def leggi_solo(cartelle, col, S):
    """Come aste.leggi / aste.leggi_grezze, ma tenendo solo i titoli che servono (per la memoria)."""
    d = []
    for c in cartelle:
        for f in glob.glob(str(DATI / c / "*.parquet")):
            x = pd.read_parquet(f, columns=["sim", "g", "ap", "ch"] if col == "sim" else ["simbolo", "ora", "Craw"])
            d.append(x[x[col].isin(S)])
    d = pd.concat(d).drop_duplicates([col, "g" if col == "sim" else "ora"], keep="last")
    if col == "sim":
        return {k: d.pivot(index="g", columns="sim", values=k) for k in ("ap", "ch")}
    d["ora"] = pd.to_datetime(d["ora"])
    return d.pivot(index="ora", columns="simbolo", values="Craw")


def pannello(aggiunte, diagnosi):
    """Come prova_188.pannello_completo (stessi dati di completo_conto.py); con aggiunte=True entrano le società.
    Le tabelle dei prezzi si riempiono direttamente (vince la prima fonte), senza concatenare tabelle lunghe: per la memoria."""
    if aggiunte:
        u, _ = C.universo_nuovo(C.nuove())
    else:
        u = pd.read_csv(ELENCO, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False)
    u = u[u.mese <= FINE]
    S = set(u.simbolo)
    spy = P8.spy_barre()
    K = spy.index
    nomi = pd.Index(sorted(S))
    P = {c: np.full((len(K), len(nomi)), np.nan) for c in ("Open", "Close", "Volume")}
    presa, ha_righe = np.zeros((len(K), len(nomi)), bool), np.zeros(len(nomi), bool)

    def riempi(x):                       # colonne: simbolo, ora, Open, Close, Volume
        x = x.drop_duplicates(["ora", "simbolo"])
        i, j = K.get_indexer(x.ora), nomi.get_indexer(x.simbolo)
        ha_righe[j[j >= 0]] = True
        ok = (i >= 0) & (j >= 0)
        x, i, j = x[ok], i[ok], j[ok]
        ok = ~presa[i, j]
        x, i, j = x[ok], i[ok], j[ok]
        presa[i, j] = True
        for c in P:
            P[c][i, j] = x[c].to_numpy("float64")

    for f in sorted(glob.glob(str(DATI / "p167" / "all_*.csv.gz"))):
        x = pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close", "Volume"], dtype={"simbolo": str}, keep_default_na=False)
        x = x[x.simbolo.isin(S)]
        riempi(x.assign(ora=pd.to_datetime(x.ora.astype(str).str[:10])))
    b = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "v_a"])
    b = b[b.col.isin(S) & (b.data <= FINE)]
    riempi(b.rename(columns={"col": "simbolo", "data": "ora", "o_a": "Open", "c_a": "Close", "v_a": "Volume"})[["simbolo", "ora", "Open", "Close", "Volume"]])
    grezze = leggi_solo(("grezze1500",), "simbolo", S)
    G = grezze.reindex(index=K, columns=nomi).combine_first(b.pivot(index="data", columns="col", values="c_r").reindex(index=K, columns=nomi)).reindex(index=K, columns=nomi)
    del b, grezze
    new, solo_nuove = None, []
    if aggiunte:
        new = barre_nuove(diagnosi)
        new = new[new.sim.isin(S) & new.data.isin(K)].reset_index(drop=True)
        i, j = K.get_indexer(new.data), nomi.get_indexer(new.sim)
        ha = ~np.isnan(P["Close"][i, j])
        solo_nuove = [s for s in sorted(set(new.sim)) if np.isnan(P["Close"][:, nomi.get_loc(s)]).all()]
        # dove le due fonti si sovrappongono: quanto distano le chiusure rettificate
        lontani = ha & (np.abs(P["Close"][i, j] / new.c_a.to_numpy() - 1) > 0.005)
        diagnosi["giorni sovrapposti"] = int(ha.sum())
        diagnosi["sovrapposti con chiusura rettificata diversa oltre 0,5%"] = new[lontani].groupby("sim").size().to_dict()
        g = pd.read_csv(C.QUI / "giorni_idonei.csv", parse_dates=["data"])
        alt = g[g.come == "altro simbolo"]
        ok = ~ha & ~pd.MultiIndex.from_frame(new[["sim", "data"]]).isin(pd.MultiIndex.from_frame(alt[["sim", "data"]]))
        new, i, j = new[ok], i[ok], j[ok]
        diagnosi["barre aggiunte"] = len(new)
        diagnosi["simboli con barre aggiunte"] = int(new.sim.nunique())
        for c, k in (("Open", "o_a"), ("Close", "c_a"), ("Volume", "vol")):
            P[c][i, j] = new[k].to_numpy("float64")
        ha_righe[j] = True
        g_ = G.to_numpy("float64", copy=True)
        g_[i, j] = np.where(np.isnan(new.c_r.to_numpy("float64")), g_[i, j], new.c_r.to_numpy("float64"))
        G = pd.DataFrame(g_, index=K, columns=nomi)
    col = nomi[ha_righe]
    P = {c: pd.DataFrame(v[:, ha_righe], index=K, columns=col) for c, v in P.items()}
    G = G[col]
    del presa
    na = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CD / "aste_*.parquet")) if f[-18:-8] <= "2024-12-31"]).drop_duplicates(["sim", "g"])
    na = na[na.sim.isin(S)]
    mie_aste = None
    if aggiunte:
        a = pd.read_parquet(OUT / "aste.parquet")
        e = C.nuove()
        mie_aste = a[pd.MultiIndex.from_frame(a[["sim", "g"]]).isin(pd.MultiIndex.from_frame(e[["sim", "data"]])) & a.sim.isin(S)].drop_duplicates(["sim", "g"])

    def leggi(cart):
        out = {}
        for k, x in leggi_solo(cart, "sim", S).items():
            x = x.reindex(index=x.index.union(K)).combine_first(na.pivot(index="g", columns="sim", values=k))
            if mie_aste is not None:
                x = x.combine_first(mie_aste.pivot(index="g", columns="sim", values=k))
                for s in solo_nuove:                                  # società che prima non c'erano: un'asta senza la sua barra non vale
                    if s in x.columns and s in col:
                        x[s] = x[s].where(P["Close"][s].reindex(x.index).notna())
            out[k] = x
        return out

    orig = aste.leggi
    aste.leggi = leggi
    try:
        A = aste.pannelli(P, ("aste1500", "aste500"), grezze=G)
    finally:
        aste.leggi = orig
    A = {k: A[k] for k in ("notte", "giorno", "ch", "ap", "k", "notte_barre")}
    ix = dict(index=K, columns=col)
    P1 = Q.leggi1545().reindex(**ix)
    P1 = P1.combine_first(finestre("ore1545_1500", {"p": (40, 44, 2)})["p"].reindex(**ix)).reindex(**ix)
    P1 = P1.combine_first(nuove("p1", {"p": (40, 44, 2)})["p"].reindex(**ix)).reindex(**ix)
    cq = {15: (28, 29, 1), 30: (13, 14, 1)}
    q = {k: v.reindex(**ix) for k, v in finestre("quarti", cq).items()}
    for altra in (lambda: finestre("quarti_1500", cq), lambda: nuove("q", cq)):
        z = altra()
        q = {k: q[k].combine_first(z[k].reindex(**ix)).reindex(**ix) for k in cq}
        del z
    if aggiunte:
        for nome, coppie in (("p1", {"p": (40, 44, 2)}), ("q", cq)):
            R = {k: [] for k in coppie}
            for f in sorted(glob.glob(str(OUT / f"{nome}_*.parquet"))):
                m = pd.read_parquet(f)
                g = pd.Timestamp(f[-18:-8])
                m["pv"] = m.vw.astype(float) * m.v
                for k, (x, y, n_) in coppie.items():
                    z = m[(m["min"] >= x) & (m["min"] <= y)].groupby("sim").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size"))
                    z = z[z.n >= n_]
                    R[k].append((z.pv / z.v).astype("float64").rename(g))
            for k, L in R.items():
                z = pd.DataFrame(L).reindex(**ix)
                if nome == "p1":
                    P1 = P1.combine_first(z).reindex(**ix)
                else:
                    q[k] = q[k].combine_first(z).reindex(**ix)
    print("prezzi pronti:", len(col), "titoli |", memoria(), flush=True)
    return dict(u=u, spy=spy, K=K, P=P, col=col, G=G, A=A, P1=P1, q=q)


def righe(X):
    """Le righe e i 25 dati d'ingresso come prova_188.righe, ma un anno alla volta (con 320 sedute di storia davanti e 5 dopo): per la memoria.
    L'idoneità (60 sedute di storia) si calcola prima, su tutta la serie."""
    u, spy, K, P, col, G, A, P1, q = (X[k] for k in ("u", "spy", "K", "P", "col", "G", "A", "P1", "q"))
    me = K.to_period("M").to_timestamp()
    L = []
    for gr in (500, 1500):
        ins = pd.DataFrame(False, index=K, columns=col)
        for m, y in u[u.gruppo == gr].groupby("mese"):
            ins.loc[me == m, [s for s in y.simbolo if s in col]] = True
        el = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna()
        del ins
        for anno in range(2018, 2025):
            dentro = np.where(K.year == anno)[0]
            r = slice(max(0, dentro[0] - 320), min(len(K), dentro[-1] + 6))
            cc = col[el.iloc[r].to_numpy().any(axis=0)]
            taglia = lambda v: v.iloc[r][cc]
            a = {k: taglia(v) for k, v in A.items()}
            p1 = taglia(P1)
            Z, _ = M0.pannello({k: taglia(v) for k, v in P.items()}, spy.iloc[r], taglia(el), p1, a)
            Z = Z[Z.g.dt.year == anno].reset_index(drop=True)
            mi = pd.MultiIndex.from_frame(Z[["g", "sim"]])
            pr = lambda D: D.stack().reindex(mi).to_numpy()
            p = lambda x: x.groupby(Z.g).rank(pct=True) - .5
            Z["giu"] = pr(p1 / (a["ch"].shift(1) / a["k"]) - 1)
            Z["giu_r"] = p(Z.giu)
            Z["prezzo"] = p(Z.P1)
            for k in (15, 30):
                Z[f"q{k}"] = p(pd.Series(-(Z.P1.to_numpy() / pr(taglia(q[k])) - 1), index=Z.index)).fillna(0)
            Z["yb"] = pr(a["notte_barre"].shift(-1))
            for k in T.F:
                Z[k] = Z[k].astype("float32")
            L.append(Z[["g", "sim", "y", "yb", "nspy", "giorni", "giu", "ch", "P1"] + T.F].assign(gr=np.int16(gr)))
            del Z, a, p1, mi
        print("righe del gruppo", gr, "fatte |", memoria(), flush=True)
    X.clear()
    return pd.concat(L, ignore_index=True)


def prevedi(Z, modelli):
    p = np.zeros(len(Z))
    y = Z.g.dt.year.to_numpy()
    for a in range(2018, 2025):
        r = y == a
        X = Z.loc[r, T.F].to_numpy("float32")
        p[r] = sum(m.predict(X) for m in modelli(a)) / 5
    return p


def salvati(a):
    return joblib.load(DATI / "p176" / f"v2_{a}.joblib")


def tavola_originale():
    return pd.read_parquet(DATI / "p176d" / "tavola.parquet")


def cassa(cal):
    return pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0)


def t_due(x):
    """t semplice e t robusto (giorni efficaci, come prova_001/esame.py) sul rendimento già tolto degli interessi."""
    s = E.sharpe(x)
    return s * np.sqrt(len(x) / 252), s * np.sqrt(max(3, round(len(x) * E.rapporto_robusto(x, E.RITARDI))) / 252)


def controllo():
    diagnosi = {}
    Z = righe(pannello(False, diagnosi))
    Z["V2"] = prevedi(Z, salvati)
    Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0
    O = tavola_originale()
    stesse = len(Z) == len(O) and (Z.g.to_numpy() == O.g.to_numpy()).all() and (Z.sim.to_numpy() == O.sim.to_numpy()).all()
    print("righe", len(Z), "originale", len(O), "| stesse", bool(stesse))
    if stesse:
        for k in ("y", "giu", "V2", "ch", "P1"):
            a, b = Z[k].to_numpy("float64"), O[k].to_numpy("float64")
            print(k, "righe diverse:", int((~np.isclose(a, b, rtol=0, atol=1e-6, equal_nan=True)).sum()))
    x, _ = conto(prudente(Z[COLONNE + ["V2"]]), 1e4, 1, 25, 1e-4)
    r = riga(x)
    print("conto senza aggiunte: annuo", round(r["annuo"], 2), "discesa", round(r["discesa"], 2), "| torna:", bool(abs(r["annuo"] - 30.4) <= 0.1 and abs(r["discesa"] + 8.6) <= 0.1))
    print(memoria())


def larghezza():
    """Il metro del punto 3 e 4, scritto prima del conto con le società: t e anni dei dieci gruppi della prova 189."""
    d = pd.read_csv(C.QUI.parent.parent / "ricerca" / "prova_189" / "risultati" / "serie.csv.gz", index_col=0, parse_dates=True)
    G = d[[c for c in d.columns if c.startswith("gruppo")]]
    assert G.shape[1] == 10 and G.index.max() <= FINE
    G = G.sub(cassa(G.index), axis=0)
    t = np.array([t_due(G[c]) for c in G])
    anni = G.groupby(G.index.year).sum()
    out = {"scritto": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "t_semplice": [float(t[:, 0].min()), float(t[:, 0].max())], "t_robusto": [float(t[:, 1].min()), float(t[:, 1].max())],
           "larghezza_t_semplice": float(np.ptp(t[:, 0])), "larghezza_t_robusto": float(np.ptp(t[:, 1])),
           "anni_a_cavallo_dello_zero": [int(a) for a, r in anni.iterrows() if r.min() <= 0 < r.max()]}
    RIS.mkdir(exist_ok=True)
    (RIS / "larghezza_t.json").write_text(json.dumps(out, indent=1))
    print(out)


def posizioni(Z, extra=0.0, commissione=0.0):
    """conto_vero.conto a 10.000 $, leva 1, 25 per lato, rifatto qui per avere anche le posizioni e la commissione per azione."""
    cal = pd.DatetimeIndex(np.sort(Z.g.unique()))
    c = cassa(cal)
    fetta = 1e4 / 2 / 25
    z = Z[Z.P1 * 1.01 <= fetta]
    f = Q.posizioni(z, z.V2, 25)
    v = np.floor(fetta / (f.P1 * 1.01)) * f.ch
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2 * extra - (2 * commissione / f.ch).fillna(0)
    x = (v * r).groupby(f.g).sum().reindex(cal).fillna(0) / 1e4 + c * 0.5
    return x, f, c


def misure(x, c):
    r = riga(x)
    netto = x - c
    ts, tr = t_due(netto)
    anni = netto.groupby(netto.index.year).sum()
    out = {"annuo %": r["annuo"], "discesa %": r["discesa"], "t": ts, "t robusto": tr, "anni in perdita oltre interessi": int((anni <= 0).sum())}
    out.update({f"{a} %": r[str(a)] for a in range(2018, 2025)})
    out.update({f"{a} oltre interessi %": 100 * v for a, v in anni.items()})
    return out


def confronto(Zv, Zn, nome):
    """Tabella originale / con le società / differenza e i quattro punti."""
    R = {}
    for k, Z in (("originale", Zv), ("con le società", Zn)):
        x, f, c = posizioni(prudente(Z))
        x1, _, c = posizioni(prudente(Z), 1e-4)
        vero, _ = conto(prudente(Z), 1e4, 1, 25, 1e-4)
        assert np.allclose(x1, vero)
        R[k] = misure(x1, c)
        R[k].update({"annuo senza scarto %": riga(x)["annuo"], "annuo scarto 0,02 %": riga(posizioni(prudente(Z), 2e-4)[0])["annuo"]})
        com = riga(posizioni(prudente(Z), 1e-4, 0.0043)[0])
        R[k].update({"annuo con 0,0043 $ per azione %": com["annuo"], "discesa con 0,0043 $ %": com["discesa"]})
    t = pd.DataFrame(R)
    t["differenza"] = t["con le società"] - t["originale"]
    RIS.mkdir(exist_ok=True)
    t.to_csv(RIS / f"tabella_{nome}.csv")
    m = json.loads((RIS / "larghezza_t.json").read_text())
    d = t["differenza"]
    anni = range(2018, 2025)
    cambiati = [a for a in anni if (t.loc[f"{a} oltre interessi %", "originale"] > 0) != (t.loc[f"{a} oltre interessi %", "con le società"] > 0)]
    punti = {"1 annuo entro 1,6": bool(abs(d["annuo %"]) <= 1.6), "2 discesa entro 1,2": bool(abs(d["discesa %"]) <= 1.2),
             "3 t entro la larghezza": bool(abs(d["t"]) <= m["larghezza_t_semplice"]), "3 bis t robusto entro la larghezza": bool(abs(d["t robusto"]) <= m["larghezza_t_robusto"]),
             "4 stessi anni in perdita": all(a in m["anni_a_cavallo_dello_zero"] for a in cambiati)}
    print(t.loc[[k for k in t.index if "oltre interessi %" not in k or k.startswith("anni")]].round(2).to_string())
    print("anni che cambiano segno:", cambiati, "|", punti, "| dentro il caso:", all(punti.values()))
    return punti


def conto_con():
    assert (RIS / "larghezza_t.json").exists()
    diagnosi = {}
    Z = righe(pannello(True, diagnosi))
    assert Z.g.max() <= FINE
    Z["V2"] = prevedi(Z, salvati)
    Z.loc[Z.sim.isin(I.vietati()), "giu"] = -1.0
    Z.to_parquet(OUT / "tavola.parquet", index=False, compression="zstd")
    O = tavola_originale()
    ko, kn = pd.MultiIndex.from_frame(O[["g", "sim"]]), pd.MultiIndex.from_frame(Z[["g", "sim"]])
    nuove_righe = Z[~kn.isin(ko)]
    diagnosi["righe nuove"] = len(nuove_righe)
    diagnosi["righe nuove per simbolo"] = nuove_righe.sim.value_counts().to_dict()
    diagnosi["righe uscite"] = int((~ko.isin(kn)).sum())
    g = pd.read_csv(C.QUI / "giorni_idonei.csv", parse_dates=["data"])
    m = g[g.come == "manca"]
    attese = pd.MultiIndex.from_frame(m[["data", "sim"]])
    diagnosi["giorni attesi trovati"] = [int(attese.isin(kn).sum()), len(m)]
    x, f, c = posizioni(prudente(Z), 1e-4)
    Zp = prudente(Z)
    mie = f[pd.MultiIndex.from_frame(f[["g", "sim"]]).isin(pd.MultiIndex.from_frame(nuove_righe[["g", "sim"]]))]
    rr = mie.lato * mie.y.fillna(0)
    diagnosi["posizioni nuove"] = len(mie)
    diagnosi["posizioni in tutto"] = len(f)
    diagnosi["punti base medi per lato sulle nuove"] = (1e4 * rr.groupby(mie.lato).mean()).round(1).to_dict()
    diagnosi["posizioni nuove per simbolo"] = mie.sim.value_counts().to_dict()
    diagnosi["posizioni nuove senza asta d'uscita"] = int(mie.y.isna().sum())
    grandi = mie.assign(r=rr).reindex(rr.abs().sort_values(ascending=False).index)[["g", "sim", "lato", "y", "yb", "ch", "P1"]].head(10)
    grandi.to_csv(RIS / "notti_grandi.csv", index=False)
    (RIS / "diagnosi.json").write_text(json.dumps(diagnosi, indent=1, default=str))
    confronto(O, Z, "modelli_di_oggi")
    spy = pd.read_parquet(DATI / "p172_sviluppo.parquet", columns=["g", "spy_cc"]).drop_duplicates("g").set_index("g").spy_cc.reindex(x.index).dropna()
    s = riga(spy)
    print("SPY stessi giorni: annuo", round(s["annuo"], 1), "discesa", round(s["discesa"], 1))
    print({k: v for k, v in diagnosi.items() if k not in ("righe nuove per simbolo",)})
    print(grandi.to_string(index=False))
    print(memoria())


def riallena():
    """Informazione: stessi anni, parametri e semi 1-5 con le righe nuove dal 2018 aggiunte all'allenamento. Entro un'ora e sotto 3 GB.
    Salva solo le previsioni; la tabella si fa dopo (tabella_riallenati), a memoria libera."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    import pyarrow.parquet as pq
    t0 = time.time()
    mie = set(C.nuove().sim)
    chiavi = pq.read_table(DATI / "p176d" / "tavola.parquet", columns=["g", "sim"], filters=[("sim", "in", sorted(mie))]).to_pandas()
    nu = pq.read_table(OUT / "tavola.parquet", columns=["g", "sim", "y", "nspy"] + T.F, filters=[("sim", "in", sorted(mie))]).to_pandas()
    nu = nu[~pd.MultiIndex.from_frame(nu[["g", "sim"]]).isin(pd.MultiIndex.from_frame(chiavi))]
    # righe di allenamento come insieme.leggi (500 poi 1500) con le nuove in coda, tenute solo come numeri
    n = [pq.read_metadata(DATI / f).num_rows for f in ("p176_500_sviluppo.parquet", "p176_sviluppo.parquet")]
    N = sum(n) + len(nu)
    g, bers, X = np.empty(N, "datetime64[ns]"), np.empty(N, "float32"), np.empty((N, len(T.F)), "float32")

    def metti(d, i):
        j = i + len(d)
        g[i:j] = d.g.to_numpy("datetime64[ns]")
        bers[i:j] = (d.y - d.nspy).clip(-.05, .05).to_numpy("float32")
        X[i:j] = d[T.F].to_numpy("float32")
        return j

    i = 0
    for f in ("p176_500_sviluppo.parquet", "p176_sviluppo.parquet"):
        for blocco in pq.ParquetFile(DATI / f).iter_batches(batch_size=200_000, columns=["g", "y", "nspy"] + T.F):
            i = metti(blocco.to_pandas(), i)
    metti(nu, i)
    Z = pd.read_parquet(OUT / "tavola.parquet", columns=["g", "V2"])
    anno_z, p = Z.g.dt.year.to_numpy(), Z.V2.to_numpy().copy()          # il 2018 resta quello dei modelli di oggi
    del Z
    anno = pd.DatetimeIndex(g).year.to_numpy()
    print("righe di allenamento", N, "di cui nuove", len(nu), "| fino al 2023", int((nu.g.dt.year <= 2023).sum()), memoria(), flush=True)
    for a in range(2019, 2025):
        gt = np.unique(g[anno < a])
        r = (anno < a) & (g <= gt[-6]) & ~np.isnan(bers)
        Xa, ta = X[r], bers[r]
        te = pq.read_table(OUT / "tavola.parquet", columns=T.F, filters=[("g", ">=", pd.Timestamp(f"{a}-01-01")), ("g", "<=", pd.Timestamp(f"{a}-12-31"))]).to_pandas().to_numpy("float32")
        assert len(te) == int((anno_z == a).sum())
        tot = 0
        for seme in range(1, 6):
            tot = tot + HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0,
                                                       early_stopping=False, max_features=.5, random_state=seme).fit(Xa, ta).predict(te)
            if time.time() - t0 > 3500 or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > 3e6:
                print("riallenamento non fatto: oltre un'ora o 3 GB", a, seme, memoria())
                return
        p[anno_z == a] = tot / 5
        print(a, "allenato su", len(Xa), "righe, secondi", round(time.time() - t0), memoria(), flush=True)
        del Xa, ta, te
    np.save(OUT / "v2_riallenati.npy", p)


def tabella_riallenati():
    col = ["g", "sim", "y", "yb", "giorni", "giu", "ch", "P1", "V2"]
    Z = pd.read_parquet(OUT / "tavola.parquet", columns=col)
    Z["V2"] = np.load(OUT / "v2_riallenati.npy")
    confronto(pd.read_parquet(DATI / "p176d" / "tavola.parquet", columns=col), Z, "riallenati")
    print(memoria())


def mancate():
    """Perché alcuni giorni attesi non sono diventati righe (nessun rendimento)."""
    Z = pd.read_parquet(OUT / "tavola.parquet", columns=["g", "sim"])
    g = pd.read_csv(C.QUI / "giorni_idonei.csv", parse_dates=["data"])
    m = g[g.come == "manca"]
    m = m[~pd.MultiIndex.from_frame(m[["data", "sim"]]).isin(pd.MultiIndex.from_frame(Z))]
    print("attesi non entrati", len(m), "per simbolo", m.sim.value_counts().to_dict())
    senza = {"minuti 15:45": 0, "asta d'apertura del giorno": 0}
    aste_ = pd.read_parquet(OUT / "aste.parquet")
    ha_asta = set(zip(aste_.sim[aste_.ap.notna()], aste_.g[aste_.ap.notna()]))
    for d, x in m.groupby("data"):
        f = OUT / f"p1_{d:%Y-%m-%d}.parquet"
        b = pd.read_parquet(f)
        b = b[(b["min"] >= 40) & (b["min"] <= 44)].groupby("sim").size()
        for s in x.sim:
            senza["minuti 15:45"] += int(b.get(s, 0) < 2)
            senza["asta d'apertura del giorno"] += int((s, d) not in ha_asta)
    print("fra questi, senza:", senza)


if __name__ == "__main__":
    {"controllo": controllo, "larghezza": larghezza, "conto": conto_con, "riallena": riallena, "tabella_riallenati": tabella_riallenati, "mancate": mancate}[sys.argv[1]]()
