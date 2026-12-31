"""6. L'esame rifatto con i giorni efficaci mai sopra i giorni veri, più il t su settimane e mesi e il ricampionamento a blocchi. Usa le serie rifatte dal revisore."""
import math, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285"); sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from scipy import stats
import motore as M
from stock.ricerca.prova_001.esame import esame
from stock.ricerca.giudizio import giudizio

e, B, A, f, S = M.prepara(); C = M.contanti(); spy = M.SPY_R
VER = {"V1": {}, "V2": dict(tenuta=126), "V3": dict(peso=.02, tetto=.20)}


def sh(x):
    return x.mean() / x.std(ddof=1) * math.sqrt(252)


def nw(x, L):
    u = (x - x.mean()).to_numpy(); n = len(u); v = u @ u / n
    return (u @ u / n) / (v + 2 * sum((1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, L + 1)))


def psr(s, n, x, s0):
    a, b = s / math.sqrt(252), s0 / math.sqrt(252)
    return stats.norm.cdf((a - b) * math.sqrt(n - 1) / math.sqrt(1 - stats.skew(x, bias=False) * a + (stats.kurtosis(x, bias=False) + 2) / 4 * a * a))


for p in (.03, .20):
    ser = {v: M.conto(f, S, prestito=p, **k)[0] for v, k in VER.items()}
    she, shd = [sh(r - C) for r in ser.values()], [sh(r - spy) for r in ser.values()]
    for v, r in ser.items():
        x, d = r - C, r - spy
        E = esame(r, spy, contanti=C, sharpe_versioni=she, n_versioni=3); G = giudizio(E); DD = esame(r - spy + C, contanti=C, sharpe_versioni=shd, n_versioni=3)
        n = len(x); q, qd = nw(x, 20), nw(d, 20); nc, ncd = min(n, round(n * q)), min(n, round(n * qd))
        sett = x.groupby(x.index.to_period("W")).sum(); mesi = x.groupby(x.index.to_period("M")).sum(); dm = d.groupby(d.index.to_period("M")).sum()
        t = lambda z: z.mean() / z.std(ddof=1) * math.sqrt(len(z))
        print(f"{v} {p:.0%} | codice: {G['scritta']}; t {E['in_vigore']['t_robusto']:.2f} giorni {E['in_vigore']['giorni_efficaci']} p1 {E['confronto_spy']['probabilita_di_battere_lo_spy']:.4f} p2 {DD['esame']['sconto']['probabilita']:.4f}"
              f" | revisore col tetto: giorni {nc} su {n} t {sh(x) * math.sqrt(nc / 252):.2f} p1 {psr(sh(x), nc, x, sh(spy - C)):.4f} | t settimane {t(sett):.2f} mesi {t(mesi):.2f} | differenza: rapporto {qd:.2f} t {sh(d) * math.sqrt(ncd / 252):.2f} mesi {t(dm):.2f}")
        if v == "V1":
            comp = {a: round(((1 + r[r.index.year == a]).prod() - (1 + C[r.index.year == a]).prod()) * 100, 1) for a in range(2016, 2025)}
            print("    anni oltre gli interessi, composto:", comp, "| somma", {a: round(z * 100, 1) for a, z in E["per_anno"].items()})
            rng = np.random.default_rng(7); L = 21; m = 5000; R = r.to_numpy(); Y = spy.to_numpy(); c0 = C.to_numpy(); piu = disc = tutti = shp = 0
            for _ in range(m):
                i = (rng.integers(0, n, n // L + 1)[:, None] + np.arange(L)).ravel()[:n] % n
                a, b = R[i], Y[i]; ca, cb = np.cumprod(1 + a), np.cumprod(1 + b)
                da, db = (ca / np.maximum.accumulate(ca)).min(), (cb / np.maximum.accumulate(cb)).min()
                piu += ca[-1] > cb[-1]; disc += da >= db; tutti += ca[-1] > cb[-1] and da >= db
                za, zb = a - c0[i], b - c0[i]; shp += za.mean() / za.std() > zb.mean() / zb.std()
            print(f"    ricampionamento a blocchi di un mese, 5.000 giri: rende più dello SPY {piu/m:.3f}, Sharpe più alto {shp/m:.3f}, discesa non peggiore {disc/m:.3f}, criterio 1 {tutti/m:.3f}")
            cu = (1 + r).cumprod(); cs = (1 + spy).cumprod()
            for nome, z in (("V1", cu), ("SPY", cs)):
                w = z / z.cummax() - 1; g = w.idxmin(); picco = z[:g].idxmax(); su = z[g:][z[g:] >= z[picco]]
                print("    discesa", nome, round(w.min() * 100, 3), "dal", picco.date(), "al", g.date(), "recuperata il", su.index[0].date() if len(su) else "mai")
            for a in (2018, 2020, 2022):
                z, y = (1 + r[r.index.year == a]).cumprod(), (1 + spy[spy.index.year == a]).cumprod()
                print("    discesa dentro il", a, "V1", round((z / z.cummax() - 1).min() * 100, 1), "SPY", round((y / y.cummax() - 1).min() * 100, 1))
