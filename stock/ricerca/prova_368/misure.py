"""Prova 368: universo, 480 misure (MISURE.md) e obiettivi. Tutto alla chiusura di t; si salvano le sedute con t % 5 == 0.
Uso: python3 misure.py  (scrive in stock/ricerca/dati/p368/)."""
import contextlib, ctypes, gc, io, math, re, resource, sys, time
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from sklearn.cluster import KMeans

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from stock.ricerca import rettifiche

D = Path(__file__).resolve().parents[1] / "dati"
OUT = D / "p368"
FONDO = re.compile(r"\b(?:ETF|ETN|ETP|Fund|Funds|Index|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Trust Units|Notes due|Warrants?|Rights?|Units?|Preferred|Depositary Shares each)\b", re.I)
PROVA = re.compile(r"^(CBX|IGZ|ZBZX)")
W10 = [1, 2, 3, 5, 10, 21, 42, 63, 126, 252]
W7F = [5, 10, 21, 42, 63, 126, 252]
PB = [5, 10, 14, 21, 42, 63]
W7 = [1, 2, 3, 5, 10, 21, 63]
warn = __import__("warnings"); warn.filterwarnings("ignore")
TOLL = 1e-9         # sotto questa differenza relativa due prezzi sono uguali
VUOTI = {}# quota di righe senza valore, per misura (la riempie costruisci)


def primo_a_morire():
    """Se la memoria del gruppo finisce, il sistema chiude prima questo programma e non quelli degli altri."""
    with contextlib.suppress(OSError):
        Path("/proc/self/oom_score_adj").write_text("800")
    with contextlib.suppress(Exception):          # le tavole grandi liberate tornano subito al sistema
        ctypes.CDLL("libc.so.6").mallopt(-3, 1 << 20)


def leggi_dati():
    """Serie e simboli diventano numeri (in ordine alfabetico): tenerli come testo costava 6 GB."""
    primo_a_morire()
    p = pq.read_table(D / "barre_tutte.parquet", read_dictionary=["col", "simbolo"]).to_pandas(self_destruct=True, split_blocks=True)
    nomi_tab = {}
    for k in ("col", "simbolo"):
        cat = p[k].cat.categories.to_numpy(dtype=str); ordine = np.argsort(cat, kind="stable")
        posto = np.empty(len(cat), np.int32); posto[ordine] = np.arange(len(cat), dtype=np.int32)
        p[k] = posto[p[k].cat.codes.to_numpy()]; nomi_tab[k] = cat[ordine]
    h = pd.read_parquet(D / "p176d_barre.parquet", columns=["simbolo", "data", "h_a", "l_a", "c_a", "vw_a", "c_r"]).drop_duplicates(["simbolo", "data"])
    vix = {k: pd.read_csv(D / f"p34_yahoo_{k}.csv", usecols=["Date", "Close"], parse_dates=["Date"]).set_index("Date").Close for k in ("VIX", "VIX3M")}
    nomi = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    return p, h, vix, nomi, nomi_tab["simbolo"]


def correggi_serie(p, simb):
    """Passa da rettifiche.correggi ogni serie che ha un giorno nell'elenco."""
    el = pd.read_csv(rettifiche.ELENCO, keep_default_na=False)
    giorni = {s: set(pd.to_datetime(g.giorno)) for s, g in el.groupby("simbolo")}
    cand = p.index[p.simbolo.isin(np.flatnonzero(np.isin(simb, list(giorni))))]
    n = 0
    for col, x in p.loc[cand].groupby("col", sort=False):
        s = str(simb[x.simbolo.iloc[0]])
        if not giorni[s] & set(x.data):
            continue
        C, O = (x.set_index("data")[[k]].rename(columns={k: s}) for k in ("c_a", "o_a"))
        with contextlib.redirect_stdout(io.StringIO()):
            C2, O2 = rettifiche.correggi(C, O)
        p.loc[x.index, "c_a"] = C2[s].to_numpy(); p.loc[x.index, "o_a"] = O2[s].to_numpy(); n += 1
    return n


def roll(a, w, minp=None):
    return a.rolling(w, min_periods=minp or math.ceil(0.8 * w - 1e-9))


def sposta(a, k):
    if k == 0:
        return a
    b = np.full_like(a, np.nan); b[k:] = a[:-k]
    return b


def da_estremo(a, w, segno, minp):
    """Sedute trascorse dall'estremo (massimo se segno=1) delle ultime w barre."""
    best = np.full(a.shape, -np.inf); since = np.zeros(a.shape); n = np.zeros(a.shape)
    for k in range(w):
        v = sposta(a, k) * segno
        m = v > best + np.abs(np.where(np.isfinite(best), best, 0)) * TOLL
        best[m] = v[m]; since[m] = k; n += ~np.isnan(v)
    since[n < minp] = np.nan
    return since


