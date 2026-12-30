"""Passo 13: rimescolamenti miei (altro seme, piu' giri, anche scorrimento circolare), ripescaggio a blocchi, misure, sedute minime, chiusura del 5/12/2018. Uso: python3 13_caso_e_misure.py <yahoo> <giri>"""
import sys; sys.dont_write_bytecode = True
import importlib.util
import motore as m, pandas as pd, numpy as np
from scipy import stats
Y, GIRI = sys.argv[1], int(sys.argv[2]); sys.argv = ["x", Y, "/nessuna"]
sp = importlib.util.spec_from_file_location("st", str(m.Path(__file__).parent / "09_stime.py")); st = importlib.util.module_from_spec(sp); sp.loader.exec_module(st)
sys.path.insert(0, "/home/user/agentic_trading_system"); from stock.ricerca.prova_018.conto import sharpe_corretto
g, A, C, K, dv = m.prezzi(Y); su = m.stato(g); spy = m.spy_tenuto(Y, g, A.SPY.iloc[0]); c = m.contanti(g)
P = {"V1": ((.9, .1, 0), (1, 0, 0)), "V2": ((.8, .2, 0), (1, 0, 0)), "V3": ((0, .3, 0), (0, 0, .3))}
def p2b(y, vs, n_v=3):
    n, N = m.nw(y); d = [q for q in vs if abs(q * (N / 252) ** .5) <= 3]; d = d if len(d) >= 2 else vs
    return sharpe_corretto(m.sh(y), min(n, N), stats.skew(y, bias=False), stats.kurtosis(y, bias=False) + 3, d, n_v)
def tutto(s, vv=("V1", "V2", "V3")): return {v: m.conto(g, A, C, K, dv, s, *P[v])[0] for v in vv}
S = tutto(su); a, n, vs, y = m.prob(S, spy, c); x = S["V1"] - c; ne, N = m.nw(x); nd, _ = m.nw(y)
print("2a", round(a, 4), "2b", round(p2b(y, vs), 4), "2b senza sconto", round(m.psr(m.sh(y), nd, y), 4), "| Sharpe differenze", [round(q, 3) for q in vs], "| giorni efficaci V1", ne, "differenza", nd, "di", N, "| t robusto", round(m.sh(x) * (min(ne, N) / 252) ** .5, 3), "t semplice", round(m.sh(x) * (N / 252) ** .5, 3))
print("t della differenza V1-SPY (robusto)", round(m.sh(y) * (nd / 252) ** .5, 2), "| anni oltre gli interessi (somma)", (x.groupby(x.index.year).sum() * 100).round(1).to_dict())
r = S["V1"]; e = np.cumprod(1 + r); pk = e.cummax(); sotto = (e < pk).to_numpy(); L = mx = 0
for q in sotto: L = L + 1 if q else 0; mx = max(mx, L)
es = np.cumprod(1 + spy); L = mxs = 0
for q in (es < es.cummax()).to_numpy(): L = L + 1 if q else 0; mxs = max(mxs, L)
print("V1: Sortino", round(r.mean() / np.sqrt((np.minimum(r, 0) ** 2).mean()) * 252 ** .5, 2), "SPY", round(spy.mean() / np.sqrt((np.minimum(spy, 0) ** 2).mean()) * 252 ** .5, 2), "| discesa piu' lunga sedute V1", mx, "SPY", mxs, "| minimo V1", e.index[(e / pk - 1).argmin()].date(), "| esposizione VIXY", f"{su.mean():.1%} dei giorni")
# quota massima di VIXY
q = 1.0; W = []; w = np.array([1.0, 0.0])
for i in range(len(g)):
    if i and (su[i] != su[i-1] or g[i].month != g[i-1].month):
        w = np.array([.9, .1]) if su[i] else np.array([1.0, 0]); b = np.array([C.SPY.iloc[i] / A.SPY.iloc[i], C.VIXY.iloc[i] / A.VIXY.iloc[i]])
    elif i: b = np.array([1 + spy.iloc[i], C.VIXY.iloc[i] / (C.VIXY.iloc[i-1] / K.VIXY.iloc[i])])
    else: b = np.ones(2)
    w = w * b; w = w / w.sum(); W.append(w[1])
