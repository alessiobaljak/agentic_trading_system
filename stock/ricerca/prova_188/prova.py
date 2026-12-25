"""Prova 188 (REGOLE.md, AMBIGUITA.md): il modello della notte rifatto per tenere le azioni da una chiusura alla successiva. Solo sviluppo, fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_188.prova partenza | completo | modelli NOTTE,H1,H3,H5,... | conto"""
import glob, gzip, json, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste, dati_comuni as dc
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_170 import prova as M0
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
from stock.ricerca.prova_176 import insieme as I
from stock.ricerca.prova_176.completo_sviluppo import C as CD, E as ELENCO
from stock.ricerca.prova_176.completo_conto import nuove
from stock.ricerca.prova_176.prova import barre, finestre, gruppo
from stock.ricerca.vault import FINE_SVILUPPO

QUI = Path(__file__).parent; RIS = QUI / "risultati"; DATI = Q.DATI; D = DATI / "p188"
ANNI = range(2018, 2025)
TAGLIO = {1: .05, 3: .09, 5: .11}


def spy_barre():
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize(); assert spy.index.max() <= FINE_SVILUPPO; return spy


# ------------------------------------------------------------------ prezzi da chiusura a chiusura
def livelli(C, G, A, cal):
    """Livelli rettificati della chiusura e dell'apertura (asta per il fattore di dividendi e frazionamenti, come aste.pannelli); dove manca l'asta di chiusura, la barra."""
    ix = dict(index=cal, columns=C.columns); C, G = C.reindex(**ix), G.reindex(**ix); ch, ap = A["ch"].reindex(**ix), A["ap"].reindex(**ix)
    f = (C / G).ffill(); k = f / f.shift(1); F = k.where((k - 1).abs() > 2e-5, 1.0).fillna(1.0).cumprod()
    grezza = (C / f).where(f.notna(), C)                      # chiusura vera della barra: stessa scala dell'asta, poi per lo stesso fattore
    Tc = ch.where(ch.notna(), grezza) * F; Ta = ap * F
    print("chiusure: con asta", int((ch.notna()).sum().sum()), "solo barra", int((ch.isna() & C.notna()).sum().sum()), flush=True)
    return Tc.where(Tc > 0), Ta.where(Ta > 0)


def rettifica(Tc, Ta):
    """rettifiche.correggi, anche sulle colonne «SIMBOLO~n» delle societa' uscite."""
    cols = list(Tc.columns); base = [c.split("~")[0] for c in cols]; C2, A2 = Tc.copy(), Ta.copy(); giri = pd.Series(base).groupby(base).cumcount().to_numpy()
    for k in range(giri.max() + 1):
        sel = [c for c, n in zip(cols, giri) if n == k]; nomi = [c.split("~")[0] for c in sel]; x = Tc[sel].set_axis(nomi, axis=1); y = Ta[sel].set_axis(nomi, axis=1)
        x2, y2 = correggi(x, y); C2[sel] = x2.to_numpy(); A2[sel] = y2.to_numpy()
    return C2, A2


def senza_aste_dopo_l_ultima_barra(Tc, Ta, C):
    """AMBIGUITA 26: un'asta datata dopo l'ultima barra del titolo e' di un'altra societa' che ha preso il simbolo (4 casi nelle aste delle uscite)."""
    ult = C.notna()[::-1].idxmax().where(C.notna().any()); dopo = C.index.to_numpy()[:, None] > ult.reindex(Tc.columns).to_numpy()[None, :]
    print("aste tolte perche' dopo l'ultima barra:", int((Tc.notna().to_numpy() & dopo).sum()), flush=True); return Tc.mask(dopo), Ta.mask(dopo)


def salva(nome, x): x.astype("float64").to_parquet(D / f"{nome}.parquet")


def partenza():
    """Bersagli per le righe di allenamento (stesso ordine di insieme.leggi)."""
    from stock.ricerca.prova_006 import prova as p6
    spy = spy_barre(); cal = spy.index; P5 = p6.carica()[0]; u = gruppo("sviluppo"); P15, _ = barre("sviluppo", u); G = aste.leggi_grezze(("grezze1500",))
    B = I.leggi("sviluppo"); gi = cal.get_indexer(B.g); assert (gi >= 0).all(); Y = {}
    for nome, P, cart in (("5", P5, ("aste500",)), ("15", P15, ("aste1500", "aste500"))):
        A = aste.pannelli(P, cart, grezze=G); Tc, Ta = livelli(P["Close"], G.reindex(index=P["Close"].index, columns=P["Close"].columns), A, cal); Tc, Ta = rettifica(Tc, Ta); sj = Tc.columns.get_indexer(B.sim); V = Tc.to_numpy("float64"); ok = sj >= 0
        for H in (1, 3, 5):
            R = np.full_like(V, np.nan); R[:-H] = V[H:] / V[:-H] - 1; v = np.full(len(B), np.nan); v[ok] = R[gi[ok], sj[ok]]; Y[(nome, H)] = v
        print(nome, V.shape, flush=True)
    out = pd.DataFrame({"g": B.g, "sim": B.sim, "gr": B.gr}); s = spy["Close"].to_numpy()
    for H in (1, 3, 5):
        a, b = (Y[("5", H)], Y[("15", H)]); out[f"r{H}"] = np.where(B.gr == 0, np.where(np.isnan(a), b, a), np.where(np.isnan(b), a, b))
        rs = np.full(len(cal), np.nan); rs[:-H] = s[H:] / s[:-H] - 1; out[f"spy{H}"] = rs[gi]
    out.to_parquet(D / "bersagli.parquet"); print(out.shape, out[["r1", "r3", "r5"]].notna().mean().round(4).to_dict())