def percentile(v, giorno):
    """Posto nel giorno fra -0,5 e +0,5; vuoto = 0."""
    g = pd.Series(v).groupby(giorno)
    r = g.rank(method="average").to_numpy(); n = g.transform("count").to_numpy()
    out = (r - 1) / np.maximum(n - 1, 1) - 0.5
    out[(n <= 1) | np.isnan(v)] = 0.0
    return out


def libera():
    gc.collect()
    with contextlib.suppress(Exception):
        ctypes.CDLL("libc.so.6").malloc_trim(0)


def costruisci(dati, diario=print):
    """dati = lista di leggi_dati(): viene svuotata, così le tavole lunghe si liberano prima delle misure."""
    base = prepara(dati, diario); libera()
    return misure_da(base, diario)


def prepara(dati, diario):
    p, h, vix, nomi, simb = dati; dati.clear()
    t0 = time.time()
    p = p[p.dollari > 0]
    p = p.sort_values(["col", "data"], ignore_index=True); libera()
    diario(f"serie corrette con rettifiche: {correggi_serie(p, simb)}")
    cal = np.sort(p.data.unique()); T = len(cal)
    p["t"] = np.searchsorted(cal, p.data.to_numpy()).astype(np.int32)
    p["n_prima"] = p.groupby("col", sort=False).cumcount()
    nn = nomi.to_dict()
    sempre = np.array([bool(PROVA.match(x)) or bool(FONDO.search(str(nn.get(x, "")))) for x in simb])
    ibo = np.flatnonzero(simb == "IBO")
    fuori = sempre[p.simbolo.to_numpy()] | (p.simbolo.isin(ibo) & (p.data < "2019-01-01")).to_numpy()
    p = p[~fuori].reset_index(drop=True)
    g = p.groupby("col", sort=False)
    med = g.dollari.rolling(63, min_periods=20).median().reset_index(level=0, drop=True).sort_index()
    cnt = g.dollari.rolling(63, min_periods=1).count().reset_index(level=0, drop=True).sort_index()
    p["med"] = med.where(cnt >= 50)
    p["med_prima"] = med.groupby(p.col, sort=False).shift(1)
    p["r"] = p.c_a / g.c_a.shift(1) - 1
    # mercato m_t
    mm = p.loc[(g.c_r.shift(1) >= 5) & p.med_prima.notna() & p.r.notna(), ["t", "med_prima", "r", "col"]]
    mm = mm.sort_values(["t", "med_prima", "col"], ascending=[True, False, True])
    mm = mm[mm.groupby("t").cumcount() < 1000]
    m = mm.r.clip(-0.9, 3).groupby(mm.t).mean().reindex(range(T)).to_numpy()
    # universo del mese dopo
    mese_t = pd.PeriodIndex(cal, freq="M")
    fine = pd.Series(cal).groupby(mese_t).max().to_numpy()
    u = p[p.data.isin(fine) & (p.c_r >= 5) & (p.n_prima >= 252) & p.med.notna()].copy()
    u = u.sort_values(["data", "med", "col"], ascending=[True, False, True])
    u["posto"] = u.groupby("data").cumcount()
    u = u[u.posto < 1000]
    u["mese"] = u.data.dt.to_period("M") + 1
    cols = np.sort(u.col.unique()); N = len(cols); J = {c: j for j, c in enumerate(cols)}
    mesi = mese_t.unique()
    U = np.zeros((T, N), bool); LIQ = np.zeros((T, N), bool)
    for mese, x in u.groupby("mese"):
        righe_t = np.where(mese_t == mese)[0]
        if len(righe_t) == 0:
            continue
        jj = np.array([J[c] for c in x.col]); U[np.ix_(righe_t, jj)] = True
        LIQ[np.ix_(righe_t, jj[x.posto.to_numpy() < 100])] = True
    p = p[p.col.isin(J)].copy()
    p["j"] = p.col.map(J).astype(np.int32)
    p["k"] = p.groupby("col", sort=False).cumcount()
    del g, med, cnt, mm, u
    h = h.assign(simbolo=pd.Index(simb).get_indexer(h.simbolo.astype(str)).astype(np.int32))
    p = p.merge(h.rename(columns={"c_r": "c2", "c_a": "ch"}), on=["simbolo", "data"], how="left", sort=False)
    ok = (p.c_r / p.c2 - 1).abs() < 0.01
    for a, b in (("H", "h_a"), ("L", "l_a"), ("VW", "vw_a")):
        p[a] = (p.c_a * p[b] / p.ch).where(ok & (p.ch > 0) & (p[b] > 0))
    K = int(p.k.max()) + 1
    kk, jj = p.k.to_numpy(), p.j.to_numpy()

    def comp(v):
        a = np.full((K, N), np.nan); a[kk, jj] = v
        return a
    o_, c_, cr_, d_, H_, L_, VW_ = (comp(p[x].to_numpy(float)) for x in ("o_a", "c_a", "c_r", "dollari", "H", "L", "VW"))
    TP = np.full((K, N), -1, np.int64); TP[kk, jj] = p.t.to_numpy()
    simboli = simb[p.groupby("j").simbolo.first().to_numpy()]
    return dict(t0=t0, cal=cal, T=T, cols=cols, N=N, K=K, o_=o_, c_=c_, cr_=cr_, d_=d_, H_=H_, L_=L_, VW_=VW_, TP=TP, simboli=simboli, m=m, U=U, LIQ=LIQ, vix=vix)


