"""Prova 82, ricerca: segnali classici (oscillatori, medie, canali) e forme di candela su candele di 1, 2, 4 e 24 ore, con il conto ora per ora e le spese vere.
Ogni evento si segue o si contrasta, tenuto 8, 24, 72 o 168 ore, su 15 gruppi di coppie. Con un seme diverso da zero ogni segnale e' spostato nel tempo di un tratto a caso.
  python3 .../classici.py SEME CARTELLA_DI_LAVORO"""
import sys
from pathlib import Path
import numba as nb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[3]))
from forex.ricerca.prova_082.lab import TUTTE, costi, esecuzione, notti, pannello

SEME, DOVE = int(sys.argv[1]), Path(sys.argv[2])
p = pannello(); d, s = costi(); xf, ok = esecuzione(); su, giu = notti(); ora, gs, T, N = p["ora"], p["gs"], *xf.shape
G8 = set("USD EUR GBP JPY CHF AUD NZD CAD".split()); g8 = lambda c: {c[:3], c[3:]} <= G8; ix = lambda f: np.array([j for j, c in enumerate(TUTTE) if f(c)])
PO = {"usd7": ix(lambda c: g8(c) and "USD" in c), "incroci": ix(lambda c: g8(c) and "USD" not in c), "yen": ix(lambda c: g8(c) and "JPY" in c), "euro": ix(lambda c: g8(c) and "EUR" in c),
      "simili": ix(lambda c: c in "AUDNZD AUDCAD NZDCAD EURGBP EURCHF GBPCHF CADCHF AUDCHF NZDCHF EURCAD".split()), "nord": ix(lambda c: "SEK" in c or "NOK" in c),
      "est": ix(lambda c: c in "USDPLN USDHUF USDCZK EURPLN EURHUF".split()), "lontane": ix(lambda c: c in "USDMXN USDZAR ZARJPY".split()), "lira": ix(lambda c: "TRY" in c), "asia": ix(lambda c: c in ("USDSGD", "SGDJPY"))}
for v in ("GBP", "AUD", "NZD", "CAD", "CHF"): PO[v.lower()] = ix(lambda c, v=v: g8(c) and v in c)
lc = np.log(pd.DataFrame(p["c"]).ffill().to_numpy()); rh = np.nan_to_num(np.diff(lc, axis=0, prepend=lc[:1])); vg = np.r_[np.full((1, N), np.nan), np.sqrt(pd.DataFrame(rh ** 2).rolling(480, min_periods=200).mean().to_numpy() * 24)[:-1]]
w = np.nan_to_num(0.01 / vg); r = np.zeros_like(xf); r[:-1] = np.nan_to_num(xf[1:] / xf[:-1] - 1)
gi = pd.factorize(p["giorno"])[0]; GY = pd.DatetimeIndex(pd.Series(p["giorno"]).groupby(gi).first()).year.to_numpy(); nG = gi.max() + 1; gpos = (ora - 17) % 24
O_, H_, B_, C_ = (pd.DataFrame(p[k]).ffill().to_numpy() for k in ("o", "h", "l", "c"))


@nb.njit
def conto_nb(sig, w, r, df, sc, su, giu, gi, nG, H, cap):
    T, N = sig.shape; q = np.zeros(N); acc = np.zeros(N); net = np.zeros(nG)
    for t in range(T):
        tot = 0.0; nq = np.zeros(N)
        for j in range(N):
            if q[j] > 0: net[gi[t]] += q[j] * su[t, j]
            elif q[j] < 0: net[gi[t]] -= q[j] * giu[t, j]
            acc[j] += sig[t, j]
            if t >= H: acc[j] -= sig[t - H, j]
            nq[j] = min(2.5, max(-2.5, acc[j] * w[t, j])) if abs(acc[j]) > 1e-9 else 0.0; tot += abs(nq[j])
        k = 1.0 if tot <= cap else cap / tot
        for j in range(N):
            x = nq[j] * k; dq = x - q[j]
            if dq != 0: net[gi[t]] -= abs(dq) * sc[j] + (dq * df[t, j] if dq > 0 else 0.0); q[j] = x
            net[gi[t]] += x * r[t, j]
    return net