def pannello_completo():
    """Gli stessi dati di prova_176/completo_conto.py."""
    u = pd.read_csv(ELENCO, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False); u = u[u.mese <= FINE_SVILUPPO]; S = set(u.simbolo); b = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "v_a"]); b = b[b.col.isin(S) & (b.data <= FINE_SVILUPPO)]
    v = []
    for f in sorted(glob.glob(str(DATI / "p167" / "all_*.csv.gz"))):
        x = pd.read_csv(f, usecols=["simbolo", "ora", "Open", "Close", "Volume"], dtype={"simbolo": str}, keep_default_na=False); x = x[x.simbolo.isin(S)]; x["ora"] = pd.to_datetime(x.ora.astype(str).str[:10]); v.append(x[x.ora <= FINE_SVILUPPO])
    v = pd.concat(v); n = b.rename(columns={"col": "simbolo", "data": "ora", "o_a": "Open", "c_a": "Close", "v_a": "Volume"}); d = pd.concat([v, n[["simbolo", "ora", "Open", "Close", "Volume"]]]).drop_duplicates(["ora", "simbolo"])
    spy = spy_barre(); K = spy.index; P = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(K).sort_index(axis=1) for c in ("Open", "Close", "Volume")}; col = P["Close"].columns; ix = dict(index=K, columns=col); del d, v
    G = aste.leggi_grezze(("grezze1500",)).reindex(**ix).combine_first(b.pivot(index="data", columns="col", values="c_r").reindex(**ix)); G = G.reindex(**ix)
    orig = aste.leggi; na = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CD / "aste_*.parquet")) if f[-18:-8] <= "2024-12-31"]).drop_duplicates(["sim", "g"])
    del b, n
    aste.leggi = lambda cart: {k: x.reindex(index=x.index.union(K)).combine_first(na.pivot(index="g", columns="sim", values=k)) for k, x in orig(cart).items()}
    try: A = aste.pannelli(P, ("aste1500", "aste500"), grezze=G)
    finally: aste.leggi = orig
    P1 = Q.leggi1545().reindex(**ix).combine_first(finestre("ore1545_1500", {"p": (40, 44, 2)})["p"].reindex(**ix)).combine_first(nuove("p1", {"p": (40, 44, 2)})["p"].reindex(**ix))
    cq = {15: (28, 29, 1), 30: (13, 14, 1)}; q0, q1, q2 = finestre("quarti", cq), finestre("quarti_1500", cq), nuove("q", cq); q = {k: q0[k].reindex(**ix).combine_first(q1[k].reindex(**ix)).combine_first(q2[k].reindex(**ix)) for k in cq}
    return dict(u=u, spy=spy, K=K, P=P, col=col, G=G, A=A, P1=P1, q=q)


def righe(X, gruppo_, dal="2018-01-01", al="2024-12-31"):
    """Le righe e i 25 dati d'ingresso di un gruppo, come completo_conto. X: dizionario di pannello_completo (anche tagliato o disturbato)."""
    u, spy, K, P, col, G, A, P1, q = (X[k] for k in ("u", "spy", "K", "P", "col", "G", "A", "P1", "q")); ix = dict(index=K, columns=col); me = K.to_period("M").to_timestamp()
    ins = pd.DataFrame(False, **ix)
    for m, y in u[u.gruppo == gruppo_].groupby("mese"): ins.loc[me == m, [s for s in y.simbolo if s in col]] = True
    el = ins & (G >= 5) & (P["Close"].notna().cumsum() >= 60) & P["Close"].notna(); Z, _ = M0.pannello(P, spy, el, P1, A); Z = Z[(Z.g >= dal) & (Z.g <= al)].reset_index(drop=True); mi = pd.MultiIndex.from_frame(Z[["g", "sim"]]); pr = lambda D_: D_.stack().reindex(mi).to_numpy(); p = lambda x: x.groupby(Z.g).rank(pct=True) - .5
    Z["giu"] = pr(P1 / (A["ch"].shift(1) / A["k"]) - 1); Z["giu_r"] = p(Z.giu); Z["prezzo"] = p(Z.P1)
    for k in (15, 30): Z[f"q{k}"] = p(pd.Series(-(Z.P1.to_numpy() / pr(q[k]) - 1), index=Z.index)).fillna(0)
    Z["yb"] = pr(A["notte_barre"].shift(-1))
    for k in T.F: Z[k] = Z[k].astype("float32")
    return Z[["g", "sim", "y", "yb", "nspy", "giorni", "giu", "ch", "P1"] + T.F]