def misure_da(base, diario):
    t0, cal, T, cols, N, K, o_, c_, cr_, d_, H_, L_, VW_, TP, simboli, m, U, LIQ, vix = base.values()
    barra = TP >= 0

    def griglia(a):
        g_ = np.full((T, N), np.nan); g_[TP[barra], np.nonzero(barra)[1]] = a[barra]
        return g_
    IDX = np.full((T, N), -1, np.int32); IDX[TP[barra], np.nonzero(barra)[1]] = np.nonzero(barra)[0]
    # righe: sedute t % 5 == 0, universo del mese, barra quel giorno
    sel = np.zeros((T, N), bool); sel[::5] = True; sel &= U & (IDX >= 0)
    rt, rj = np.nonzero(sel); ri = IDX[rt, rj]; R = len(rt)
    diario(f"universo: {N} serie, righe a passo 5: {R}, barre compatte {K}x{N}, {time.time() - t0:.0f}s")

    F = pd.DataFrame
    c, o, cr, d, H, L, VW = map(F, (c_, o_, cr_, d_, H_, L_, VW_))
    c1 = c.shift(1); r = c / c1 - 1; n = o / c1 - 1; gg = c / o - 1; v = d / c
    mk = F(np.where(barra, m[np.where(barra, TP, 0)], np.nan))
    mk_r = mk.where(r.notna())
    rm = r.where(mk_r.notna())
    b = roll(rm, 252, 60).cov(mk_r, pairwise=False) / roll(mk_r, 252, 60).var()
    b = b.replace([np.inf, -np.inf], np.nan)
    e = r - b * mk

    nomi_m = []; X = np.zeros((R, 464), np.float16); grezze = {}

    def metti(nome_m, valori):
        vv = np.asarray(valori, float); vv = np.where(np.isfinite(vv), np.round(vv, 9), np.nan)        # 9 decimali: il rumore di calcolo non fa il posto
        VUOTI[nome_m] = float(np.isnan(vv).mean()); X[:, len(nomi_m)] = percentile(vv, rt); nomi_m.append(nome_m)

    def mc(nome_m, df):
        metti(nome_m, df.to_numpy()[ri, rj] if isinstance(df, pd.DataFrame) else df[ri, rj])

    # A1
    for w in W10:
        mc(f"ret{w}", c / c.shift(w) - 1); mc(f"se{w}", roll(e, w).sum()); mc(f"sn{w}", roll(n, w).sum()); mc(f"sg{w}", roll(gg, w).sum())
    # A2
    HL = H - L
    pos = (r > 0).astype(float).where(r.notna())
    hlc, cl, cvw = HL / c, ((c - L) / HL).replace([np.inf, -np.inf], np.nan), c / VW - 1
    for w in W7F:
        mx, mn = roll(c, w).max(), roll(c, w).min()
        hh, ll = roll(H, w).max(), roll(L, w).min()
        mc(f"sdr{w}", roll(r, w).std()); mc(f"sde{w}", roll(e, w).std()); mc(f"maxr{w}", roll(r, w).max()); mc(f"minr{w}", roll(r, w).min())
        mc(f"skew{w}", roll(r, w).skew()); mc(f"quota{w}", roll(pos, w).mean()); mc(f"dmax{w}", c / mx - 1); mc(f"dmin{w}", c / mn - 1)
        mc(f"pos{w}", (c - ll) / (hh - ll)); mc(f"hlc{w}", roll(hlc, w).mean()); mc(f"cl{w}", roll(cl, w).mean()); mc(f"cvw{w}", roll(cvw, w).mean())
    d252 = roll(d, 252).mean()
    for w in [5, 10, 21, 42, 63, 126]:
        mc(f"lndW{w}", np.log(roll(d, w).mean() / d252))
    illiq = r.abs() / d * 1e9
    for w in W7F:
        mc(f"illiq{w}", np.log(roll(illiq, w).mean()))
    ld = np.log(d / d.shift(1))
    for w in W7F:
        mc(f"crd{w}", roll(r, w).corr(ld, pairwise=False).clip(-1, 1))
    r1 = r.shift(1)
    for w in [10, 21, 42, 63, 126, 252]:
        mc(f"ac{w}", roll(r, w).corr(r1, pairwise=False).clip(-1, 1))
    for w in [21, 42, 63, 126, 252]:
        mc(f"beta{w}", roll(rm, w).cov(mk_r, pairwise=False) / roll(mk_r, w).var())
    for w in W7F:
        mc(f"ng{w}", roll(n, w).std() / roll(gg, w).std())
    assert len(nomi_m) == 162, len(nomi_m)
    del HL, pos, hlc, cl, cvw, d252, illiq, ld, r1, mx, mn, hh, ll; libera()
    hlc, cl, cvw = (H - L) / c, ((c - L) / (H - L)).replace([np.inf, -np.inf], np.nan), c / VW - 1
    HL = H - L; d252 = roll(d, 252).mean()
    diario(f"misure A fatte, {time.time() - t0:.0f}s")

    # B
    tp = (H + L + c) / 3
    diff = c - c1
    H1, L1 = H.shift(1), L.shift(1)
    tr = F(np.maximum(np.maximum(H_ - L_, np.abs(H_ - c1.to_numpy())), np.abs(L_ - c1.to_numpy())))
    su, giu = H - H1, L1 - L
    soglia = c1.abs() * TOLL            # due mosse uguali al centesimo non devono decidersi per l'arrotondamento
    su = su.mask(su.abs() <= soglia, 0.0); giu = giu.mask(giu.abs() <= soglia, 0.0)
    pdm = su.where((su - giu > soglia) & (su > 0), 0.0).where(su.notna() & giu.notna())
    mdm = giu.where((giu - su > soglia) & (giu > 0), 0.0).where(su.notna() & giu.notna())
    tpv = tp * v; tp1 = tp.shift(1)
    mf_p = tpv.where(tp - tp1 > soglia, 0.0).where(tp.notna() & tp1.notna())
    mf_n = tpv.where(tp1 - tp > soglia, 0.0).where(tp.notna() & tp1.notna())
    mfm = (((c - L) - (H - c)) / HL).replace([np.inf, -np.inf], np.nan)
    chv = mfm * v; v_ch = v.where(mfm.notna())
    sv = np.sign(r.round(10)) * v; v_r = v.where(r.notna())
    ad = diff.abs()
    for P in PB:
        mp = math.ceil(0.8 * P - 1e-9)

        def ema(a, s, x=None):
            return a.ewm(span=s, adjust=False, min_periods=math.ceil(0.8 * (x or s) - 1e-9)).mean()

        def wil(a):
            return a.ewm(alpha=1 / P, adjust=False, min_periods=mp).mean()
        up, dn = wil(diff.clip(lower=0)), wil((-diff).clip(lower=0))
        mc(f"rsi{P}", 100 * up / (up + dn))
        M = (ema(c, P) - ema(c, 3 * P)) / c
        mc(f"M{P}", M)
        s = max(2, int(math.floor(0.75 * P + 0.5)))
        mc(f"Mseg{P}", M - ema(M, s))
        sma, sd = roll(c, P).mean(), roll(c, P).std()
        mc(f"sma{P}", c / sma - 1); mc(f"ema{P}", c / ema(c, P) - 1)
        mc(f"pb{P}", (c - sma + 2 * sd) / (4 * sd)); mc(f"bw{P}", 4 * sd / sma)
        ll, hh = roll(L, P).min(), roll(H, P).max()
        kst = ((c - ll) / (hh - ll)).replace([np.inf, -np.inf], np.nan)
        mc(f"K{P}", kst); mc(f"D{P}", kst.rolling(3, min_periods=3).mean())
        stp = roll(tp, P).mean().to_numpy(); tpa = tp.to_numpy()
        acc = np.zeros((K, N)); num = np.zeros((K, N))
        for k in range(P):
            x = np.abs(sposta(tpa, k) - stp); okx = ~np.isnan(x)
            acc[okx] += x[okx]; num += okx
        mad = acc / np.where(num > 0, num, np.nan)
        mc(f"cci{P}", (tpa - stp) / (0.015 * np.where(mad > np.abs(stp) * TOLL, mad, np.nan)))
        atr = wil(tr)
        pdi, mdi = 100 * wil(pdm) / atr, 100 * wil(mdm) / atr
        dx = (100 * (pdi - mdi).abs() / (pdi + mdi)).replace([np.inf, -np.inf], np.nan)
        mc(f"adx{P}", wil(dx)); mc(f"di{P}", pdi - mdi)
        a_, b_ = roll(mf_p, P).sum(), roll(mf_n, P).sum()
        mc(f"mfi{P}", a_ / (a_ + b_))
        mc(f"ch{P}", roll(chv, P).sum() / roll(v_ch, P).sum())
        mc(f"sv{P}", roll(sv, P).sum() / roll(v_r, P).sum())
        mc(f"atr{P}", atr / c)
        au = da_estremo(H_, P + 1, 1, mp); ag = da_estremo(L_, P + 1, -1, mp)
        mc(f"aroon{P}", (ag - au) / P)
        mc(f"eff{P}", (c - c.shift(P)).abs() / roll(ad, P).sum())
    assert len(nomi_m) == 270, len(nomi_m)
    del soglia, tp, diff, H1, L1, tr, su, giu, pdm, mdm, tpv, tp1, mf_p, mf_n, mfm, chv, v_ch, sv, v_r, ad, up, dn, M, sma, sd, ll, hh, kst, stp, tpa, mad, acc, num, x, okx, atr, pdi, mdi, dx, a_, b_, au, ag
    libera()
    diario(f"misure B fatte, {time.time() - t0:.0f}s")

    # C
    mc("notte", n); mc("giorno", gg); mc("hl", hlc); mc("clv", cl); mc("corpo", (c - o).abs() / HL)
    mc("vrel", v / roll(v, 21).mean()); mc("cvw", cvw)
    mc("ombra_alta", (H - np.maximum(o_, c_)) / c); mc("ombra_bassa", (np.minimum(o_, c_) - L) / c)
    mc("dalmax", da_estremo(c_, 252, 1, 202) / 252); mc("dalmin", da_estremo(c_, 252, -1, 202) / 252)
    mc("lnc", np.log(cr)); mc("lnd", np.log(roll(d, 63).median()))
    mc("storia", np.where(barra, np.minimum(np.arange(K)[:, None] + 1, 2000), np.nan))
    sd63r = roll(r, 63).std()
    mc("r_sd", r / sd63r); mc("e_sd", e / roll(e, 63).std())
    assert len(nomi_m) == 286, len(nomi_m)
    diario(f"misure C fatte, {time.time() - t0:.0f}s")

    # griglie per D, E e il conto
    eg = griglia(e.to_numpy())
    EW = {w: griglia(roll(e, w).sum().to_numpy()) for w in W7}
    DV = {w: griglia(np.log(roll(d, w).mean() / d252).to_numpy()) for w in W7}
    gruppo, corr_media = rete(eg, U, EW, DV, rt, rj, X, nomi_m, diario, t0)
    assert len(nomi_m) == 464, len(nomi_m)

    # E
    rg = griglia(r.to_numpy()); cg = griglia(c_)
    def quota_sopra(w):
        a = griglia((c > roll(c, w).mean()).astype(float).where(roll(c, w).mean().notna()).to_numpy())
        a = np.where(U, a, np.nan)
        return np.nanmean(a, axis=1)
    disp = pd.Series(np.nanstd(np.where(U, rg, np.nan), axis=1, ddof=1))
    ms = pd.Series(m)
    vx = vix["VIX"].reindex(vix["VIX"].index.union(cal)).ffill().reindex(cal)
    v3 = vix["VIX3M"].reindex(vix["VIX3M"].index.union(cal)).ffill().reindex(cal)
    cm = pd.Series(corr_media[0]); cd = pd.Series(corr_media[1])
    E = [roll(ms, w).sum() for w in [1, 5, 21, 63, 252]] + [roll(ms, w).std() for w in [21, 63]] + [
        pd.Series(quota_sopra(50)), pd.Series(quota_sopra(200)), disp, roll(disp, 21).mean(), cm, cd,
        pd.Series(vx.to_numpy()), pd.Series(vx.to_numpy() / v3.to_numpy()), pd.Series(vx.to_numpy() - vx.shift(5).to_numpy())]
    E = np.column_stack([np.asarray(x, float) for x in E])[rt]
    nomi_e = "m1 m5 m21 m63 m252 sdm21 sdm63 sopra50 sopra200 disp disp21 corr corr_diff vix vix_vix3m vix_diff5".split()
    assert E.shape[1] == 16

    righe = pd.DataFrame({"t": rt.astype(np.int32), "j": rj.astype(np.int32), "data": cal[rt], "simbolo": simboli[rj]})
    righe["b"] = b.to_numpy()[ri, rj]; righe["sd63"] = sd63r.to_numpy()[ri, rj]
    righe["gruppo"] = gruppo.astype(np.int16)
    righe["r"] = r.to_numpy()[ri, rj]; righe["rmin"] = (L / c1 - 1).to_numpy()[ri, rj]
    conto = dict(cal=cal, cols=cols, simboli=simboli.astype(str), o=griglia(o_), c=cg, cr=griglia(cr_), d=griglia(d_), U=U, LIQ=LIQ, m=m)
    return X, E, righe, nomi_m, nomi_e, conto