def candele(n):
    b = pd.factorize(gi * 100 + gpos // n)[0]; a = np.r_[0, np.where(np.diff(b))[0] + 1]; z = np.r_[a[1:] - 1, T - 1]
    return O_[a], np.maximum.reduceat(H_, a, 0), np.minimum.reduceat(B_, a, 0), C_[z], np.minimum(z + 1, T - 1)


ema = lambda x, n: pd.DataFrame(x).ewm(span=n, adjust=False).mean().to_numpy()
rol = lambda x, n, f: getattr(pd.DataFrame(x).rolling(n), f)().to_numpy()
pr = lambda x, k=1: np.r_[np.full((k, x.shape[1]), np.nan), x[:-k]]


def nuovo(a, b):
    """+1 quando a diventa vero, -1 quando b diventa vero."""
    v = lambda u: u & ~np.nan_to_num(pr(u.astype(float))).astype(bool); return v(a).astype(float) - v(b).astype(float)


def incrocio(x): z = np.nan_to_num(np.sign(x)); return np.where((z != np.nan_to_num(pr(z))) & (z != 0), z, 0)


def segnali(o, h, l, c):
    e = {}; dc = np.nan_to_num(c - pr(c))
    def forza(n): u, g = ema(np.clip(dc, 0, None), n), ema(np.clip(-dc, 0, None), n); return 100 * u / np.maximum(u + g, 1e-12)
    a, b = forza(27), forza(3); e["RSI 14, 30-70"] = nuovo(a > 70, a < 30); e["RSI 14, 20-80"] = nuovo(a > 80, a < 20); e["RSI 2, 5-95"] = nuovo(b > 95, b < 5); e["RSI 14 sul 50"] = incrocio(a - 50)
    m = ema(c, 12) - ema(c, 26); e["MACD incrocio"] = incrocio(m - ema(m, 9)); e["MACD zero"] = incrocio(m)
    sd = rol(c, 20, "std"); z = (c - rol(c, 20, "mean")) / np.maximum(sd, 1e-12); e["Bollinger 2"] = nuovo(z > 2, z < -2); e["Bollinger 2,5"] = nuovo(z > 2.5, z < -2.5)
    st = (sd / c) < pd.DataFrame(sd / c).rolling(120).quantile(0.2).to_numpy(); e["Bollinger stretta e rotta"] = np.where(np.nan_to_num(pr(st.astype(float))) > 0, nuovo(z > 2, z < -2), 0)
    k = rol((c - rol(l, 14, "min")) / np.maximum(rol(h, 14, "max") - rol(l, 14, "min"), 1e-12) * 100, 3, "mean"); e["Stocastico 20-80"] = nuovo(k > 80, k < 20)
    tp = (h + l + c) / 3; q = (tp - rol(tp, 20, "mean")) / np.maximum(0.015 * rol(np.abs(tp - rol(tp, 20, "mean")), 20, "mean"), 1e-12); e["CCI 100"] = nuovo(q > 100, q < -100); e["CCI 200"] = nuovo(q > 200, q < -200)
    am = ema(np.nan_to_num(np.maximum(h - l, np.maximum(np.abs(h - pr(c)), np.abs(l - pr(c))))), 27); e["Keltner 2"] = nuovo(c > ema(c, 20) + 2 * am, c < ema(c, 20) - 2 * am)
    u, g = h - pr(h), pr(l) - l; dp = ema(np.nan_to_num(np.where((u > g) & (u > 0), u, 0)), 27); dn = ema(np.nan_to_num(np.where((g > u) & (g > 0), g, 0)), 27); adx = ema(np.abs(dp - dn) / np.maximum(dp + dn, 1e-12), 27) * 100
    e["ADX incrocio"] = np.where(adx > 25, incrocio(dp - dn), 0); e["ADX parte"] = np.where((adx > 25) & (pr(adx) <= 25), np.sign(dp - dn), 0)
    for n in (20, 55): e[f"Donchian {n}"] = nuovo(c > pr(rol(h, n, "max")), c < pr(rol(l, n, "min")))
    for f, g_ in ((10, 50), (50, 200)): e[f"Medie {f}-{g_}"] = incrocio(ema(c, f) - ema(c, g_))
    am1 = np.maximum(pr(am), 1e-12); rg = h - l; co = np.abs(c - o); sotto, sopra = np.minimum(o, c) - l, h - np.maximum(o, c)
    e["Martello"] = ((rg > am1) & (sotto > 0.6 * rg)).astype(float) - ((rg > am1) & (sopra > 0.6 * rg)).astype(float)
    e["Avvolgente"] = ((c > pr(o)) & (o <= pr(c)) & (pr(c) < pr(o)) & (co > 0.7 * am1)).astype(float) - ((c < pr(o)) & (o >= pr(c)) & (pr(c) > pr(o)) & (co > 0.7 * am1)).astype(float)
    de = (pr(h) < pr(h, 2)) & (pr(l) > pr(l, 2)); e["Interna rotta"] = (de & (c > pr(h))).astype(float) - (de & (c < pr(l))).astype(float)
    nr = pr(rg) <= pr(rol(rg, 7, "min")); e["Stretta di 7 rotta"] = (nr & (c > pr(h))).astype(float) - (nr & (c < pr(l))).astype(float)
    v = np.sign(c - o); e["Quattro di fila"] = np.where((v == pr(v)) & (v == pr(v, 2)) & (v == pr(v, 3)), v, 0); e["Candela enorme"] = np.where((rg > 2.5 * am1) & (co > 0.5 * rg), v, 0)
    return e


if __name__ == "__main__":
    righe = []; rng = np.random.default_rng(SEME)
    for n in (1, 2, 4, 24):
        *ca, riga = candele(n)
        for nome, ev in segnali(*ca).items():
            ev = np.nan_to_num(ev)
            if SEME: ev = np.roll(ev, int(rng.integers(60, len(ev) - 60)), 0) * rng.choice([-1, 1])
            sig = np.zeros((T, N)); np.add.at(sig, riga, ev)
            for h_ in (17, 18):                                     # niente ordini alle 17 e alle 18: si aspetta l'ora dopo
                t = np.where(ora[:-1] == h_)[0]; sig[t + 1] += sig[t]; sig[t] = 0
            for g, J in PO.items():
                f = lambda x: np.ascontiguousarray(x[:, J]); ww = f(w) * np.sqrt(3 / len(J)) * (0.5 if n <= 2 else 0.8); a = f(r), f(d), s[J], f(su), f(giu); sj = f(sig * ok)
                for H in (8, 24, 72, 168):
                    for vs in (1, -1):
                        e = conto_nb(sj * vs, ww, *a, gi, nG, H, 5.0); x, y = e[GY >= 2016], e[GY >= 2013]; sh = lambda u: u.mean() / (u.std() + 1e-12) * 16.12
                        righe.append((nome, n, g, H, vs, sh(x), sh(y), *[round(float(e[GY == k].sum() * 100), 1) for k in range(2013, 2021)]))
    Y = [f"a{k}" for k in range(13, 21)]; q = pd.DataFrame(righe, columns=["segnale", "ore", "gruppo", "H", "verso", "sh16", "sh13"] + Y); q.to_csv(DOVE / f"classici_{SEME}.csv", index=False)
    q["pos"] = (q[Y] > 0).sum(axis=1); q["p5"] = (q[Y[3:]] > 0).sum(axis=1)
    print("seme", SEME, len(q), "Sharpe 2016-20 massimo", round(q.sh16.max(), 2), "| 5 anni su 5 e oltre 0,7:", int(((q.p5 == 5) & (q.sh16 > 0.7)).sum()), "| 7 su 8 e oltre 0,7:", int(((q.pos >= 7) & (q.sh13 > 0.7)).sum()), flush=True)
    if not SEME: print(q[q.pos >= 7].sort_values("sh13", ascending=False).head(18).round(2).to_string(index=False))