def completo():
    from stock.ricerca.prova_188 import controlli
    X = pannello_completo(); K, col, P, G, A = X["K"], X["col"], X["P"], X["G"], X["A"]
    L = [righe(X, gr).assign(gr=gr) for gr in (500, 1500)]; Z = pd.concat(L, ignore_index=True); Z.to_parquet(D / "righe_completo.parquet"); print("righe", Z.shape, Z.g.min().date(), Z.g.max().date(), "doppie", int(Z.duplicated(["g", "sim"]).sum()), flush=True)
    controlli.disturbo(X, Z)
    Tc0, Ta0 = livelli(P["Close"], G, A, K); Tc, Ta = rettifica(Tc0, Ta0); Tc, Ta = senza_aste_dopo_l_ultima_barra(Tc, Ta, P["Close"]); Tc0, _ = senza_aste_dopo_l_ultima_barra(Tc0, Ta0, P["Close"]); salva("tc", Tc); salva("ta", Ta); salva("tc_grezzo", Tc0)
    controlli.identita(Z, X, Tc0, Tc)
    dv = (P["Close"] * P["Volume"]).rolling(60, min_periods=30).median().shift(1); salva("scambi", dv); print("fatto")


# ------------------------------------------------------------------ modelli
def semi_di(nome):
    """NOTTE, H1, H3, H5 usano i semi 1-5; H1g1..H1g5 i gruppi 6-10, 11-15, ..."""
    g = int(nome.split("g")[1]) if "g" in nome else 0; return range(1 + 5 * g, 6 + 5 * g)


def un_modello(nome, a):
    from sklearn.ensemble import HistGradientBoostingRegressor
    f = D / f"pred_{nome}_{a}.parquet"
    if f.exists(): return nome, a, "c'era"
    B = I.leggi("sviluppo"); base = nome.split("g")[0]
    if base == "NOTTE": H, gap, bers, taglio = 0, 5, (B.y - B.nspy), .05
    else:
        H = int(base[1:]); Y = pd.read_parquet(D / "bersagli.parquet"); assert (Y.sim.to_numpy() == B.sim.to_numpy()).all() and (Y.g.to_numpy() == B.g.to_numpy()).all()
        gap, bers, taglio = H + 5, pd.Series(Y[f"r{H}"].to_numpy() - Y[f"spy{H}"].to_numpy(), index=B.index), TAGLIO[H]
    y = B.g.dt.year; gt = np.sort(B.g[y < a].unique()); r = (y < a) & (B.g <= gt[-(gap + 1)]) & bers.notna()
    cal = spy_barre().index; ultimo = B.g[r].max(); fine = cal[cal.get_loc(ultimo) + max(H, 1)]; assert fine < pd.Timestamp(f"{a}-01-01"), (ultimo, fine)
    t = bers[r].clip(-taglio, taglio).to_numpy("float32"); X = B.loc[r, T.F].to_numpy("float32"); te = B[y == a]; Xp = te[T.F].to_numpy("float32") if base == "NOTTE" else None
    Zc = pd.read_parquet(D / "righe_completo.parquet", columns=["g"] + T.F); ic = np.flatnonzero((Zc.g.dt.year == a).to_numpy()); Xc = Zc.iloc[ic][T.F].to_numpy("float32"); del Zc
    n_tr = len(t); pp = 0; pc = 0; idx = np.flatnonzero((y == a).to_numpy()); del B
    for s in semi_di(nome):
        m = HistGradientBoostingRegressor(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(X, t); pc = pc + m.predict(Xc)
        if Xp is not None: pp = pp + m.predict(Xp)
    out = [pd.DataFrame({"tav": 1, "i": ic, "p": pc / 5})]
    if Xp is not None: out.append(pd.DataFrame({"tav": 0, "i": idx, "p": pp / 5}))
    pd.concat(out).to_parquet(f); (D / f"info_{nome}_{a}.json").write_text(json.dumps({"righe": n_tr, "ultimo_giorno": str(ultimo.date()), "fine_bersaglio": str(fine.date())}))
    return nome, a, n_tr


def modelli(nomi, processi="3"):
    lavori = [(v, a) for v in nomi.split(",") for a in ANNI]
    with ProcessPoolExecutor(int(processi), max_tasks_per_child=1) as ex:
        for x in as_completed([ex.submit(un_modello, v, a) for v, a in lavori]): print(*x.result(), flush=True)


def previsioni(nome, tav, n):
    out = np.full(n, np.nan)
    for a in ANNI:
        d = pd.read_parquet(D / f"pred_{nome}_{a}.parquet").query("tav == @tav"); out[d.i.to_numpy()] = d.p.to_numpy()
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "conto":
        from stock.ricerca.prova_188 import conto; conto.conto()
    else: {"partenza": partenza, "completo": completo, "modelli": modelli}[a[0]](*a[1:])