def rete(eg, U, EW, DV, rt, rj, X, nomi_m, diario, t0):
    """Misure D (178): si ricostruisce quando t % 21 == 0 e vale fino alla ricostruzione dopo."""
    T, N = eg.shape; R = len(rt)
    inizio = len(nomi_m)
    Y = np.full((R, 178), np.nan); nomi_d = []
    gruppo = np.full(R, -1)
    cm = np.full(T, np.nan); cd = np.full(T, np.nan)
    storia = []
    ricostruzioni = [q for q in range(0, T, 21) if q >= 252 and U[q].any()]
    for nr, q in enumerate(ricostruzioni):
        fine = ricostruzioni[nr + 1] if nr + 1 < len(ricostruzioni) else T
        finestra = eg[q - 249:q + 1]
        M = np.where(U[q] & (np.isfinite(finestra).sum(0) >= 150))[0]; n = len(M)
        w_ = finestra[:, M]
        mu, sg = np.nanmean(w_, 0), np.nanstd(w_, 0)
        sg = np.where(sg > 0, sg, np.nan)
        Z = np.nan_to_num((w_ - mu) / sg)
        C = Z.T @ Z / 250
        Co = C.copy(); np.fill_diagonal(Co, -np.inf)
        gem = np.argsort(-Co, axis=1, kind="stable")[:, :20]
        righe_i = np.arange(n)[:, None]

        def pesi(idx, val):
            W = np.zeros((n, n)); val = np.maximum(val, 0)
            s = val.sum(1, keepdims=True)
            W[righe_i, idx] = val / np.where(s > 0, s, 1)
            return W
        Wg = pesi(gem, C[righe_i, gem])
        lam, V = np.linalg.eigh(C); V = V[:, ::-1]

        def km(Vx, k):
            nr_ = np.linalg.norm(Vx, axis=1, keepdims=True)
            return KMeans(k, n_init=10, random_state=368).fit_predict(Vx / np.where(nr_ > 0, nr_, 1))
        etich = {k: km(V[:, 1:k + 1], k) for k in (10, 50)}
        # guida e ritardo
        Lk = []
        for k in range(1, 6):
            A_ = Z[:250 - k].T @ Z[k:] / (250 - k); np.fill_diagonal(A_, 0); Lk.append(A_)
        Pp, Pn = [], []
        for A_ in Lk:
            B = A_.T.copy(); np.fill_diagonal(B, -np.inf)
            idx = np.argsort(-B, axis=1, kind="stable")[:, :20]
            Pp.append(pesi(idx, A_.T[righe_i, idx]))
            B = A_.T.copy(); np.fill_diagonal(B, np.inf)
            idx = np.argsort(B, axis=1, kind="stable")[:, :20]
            Pn.append(pesi(idx, -A_.T[righe_i, idx]))
        Mm = sum(Lk) / 5; A = Mm - Mm.T
        guida = A.sum(1) / (n - 1)
        B = A.T.copy(); np.fill_diagonal(B, -np.inf)
        idx = np.argsort(-B, axis=1, kind="stable")[:, :20]; Wguidano = pesi(idx, A.T[righe_i, idx])
        B = A.copy(); np.fill_diagonal(B, -np.inf)
        idx = np.argsort(-B, axis=1, kind="stable")[:, :20]; Wguidati = pesi(idx, A[righe_i, idx])
        lh, Vh = np.linalg.eigh(1j * A)
        ord_ = np.argsort(-np.abs(lh), kind="stable")[:10]
        gl = km(np.hstack([Vh[:, ord_].real, Vh[:, ord_].imag]), 10)
        Og = np.eye(10)[gl]                                   # n x 10
        tot = Og.sum(0)
        Fm = (Og.T @ A @ Og) / np.maximum(np.outer(tot, tot), 1)
        Fp = np.maximum(Fm, 0)                                # Fp[a, b]
        # posto nella rete
        media_c = (C.sum(1) - np.diag(C)) / (n - 1)
        media20 = np.sort(Co, axis=1)[:, -20:].mean(1)
        liste = np.bincount(gem.ravel(), minlength=n) / 20
        v1 = V[:, 0] * (1 if V[:, 0].sum() >= 0 else -1)
        gem_col = {int(M[i]): set(M[gem[i]].tolist()) for i in range(n)}
        dim10 = np.bincount(etich[10], minlength=10)[etich[10]]
        dim50 = np.bincount(etich[50], minlength=50)[etich[50]]
        mc_ = np.full(N, np.nan); mc_[M] = media_c
        m20 = np.full(N, np.nan); m20[M] = media20
        corr_tutte = (C.sum() - np.trace(C)) / (n * (n - 1))
        prima12 = storia[nr - 12] if nr >= 12 else None
        prima1 = storia[nr - 1] if nr >= 1 else None
        d4 = [media_c, media_c - (prima12["mc"][M] if prima12 else np.nan), media20,
              media20 - (prima12["m20"][M] if prima12 else np.nan), liste, v1,
              np.array([len(gem_col[int(x)] & prima1["gem"][int(x)]) / 20 if prima1 and int(x) in prima1["gem"] else np.nan for x in M]),
              dim10.astype(float), dim50.astype(float)]
        storia.append(dict(mc=mc_, m20=m20, gem=gem_col, corr=corr_tutte))
        cm[q:fine] = corr_tutte
        if prima12:
            cd[q:fine] = corr_tutte - prima12["corr"]
        # movimenti comuni sulle sedute da q-62 a fine-1
        a0 = q - 62
        xs = np.nan_to_num(eg[a0:fine][:, M] / sg)
        comune = {K: (xs @ V[:, :K]) @ V[:, :K].T * np.nan_to_num(sg) for K in (3, 10, 30)}
        cum = {K: np.vstack([np.zeros(n), np.cumsum(comune[K], 0)]) for K in comune}
        spiegata = {}
        for K in comune:
            res = w_ - (np.nan_to_num(w_ / sg) @ V[:, :K]) @ V[:, :K].T * np.nan_to_num(sg)      # sulle 250 righe della rete
            spiegata[K] = 1 - np.nanvar(res, 0) / np.nanvar(w_, 0)
        pos_col = np.full(N, -1); pos_col[M] = np.arange(n)
        for t in range(q + (-q % 5), fine, 5):
            ar, br = np.searchsorted(rt, t), np.searchsorted(rt, t, side="right")
            if br == ar:
                continue
            ii = pos_col[rj[ar:br]]; in_rete = ii >= 0
            righe_r = np.arange(ar, br)[in_rete]; ii = ii[in_rete]
            if len(ii) == 0:
                continue
            col_out = []; nomi_d = []

            def out(nome, v):
                col_out.append(v); nomi_d.append(nome)

            def media_pesata(W, x):
                ok = np.isfinite(x); den = W @ ok.astype(float)
                return np.where(den > 1e-12, (W @ np.where(ok, x, 0)) / np.where(den > 1e-12, den, 1), np.nan)
            ew = {w: EW[w][t, M] for w in W7}; dv = {w: DV[w][t, M] for w in W7}
            for w in W7:                                      # D1
                media = media_pesata(Wg, ew[w])
                quad = media_pesata(Wg, ew[w] ** 2)
                out(f"gem_m{w}", media); out(f"gem_meno{w}", ew[w] - media)
                out(f"gem_sd{w}", np.sqrt(np.maximum(quad - media ** 2, 0))); out(f"gem_dv{w}", media_pesata(Wg, dv[w]))
            for k in (10, 50):                                # D2
                lab = etich[k]; O = np.eye(k)[lab]
                for w in W7:
                    x = ew[w]; ok = np.isfinite(x); x0 = np.where(ok, x, 0)
                    som = (O.T @ x0)[lab]; num = (O.T @ ok.astype(float))[lab]
                    altri = np.where(num - ok > 0, (som - x0) / np.maximum(num - ok, 1), np.nan)
                    out(f"g{k}_altri{w}", altri); out(f"g{k}_meno{w}", x - altri)
                    rk = pd.Series(x).groupby(lab).rank().to_numpy()
                    out(f"g{k}_posto{w}", np.where(num > 1, (rk - 1) / np.maximum(num - 1, 1), np.nan))
                    out(f"g{k}_su{w}", np.where(num > 0, (O.T @ (x0 > 0).astype(float))[lab] / np.maximum(num, 1), np.nan))
                    y = dv[w]; oy = np.isfinite(y)
                    ny = (O.T @ oy.astype(float))[lab]
                    out(f"g{k}_dv{w}", np.where(ny > 0, (O.T @ np.where(oy, y, 0))[lab] / np.maximum(ny, 1), np.nan))
            for segno, PP in (("su", Pp), ("giu", Pn)):       # D3
                for k in range(1, 6):
                    out(f"spinta_{segno}{k}", media_pesata(PP[k - 1], eg[t - k + 1, M]))
            out("guida", guida)
            for nome, WW in (("guidano", Wguidano), ("guidati", Wguidati)):
                for w in [1, 2, 3, 5, 10, 21]:
                    out(f"{nome}{w}", media_pesata(WW, ew[w]))
            for w in (1, 5):
                x = ew[w]; ok = np.isfinite(x)
                med_g = (Og.T @ np.where(ok, x, 0)) / np.maximum(Og.T @ ok.astype(float), 1)
                ha = (Og.T @ ok.astype(float)) > 0
                den = (Fp * ha[:, None]).sum(0); num = (Fp * (med_g * ha)[:, None]).sum(0)
                out(f"gruppi_guida{w}", np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)[gl])
            out("gruppo_anticipo", Fm.mean(1)[gl])
            for nome, v in zip("cm cm_diff c20 c20_diff liste v1 stessi dim10 dim50".split(), d4):   # D4
                out(nome, v)
            for K in (3, 10, 30):                             # D5
                for w in W7:
                    s = cum[K][t + 1 - a0] - cum[K][t + 1 - a0 - w]
                    ok = np.isfinite(ew[w])
                    out(f"com{K}_{w}", np.where(ok, s, np.nan)); out(f"res{K}_{w}", ew[w] - s)
                out(f"spiegata{K}", spiegata[K])
            assert len(col_out) == 178, len(col_out)
            Y[righe_r] = np.column_stack(col_out)[ii]
            gruppo[righe_r] = etich[10][ii]
            nomi_finali = nomi_d
        if nr % 20 == 0:
            diario(f"  rete {nr + 1}/{len(ricostruzioni)} (t={q}, titoli {n}), {time.time() - t0:.0f}s")
    for k, nome in enumerate(nomi_finali):
        v = np.where(np.isfinite(Y[:, k]), np.round(Y[:, k], 9), np.nan); VUOTI[nome] = float(np.isnan(v).mean())
        X[:, inizio + k] = percentile(v, rt); nomi_m.append(nome)
    diario(f"misure D fatte, {time.time() - t0:.0f}s")
    return gruppo, (cm, cd)


