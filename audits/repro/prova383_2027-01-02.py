"""Revisione della prova 383 (ricerca nei dati, dalle ore ai giorni): la ricetta B riscritta da zero, senza importare il programma della prova.

    python3 audits/repro/prova383_2027-01-02.py segnali  <cartella>            # 148 segnali, solo sulle righe che servono (modelli ogni 5 ore, decisioni ogni 4)
    python3 audits/repro/prova383_2027-01-02.py modelli  <cartella>            # alberi riallenati ogni trimestre solo sul passato
    python3 audits/repro/prova383_2027-01-02.py conto    <cartella>            # il conto, in numpy, e il confronto con le settimane consegnate
    ... con la terza parola «extra» si lavora con i dati completi (premio_extra.npy e pronti_extra.npy, da prova383_dati_completi)

Dati: `research/src/lettori.py` (fino al 31 dicembre 2024), presi da <cartella>/rif/contesto.pkl (chiave d). Tutto il resto e' scritto qui: segnali con pandas rolling, conto con vettori.
"""
import json, os, pickle, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "2")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd

cosa, D = sys.argv[1], sys.argv[2]; coda = sys.argv[3] if len(sys.argv) > 3 else ""
MIO = os.path.join(D, "mio" + ("_" + coda if coda else "")); os.makedirs(MIO, exist_ok=True)
RADICE = "/home/user/agentic_trading_system"
RIS = RADICE + "/research/programma7/risultati_trecentottantatreesima"
H0 = 24 * 40
g_ = lambda s: int(pd.Timestamp(s).value // 86_400_000_000_000)
t_ini = time.time(); dire = lambda *a: print(f"[{time.time() - t_ini:5.0f}s]", *a, flush=True)


def dati():
    c = pickle.load(open(os.path.join(D, "rif", "contesto.pkl"), "rb"))["d"]
    if coda:                                                     # «extra» = i dati completi
        c["pr"], c["vs"] = np.load(os.path.join(D, f"premio_{coda}.npy")), np.load(os.path.join(D, f"pronti_{coda}.npy"))
    return c


def mie_monete(d, quante=150):
    """Le 150 con il volume mediano piu' alto nei 30 giorni chiusi prima, tutte con 30 giorni pieni."""
    q = pd.DataFrame(d["qv"]).where(lambda x: x > 0).where(np.isfinite(d["dc"])); med = q.rolling(30, min_periods=30).median().shift(1); med = med.where(med > 0)
    pos = (-med).rank(axis=1, method="first"); return (pos <= quante).to_numpy()


def segnali(d, amm, R):
    """Rende {nome: righe R x monete}; NaN dove la moneta non e' ammessa quel giorno."""
    N = d["N"]; g = R // 24; A = amm[g]
    F = lambda x: pd.DataFrame(np.asarray(x, np.float64))
    def metti(nome, x, prima=1):                                # il valore alla fine dell'ora t-prima, visto all'apertura di t
        x = x.to_numpy() if isinstance(x, pd.DataFrame) else x; y = x[R - prima].astype(np.float32); y[~A | ~np.isfinite(y)] = np.nan; out[nome] = y
    def metti_g(nome, x):
        x = x.to_numpy() if isinstance(x, pd.DataFrame) else x; y = x[g - 1].astype(np.float32); y[~A | ~np.isfinite(y)] = np.nan; out[nome] = y
    mp = lambda n, q=1.0: max(1, int(np.ceil(n * q - 1e-9)))
    out = {}; lc, lh, ll, lo = (np.log(F(d[k])) for k in ("cl", "hi", "lo", "op")); r = lc.diff(); amO = np.repeat(amm, 24, 0)
    mk = r.where(amO).mean(axis=1)
    for n in (1, 2, 4, 8, 12, 24, 48, 72, 168, 336, 720): metti(f"r{n}", lc - lc.shift(n))
    def devst(x, n, q=1.0):
        v = x.rolling(n, min_periods=mp(n, q)); return v.std(ddof=0)
    sd168 = devst(r, 168, .95); sd = {24: devst(r, 24), 168: sd168, 720: devst(r, 720, .95)}
    for n, x in sd.items(): metti(f"vol{n}", x)
    M = pd.DataFrame(np.where(r.notna(), mk.to_numpy()[:, None], np.nan)); q = mp(720, .95); ro = lambda x: x.rolling(720, min_periods=q).mean()
    er, em = ro(r), ro(M); beta = (ro(r * M) - er * em) / (ro(M * M) - em * em); metti("beta", beta)
    # il residuo dell'ora t usa il beta noto all'apertura di t
    e = r - beta.shift(1).mul(mk, axis=0)
    for n in (4, 24, 72, 168, 720): metti(f"res{n}", e.fillna(0).rolling(n).sum())
    metti("ivol", devst(e, 168, .95)); q7 = mp(168, .95)
    m1, m2, m3 = (((r ** k).rolling(168, min_periods=q7).mean()) for k in (1, 2, 3)); metti("skew", (m3 - 3 * m1 * m2 + 2 * m1 ** 3) / sd168 ** 3); del m1, m2, m3, M, er, em
    metti("max1h", r.rolling(168, min_periods=159).max()); metti("min1h", r.rolling(168, min_periods=159).min())
    for n in (24, 72, 168, 720):
        a, b = lh.rolling(n, min_periods=int(n * .95)).max(), ll.rolling(n, min_periods=int(n * .95)).min()
        metti(f"dhi{n}", lc - a); metti(f"dlo{n}", lc - b); metti(f"pos{n}", (lc - b) / (a - b))
    amp = lh - ll; metti("rng24", amp.rolling(24, min_periods=24).mean()); metti("_a168", amp.rolling(168, min_periods=q7).mean()); out["rngr"] = out["rng24"] / out.pop("_a168")
    corpo_b, corpo_a = np.minimum(lo, lc), np.maximum(lo, lc); metti("wick", ((corpo_b - ll) - (lh - corpo_a)).rolling(24, min_periods=24).mean())
    metti("_a1", amp); out["rng1"] = out.pop("_a1") / out["vol168"]; metti("cl1", (lc - ll) / amp.where(amp > 0)); dire("prezzi")
    ecc = r.sub(mk, axis=0).fillna(0); b4 = ecc.rolling(4).sum().shift(-3).fillna(0)          # dalle t alle t+3; si usa solo di almeno 24 ore prima
    for G in (7, 20):
        s = sum(b4.shift(24 * k).fillna(0) for k in range(1, G + 1)) / G; x = s.to_numpy()[R].astype(np.float32); x[~A] = np.nan; out[f"stag{G}"] = x / out["vol168"]
    bi = d["nomi"].index("BTCUSDT"); lb = lc[bi]
    for n in (1, 4, 24): out[f"lead{n}"] = (out["beta"] * (lb - lb.shift(n)).to_numpy()[R - 1][:, None] - out[f"r{n}"]).astype(np.float32)
    del lh, ll, lo, amp, e, ecc, b4, beta, corpo_a, corpo_b, lc, r
    P = F(d["pr"]); metti("pr1", P)
    for n in (8, 24, 72, 168, 720): metti(f"pr{n}", P.rolling(n, min_periods=mp(n, .9)).mean())
    out["dpr"], out["dpr8"] = out["pr1"] - out["pr72"], out["pr8"] - out["pr72"]
    for k in (2, 3, 4): metti(f"prl{k}", P, k)
    for n in (8, 24, 72): metti(f"prmax{n}", P.rolling(n, min_periods=int(n * .95)).max()); metti(f"prmin{n}", P.rolling(n, min_periods=int(n * .95)).min())
    metti("prsd24", devst(P, 24, .9)); metti("prsd168", devst(P, 168, .9)); metti("_p5", P, 5); out["dpr1h"] = out["pr1"] - out["prl2"]; out["dpr4h"] = out["pr1"] - out.pop("_p5")
    som, qua = P.fillna(0).cumsum().to_numpy(), P.notna().cumsum().to_numpy(); da = np.where(R % 8 == 0, R - 8, R - R % 8)
    m = (som[R - 1] - som[da - 1]) / np.where(qua[R - 1] > qua[da - 1], qua[R - 1] - qua[da - 1], np.nan); x = (m + np.clip(1e-4 - m, -5e-4, 5e-4)).astype(np.float32); x[~A] = np.nan; out["fatt"] = x; del P, som, qua
    fu = F(d["fu"][:d["H"]])
    for n in (24, 72, 168, 720): metti(f"fu{n}", fu.rolling(n).sum(), 0)
    metti("fu1", fu.rolling(8).sum(), 0); del fu; dire("premio e funding")
    qv = F(d["qv"]).where(lambda x: x > 0); lq = np.log(qv); q30 = lq.rolling(30, min_periods=30).mean()
    metti_g("volu", q30); metti_g("va1", lq - q30); metti_g("va3", lq.rolling(3, min_periods=3).mean() - q30); metti_g("va7", lq.rolling(7, min_periods=7).mean() - q30)
    tr = F(d["tb"]) / qv - .5; metti_g("tk1", tr)
    for n in (3, 7, 30): metti_g(f"tk{n}", tr.rolling(n, min_periods=n).mean())
    out["dtk"] = out["tk1"] - out["tk30"]
    vs = F(d["vs"]); sp = np.log(vs.where(vs > 0) / qv); metti_g("sp1", sp); metti_g("sp7", sp.rolling(7, min_periods=7).mean()); metti_g("dsp", sp - sp.rolling(30, min_periods=27).mean())
    dc = np.log(F(d["dc"])); qz = F(d["qv"]); ass = (dc.diff().abs() / qz); metti_g("ill", np.log(ass.rolling(30, min_periods=30).mean()))
    metti_g("eta", np.log(np.maximum(F(d["dc"]).notna().cumsum(), 1)))
    v = out["vol168"]
    for n in (1, 2, 4, 8, 12, 24, 48, 72, 168, 720): out[f"z{n}"] = out[f"r{n}"] / v / np.sqrt(n)
    for n in (4, 24, 72, 168): out[f"ze{n}"] = out[f"res{n}"] / v / np.sqrt(n)
    out["vr"], out["vr2"] = out["vol24"] / v, v / out["vol720"]
    return out


VERI = ("prl2 prl3 prl4 prmax8 prmin8 prmax24 prmin24 prmax72 prmin72 prsd24 prsd168 dpr1h dpr4h fatt z1 z2 z4 z8 z12 z24 z48 z72 z168 z720 ze4 ze24 ze72 ze168 lead1 lead4 lead24 rng1 cl1 rngr "
        "stag7 stag20 vol24 vol168 vol720 beta ivol skew max1h min1h dhi24 dlo24 dhi72 dlo72 dhi168 dlo168 dhi720 dlo720 rng24 wick pr1 pr8 pr24 pr72 pr168 pr720 dpr dpr8 fu1 fu24 fu72 fu168 fu720 "
        "volu va1 va3 va7 tk1 tk3 tk7 tk30 dtk sp1 sp7 dsp ill eta vr vr2").split()
RANGHI = ("r1 r2 r4 r8 r12 r24 r48 r72 r168 r336 r720 vol24 vol168 vol720 beta res4 res24 res72 res168 res720 ivol skew max1h min1h dhi24 dlo24 pos24 dhi72 dlo72 pos72 dhi168 dlo168 pos168 dhi720 dlo720 "
          "pos720 rng24 wick pr1 pr8 pr24 pr72 pr168 pr720 dpr dpr8 fu24 fu72 fu168 fu720 fu1 volu va1 va3 va7 tk1 tk3 tk7 tk30 dtk sp1 sp7 dsp ill eta").split()


def righe(d):
    t = np.arange(H0, d["H"]); return t[(t % 5 == 0) | ((t % 4 == 0) & (t >= (g_("2021-01-01") - d["t0"]) * 24))]


def fai_segnali():
    d = dati(); amm = mie_monete(d); np.save(f"{MIO}/amm.npy", amm); R = righe(d); out = segnali(d, amm, R); A = amm[R // 24]; n = int(A.sum()); dire("righe", len(R), "casi", n)
    X = np.lib.format.open_memmap(f"{MIO}/X.npy", "w+", np.float32, (n, len(VERI) + len(RANGHI)))      # casi in fila: ora, poi moneta
    for k, s in enumerate(VERI): x = out[s][A]; x[~np.isfinite(x)] = np.nan; X[:, k] = x
    for k, s in enumerate(RANGHI):
        y = pd.DataFrame(out[s]).rank(axis=1); q = np.isfinite(out[s]).sum(1, keepdims=True); X[:, len(VERI) + k] = (((y.to_numpy() - .5) / np.maximum(q, 1)) - .5).astype(np.float32)[A]
    X.flush(); np.savez(f"{MIO}/conto.npz", R=R, **{k: out[k] for k in ("vol168", "vol24", "beta", "pr24")}); dire("segnali scritti")


def esito(d, amm, R, vol, h):
    """Rendimento da un'apertura all'apertura di h ore dopo, meno il funding pagato, meno la media pesata delle altre, in unita' di ballo."""
    op = pd.DataFrame(d["op"].astype(np.float64)); opf = op.ffill().to_numpy(); fc = np.cumsum(d["fu"][:d["H"]].astype(np.float64), 0); y = np.full((len(R), d["N"]), np.nan); ok = R + h < d["H"]; a = R[ok]
    y[ok] = opf[a + h] / opf[a] - 1 - (fc[a + h] - fc[a]); y[~amm[R // 24] | ~np.isfinite(op.to_numpy()[R])] = np.nan; b = np.isfinite(y) & np.isfinite(vol); w = np.where(b, 1 / vol, 0)
    return np.clip((y - (np.nan_to_num(y) * w).sum(1, keepdims=True) / np.maximum(w.sum(1, keepdims=True), 1e-9)) / vol / np.sqrt(h), -4, 4)


def fai_modelli():
    from sklearn.ensemble import HistGradientBoostingRegressor as Alberi
    d = dati(); amm = np.load(f"{MIO}/amm.npy"); z = np.load(f"{MIO}/conto.npz"); R, vol = z["R"], z["vol168"].astype(np.float64); A = amm[R // 24]; ora = np.repeat(R, A.sum(1)); X = np.load(f"{MIO}/X.npy", mmap_mode="r")
    Y = {h: esito(d, amm, R, vol, h)[A] for h in (8, 24)}; P = {}
    for h in (8, 24):
        for seme in (383, 1): P[h, seme] = np.full(len(ora), np.nan, np.float32)
    for q in pd.date_range("2021-01-01", "2024-10-01", freq="QS"):
        a = (g_(q) - d["t0"]) * 24; b = (g_(q + pd.DateOffset(months=3)) - d["t0"]) * 24; te = np.flatnonzero((ora >= a) & (ora < b) & (ora % 4 == 0)); Xte = X[te[0]:te[-1] + 1][te - te[0]]
        tr0 = np.flatnonzero((ora % 5 == 0) & (ora + 8 <= a)); Xtr = X[:tr0[-1] + 1][tr0]
        for h in (8, 24):
            k = (ora[tr0] + h <= a) & np.isfinite(Y[h][tr0]); x, y = Xtr[k], Y[h][tr0][k]
            for seme in (383, 1):
                m = Alberi(max_iter=150, learning_rate=.05, max_leaf_nodes=16, min_samples_leaf=1000, l2_regularization=50, max_features=.3, early_stopping=False, random_state=seme).fit(x, y); P[h, seme][te] = m.predict(Xte)
        dire(q.date(), len(tr0), "casi")
    np.savez(f"{MIO}/previsioni.npz", ora=ora, **{f"p{h}_{s}": v for (h, s), v in P.items()})


def voti_attesi(d):
    """righe x monete: il guadagno atteso della ricetta, dalle mie previsioni."""
    amm = np.load(f"{MIO}/amm.npy"); z = np.load(f"{MIO}/conto.npz"); R = z["R"]; A = amm[R // 24]; p = np.load(f"{MIO}/previsioni.npz"); V = 0.0
    for h, peso in ((8, 1.5), (24, .5)):
        for s in (383, 1):
            x = np.full(A.shape, np.nan); x[A] = p[f"p{h}_{s}"]; V = V + peso / 2 * (x - np.nanmean(x, 1, keepdims=True)) * np.sqrt(h)
    return R, V * z["vol168"].astype(np.float64), z["vol168"].astype(np.float64), z["vol24"].astype(np.float64), np.nan_to_num(z["beta"].astype(np.float64), nan=1.0)


def scatto_stimato(d):
    """Per ogni blocco di 30 giorni: la potenza di 10 piu' grande di cui i prezzi del blocco prima sono multipli, sul prezzo mediano."""
    nb_ = d["H"] // 720 + 1; S = np.zeros((nb_, d["N"]))
    for b in range(1, nb_):
        x = np.concatenate([d[k][(b - 1) * 720:b * 720].astype(np.float64) for k in ("op", "hi", "lo", "cl")])
        for j in np.flatnonzero(np.isfinite(x).sum(0) >= 200):
            y = x[np.isfinite(x[:, j]), j]
            for e in range(2, -9, -1):
                v = y / 10.0 ** e
                if (np.abs(v - np.rint(v)) < 2 * np.maximum(v * 3e-7, 1e-6)).mean() > .97: S[b, j] = 10.0 ** e / np.median(y); break
    return S


def conto(d, R, V, v7, v1, be, S, per_lato=15, leva=2.5, ogni=4, capitale=1000.0, prezzi=None, costo=None, leva_x=1.0):
    """Il conto della ricetta, scritto con i vettori. Ordine in un'ora: funding sulle posizioni di prima, decisione all'apertura, stop delle vendute, chiusura."""
    fl = json.load(open(RADICE + "/research/src/minimi_binance.json"))["filtri"]; base = [n.partition("_prima_del_")[0] for n in d["nomi"]]; N = d["N"]
    passo = np.array([fl[n]["passo"] if n in fl else 0. for n in base]); mini = np.array([fl[n]["valore_minimo"] if n in fl else 5. for n in base]); sc = np.array([1e-4 if n in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 2e-4 for n in d["nomi"]])
    op, hi, cl = (d[k].astype(np.float64) for k in ("op", "hi", "cl")); ex = op if prezzi is None else prezzi; fu = d["fu"].astype(np.float64); ha = np.isfinite(op); ultima = np.where(ha.any(0), d["H"] - 1 - ha[::-1].argmax(0), -1)
    a = (g_("2021-01-01") - d["t0"]) * 24; riga = {int(t): k for k, t in enumerate(R)}; q = np.zeros(N); cassa = float(capitale); val = np.full(N, np.nan); rif = np.full(N, np.nan); fermo = np.zeros(N); eq = np.full(d["H"], float(capitale)); ordini = 0; volte = np.zeros(d["H"])
    Vn = np.fmax(v7, v1); med = np.nanmedian(v1, 1); med = np.where(np.isfinite(med), med, .01)
    for t in range(a, d["H"]):
        su = ha[t]; p = np.where(su, ex[t], val); f = fu[t]
        pa = (q != 0) & (f != 0); cassa -= float((q[pa] * p[pa] * f[pa]).sum())
        if t % ogni == 0:
            k = riga[t]; E = cassa + float((q[q != 0] * p[q != 0]).sum()); w = np.zeros(N); x = V[k]; VO = Vn[k]; buona = np.isfinite(x) & su & np.isfinite(VO); n = int(buona.sum()); pena = 4 * S[t // 720]
            if n >= 15:
                m = min(per_lato, n // 3); cc = np.flatnonzero(buona); su_ = x[cc] + np.where(q[cc] > 0, .005, -pena[cc]); L = cc[np.argsort(-su_, kind="stable")[:m]]
                gi = cc[~np.isin(cc, L) & (fermo[cc] <= t)]; gv = -x[gi] + np.where(q[gi] < 0, .005, -pena[gi]); W = gi[np.argsort(-gv, kind="stable")[:m]]
                inv = 1 / np.maximum(VO, .003); b_ = [max(float((inv[s] * be[k][s]).sum() / inv[s].sum()), .3) for s in (L, W)]; lev = leva * leva_x * min(1.0, .015 / med[k]); quota = (b_[1] / (b_[0] + b_[1]), b_[0] / (b_[0] + b_[1]))
                for s, segno, qu in ((L, 1, quota[0]), (W, -1, quota[1])): w[s] = segno * np.minimum(inv[s] / inv[s].sum(), .12) * lev * qu
            rif[su] = p[su]; voglio = np.where(su, w * E / np.where(su, p, 1), 0.0); ferme = (w * q > 0) & (np.abs(w - q * np.where(su, p, 0) / E) < .02); pas = np.where(passo > 0, passo, 1.0)
            voglio = np.where(passo > 0, np.sign(voglio) * np.floor(np.round(np.abs(voglio) / pas, 9)) * pas, voglio)
            dq = np.where(su & ~ferme & ((w != 0) | (q != 0)), voglio - q, 0.0)
            # chi cambia verso prima chiude; riduzioni e aperture sotto il valore minimo non partono, le chiusure si'
            chiude = su & ~ferme & (q != 0) & ((w == 0) | (voglio * q <= 0)); d1 = np.where(chiude, -q, np.where((dq * q < 0) & ~chiude, dq, 0.0)); d1 = np.where(~chiude & (np.abs(d1) * np.where(su, p, 0) < mini), 0.0, d1)
            q1 = q + d1; d2 = np.where(su & ~ferme & (voglio * q1 >= 0) & (np.abs(voglio) > np.abs(q1)), voglio - q1, 0.0); d2 = np.where(np.abs(d2) * np.where(su, p, 0) < mini, 0.0, d2)
            for dd in (d1, d2):
                i = np.flatnonzero(dd); s = sc[i] if costo is None else costo(t, i, dd[i]); px = p[i] * (1 + s * np.sign(dd[i])); cassa -= float((dd[i] * px).sum() + (np.abs(dd[i]) * px).sum() * .0005); q[i] += dd[i]; ordini += len(i)
            q[np.abs(q) * np.where(su, p, 1) < 1e-6] = 0.0
        sale = su & (q < 0) & (hi[t] >= rif * 1.3)
        for j in np.flatnonzero(sale): px = max(rif[j] * 1.3, op[t, j]) * (1 + sc[j]); cassa += q[j] * px - abs(q[j]) * px * .0005; q[j] = 0; fermo[j] = t + 24; ordini += 1
        finita = (q != 0) & ~su & (ultima < t)
        for j in np.flatnonzero(finita): px = val[j] * (1 - sc[j] * np.sign(q[j])); cassa += q[j] * px - abs(q[j]) * px * .0005; q[j] = 0; ordini += 1
        val = np.where(su, cl[t], val); i = q != 0; eq[t] = cassa + float((q[i] * val[i]).sum()); volte[t] = float(np.abs(q[i] * val[i]).sum()) / eq[t]
    e = eq[a:].reshape(-1, 24)[:, -1]; gg = e / np.r_[capitale, e[:-1]] - 1; gg[-1] -= volte[-1] * .0007
    return pd.Series(gg, index=np.arange(a // 24, d["G"]) + d["t0"]), eq[a:], ordini


def a_settimane(gg):
    x = gg[(gg.index >= 18631)]; k = (x.index.to_numpy() - 18631) // 7; w = (1 + x).groupby(k).prod() - 1; n = x.groupby(k).size(); w = w[n == 7]; w.index = 18631 + 7 * w.index; return w


def t_robusto(w, L=4):
    x = np.asarray(w, float); m = x.mean(); x = x - m; n = len(x); v = x @ x / n + 2 * sum((1 - k / (L + 1)) * (x[k:] @ x[:-k]) / n for k in range(1, L + 1)); return m / np.sqrt(v / n)


def riga_(gg, eq):
    an = pd.to_datetime(gg.index, unit="D").year; w = a_settimane(gg); pk = np.maximum.accumulate(eq)
    return dict(somma={int(y): round(float(x.sum()), 4) for y, x in gg.groupby(an)}, discesa=round(float(1 - (eq / pk).min()), 4), t=round(t_robusto(w), 2), t_2324=round(t_robusto(w[w.index >= 19359]), 2))


def fai_conto():
    d = dati(); R, V, v7, v1, be = voti_attesi(d); S = scatto_stimato(d); np.save(f"{MIO}/scatto.npy", S); gg, eq, n = conto(d, R, V, v7, v1, be, S); w = a_settimane(gg); w.to_csv(f"{MIO}/settimane_B.csv"); gg.to_csv(f"{MIO}/giorni_B.csv")
    c = pd.read_csv(f"{RADICE}/audits/repro/prova383_completi/completi_settimane_B.csv" if coda == "extra" else f"{RIS}/settimane_B.csv", index_col=0)["netto"]; x = w.to_numpy() - c.to_numpy(); dire("ordini", n, riga_(gg, eq)); dire("settimane mie", len(w), "consegnate", len(c), "scarto massimo", np.abs(x).max(), "mediano", np.median(np.abs(x)), "correlazione", np.corrcoef(w, c)[0, 1])


if __name__ == "__main__":
    {"segnali": fai_segnali, "modelli": fai_modelli, "conto": fai_conto}[cosa]()