print("quota di VIXY: massima", round(max(W), 3), g[int(np.argmax(W))].date())
# ripescaggio a blocchi appaiato
rng = np.random.default_rng(7); D = np.column_stack([S["V1"], S["V2"], spy, c]); T = len(D); Z = []
for bl in (20, 60):
    z = []
    for _ in range(3000):
        i = (rng.integers(0, T, T // bl + 1)[:, None] + np.arange(bl)).ravel()[:T] % T; d = D[i]; ee = d - d[:, 3:4]; s = ee[:, :3].mean(0) / ee[:, :3].std(0); L_ = np.log1p(d[:, :3]).sum(0); z.append((s[0] > s[2], L_[0] > L_[2], s[1] > s[2], L_[1] > L_[2]))
    print(f"ripescaggio a blocchi di {bl}: V1 Sharpe sopra SPY {np.mean([q[0] for q in z]):.3f}, V1 rende di piu' {np.mean([q[1] for q in z]):.3f} | V2 {np.mean([q[2] for q in z]):.3f} {np.mean([q[3] for q in z]):.3f}")
# rimescolamenti
def mescola(rng):
    b = np.diff(np.flatnonzero(np.r_[True, su[1:] != su[:-1], True])); d = su[0]; uno = [q for i, q in enumerate(b) if (i % 2 == 0) == d]; E = len(uno); lib = T - su.sum() - (E - 1)
    tagli = np.sort(rng.integers(0, lib + 1, E)); sp_ = np.diff(np.r_[0, tagli]); o = np.zeros(T, bool); i = 0
    for k, l in enumerate(rng.permutation(uno)): i += sp_[k] + (k > 0); o[i:i + l] = True; i += l
    assert o.sum() == su.sum(); return o
z1 = m.mis(S["V1"])
for nome in ("episodi a caso", "scorrimento circolare"):
    R = []
    for i in range(GIRI):
        s = mescola(rng) if nome[0] == "e" else np.roll(su, int(rng.integers(60, T - 60)))
        Q = tutto(s); aa, _, v_, yy = m.prob(Q, spy, c); q = m.mis(Q["V1"]); c1 = q["tot"] > m.mis(spy)["tot"] and q["disc"] >= m.mis(spy)["disc"]; R.append((q["tot"], c1, aa, p2b(yy, v_)))
    R = np.array(R, float); print(nome, GIRI, "giri: totale sopra V1", (R[:, 0] >= z1["tot"]).mean(), "| condizione 1", R[:, 1].mean(), "| 2a>=0,80", (R[:, 2] >= .8).mean(), "| 2b>=0,80", (R[:, 3] >= .8).mean(), "| criterio 1+2", ((R[:, 1] > 0) & (R[:, 2] >= .8) & (R[:, 3] >= .8)).mean(), "| 2b sopra quello di V1", (R[:, 3] >= p2b(y, vs)).mean(), "| mediana", round(np.median(R[:, 0]), 1))
# sedute minime e chiusura del 5 dicembre 2018
seg = pd.read_csv(m.SEG, parse_dates=["g", "scadenza"]).set_index("g"); sti = pd.read_csv(m.R / "prova_235" / "stime.csv").set_index("mese"); vx = pd.read_csv(m.D / "VX.csv.gz", parse_dates=["Trade Date", "scadenza"]).pivot_table(index="Trade Date", columns="scadenza", values="Settle")
from stock.ricerca.prova_235.dati import FESTE
ses = st.spy.append(pd.DatetimeIndex([q for q in pd.date_range("2025-01-01", "2025-02-28", freq="B") if q not in FESTE])); con5 = ses.union([pd.Timestamp("2018-12-05")])
def segnale(minimo, cal5=False):
    o = {}
    for t in seg.index:
        k = con5 if cal5 and t < pd.Timestamp("2018-12-01") else ses; s0 = sti.loc[str(t.to_period("M"))]; par = [s0["intercept"], s0["ar.L1"], s0["ar.L2"], s0["ma.L1"], s0["ma.L2"], s0["sigma2"]]
        for s in vx.columns:
            h = int(k.searchsorted(s) - k.searchsorted(t))
            if s > t and h >= minimo and pd.notna(vx.at[t, s]): q = st.arma(par, st.pos[t], [h])[h]; o[t] = vx.at[t, s] - np.exp(q[0] + q[1] / 2); break
    return pd.Series(o)
for nome, q in [("sedute minime 8", segnale(8)), ("9", segnale(9)), ("10", segnale(10)), ("11", segnale(11)), ("12", segnale(12)), ("5/12/2018 contato come seduta fino al 30/11", segnale(10, True))]:
    s = (q < 0).shift(1).reindex(g).to_numpy(bool); Q = tutto(s); aa, _, v_, yy = m.prob(Q, spy, c); zz = m.mis(Q["V1"]); print(f"{nome}: giorni {s.sum()} stati diversi {(s != su).sum()} V1 {zz['tot']:.1f} disc {zz['disc']:.1f} 2a {aa:.3f} 2b {p2b(yy, v_):.3f}")