def obiettivi(righe, conto):
    """R_H, y_H e seduta di uscita. Usa il futuro: sta fuori dalle misure."""
    o, c, cal = conto["o"], conto["c"], conto["cal"]
    T, N = o.shape
    barre = [np.flatnonzero(np.isfinite(c[:, j])) for j in range(N)]
    t, j = righe.t.to_numpy(), righe.j.to_numpy()
    for H in (5, 21):
        R = np.full(len(righe), np.nan); usc = np.full(len(righe), -1)
        for jj in np.unique(j):
            w = np.flatnonzero(j == jj); bb = barre[jj]
            ie = np.searchsorted(bb, t[w] + 1); has = ie < len(bb)
            w, ie = w[has], ie[has]
            ix = np.searchsorted(bb, t[w] + 1 + H)
            dentro = ix < len(bb)
            ent = o[bb[ie], jj]
            esc = np.where(dentro, o[bb[np.minimum(ix, len(bb) - 1)], jj], c[bb[-1], jj])
            R[w] = esc / ent - 1
            usc[w] = np.where(dentro, bb[np.minimum(ix, len(bb) - 1)], bb[-1])
        righe[f"R{H}"] = R; righe[f"usc{H}"] = usc
        MH = righe.groupby("t")[f"R{H}"].transform("mean")
        z = (righe[f"R{H}"] - righe.b * MH) / (righe.sd63 * math.sqrt(H))
        z = z.replace([np.inf, -np.inf], np.nan)
        rk = z.groupby(righe.t).rank(); n = z.groupby(righe.t).transform("count")
        righe[f"y{H}"] = ((rk - 1) / (n - 1).clip(lower=1) - 0.5).where(z.notna()).astype(np.float32)
    return righe


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    X, E, righe, nomi_m, nomi_e, conto = costruisci(list(leggi_dati()), diario=lambda s: print(s, flush=True))
    righe = obiettivi(righe, conto)
    print("memoria massima GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2))
    np.save(OUT / "X.npy", X); np.save(OUT / "E.npy", E.astype(np.float32))
    righe.to_parquet(OUT / "righe.parquet", index=False)
    np.savez(OUT / "conto.npz", **conto)
    (OUT / "nomi_misure.txt").write_text("\n".join(nomi_m + nomi_e))
    print("X", X.shape, "E", E.shape, "righe", len(righe))
