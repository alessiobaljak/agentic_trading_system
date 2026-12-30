"""Passo 9: altri modi di stimare lo stesso segnale (controlli del revisore, NON versioni della prova). Scrive previsioni per ogni metodo.
Uso: python3 09_stime.py <cartella uscita> <processi> metodo [metodo ...]"""
import sys; sys.dont_write_bytecode = True
import warnings; warnings.simplefilter("ignore")
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from scipy.signal import lfilter
from scipy.optimize import minimize
import motore as m

seg = pd.read_csv(m.SEG, parse_dates=["g", "scadenza"]).set_index("g")
spy = pd.read_csv(m.R / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date").index
v = pd.read_csv(m.D / "VIX.csv", parse_dates=["DATE"]).set_index("DATE").CLOSE; v = v[(v.index < spy[0]) | v.index.isin(spy)]
y = np.log(v.to_numpy()); pos = {d: i for i, d in enumerate(v.index)}
mesi = [(p, x.index) for p, x in seg.groupby(seg.index.to_period("M"))]
fine = [int((v.index < spy[spy.to_period("M") == p][0]).sum()) for p, _ in mesi]

def arma(par, i, hh):                      # par = c, a1, a2, b1, b2, s2; previsione in livello scritta a mano (innovazioni), dati fino a i compreso
    c, a1, a2, b1, b2, s2 = par; z = y[:i + 1]; mu = c / (1 - a1 - a2); x = z - mu
    e = lfilter([1, -a1, -a2], [1, b1, b2], x)
    f = [x[-1], x[-2]]; ee = [e[-1], e[-2]]; psi = [1.0]; p1, p0 = x[-1], x[-2]; e1, e0 = e[-1], e[-2]; out = {}
    var = 0.0; H = max(hh); ps = np.zeros(H + 3); ps[0] = 1
    for j in range(1, H + 1): ps[j] = (a1 * ps[j-1] if j >= 1 else 0) + (a2 * ps[j-2] if j >= 2 else 0) + (b1 if j == 1 else 0) + (b2 if j == 2 else 0)
    for h in range(1, H + 1):
        n = a1 * p1 + a2 * p0 + b1 * e1 + b2 * e0; p0, p1 = p1, n; e0, e1 = e1, 0.0; var += s2 * ps[h-1] ** 2
        if h in hh: out[h] = (n + mu, var)
    return out

def css(z, partenze, metodo="Nelder-Mead"):
    mu0 = z.mean(); n = len(z)
    def costo(q):
        r = np.tanh(q[:4]); a1, a2 = r[0] + r[1], -r[0] * r[1]; b1, b2 = -(r[2] + r[3]), r[2] * r[3]
        e = lfilter([1, -a1, -a2], [1, b1, b2], z - mu0 - q[4]); s = e[25:] @ e[25:] / (n - 25); return n / 2 * np.log(s) if np.isfinite(s) and s > 0 else 1e12
    best = None
    for s in partenze:
        q = np.r_[np.arctanh(np.clip(s, -.9995, .9995)), 0.0]
        r = minimize(costo, q, method=metodo, options=dict(maxiter=4000, maxfev=4000, xatol=1e-7, fatol=1e-8) if metodo == "Nelder-Mead" else dict(maxiter=2000))
        if best is None or r.fun < best.fun: best = r
    best = minimize(costo, best.x, method="Powell", options=dict(maxiter=4000)) if metodo == "Nelder-Mead" else best
    q = best.x; r = np.tanh(q[:4]); a1, a2 = r[0] + r[1], -r[0] * r[1]; b1, b2 = -(r[2] + r[3]), r[2] * r[3]; mu = mu0 + q[4]
    e = lfilter([1, -a1, -a2], [1, b1, b2], z - mu); return [mu * (1 - a1 - a2), a1, a2, b1, b2, float(e[25:] @ e[25:] / (n - 25))], best.fun

GRIGLIA = [(.985, .3, .4, .1), (.99, .7, .8, .0), (.98, .0, .1, -.1), (.995, .9, .95, .1), (.98, .5, .6, -.2), (.97, -.5, -.4, .1), (.99, .85, .9, -.05), (.999, .95, .97, .1), (.985, .2, -.3, .5), (.99, -.8, -.7, .1), (.995, .8, .7, .3), (.98, .95, .93, .08)]

def ols_ar(z, k):
    X = np.column_stack([np.ones(len(z) - k)] + [z[k - 1 - j:len(z) - 1 - j] for j in range(k)]); b, *_ = np.linalg.lstsq(X, z[k:], rcond=None); r = z[k:] - X @ b; return b, r @ r / (len(r) - k - 1)

def stima(arg):
    metodo, k = arg; n = fine[k]; z = y[:n]; giorni = list(mesi[k][1]); hh = sorted(set(int(seg.h[t]) for t in giorni))
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    if metodo.startswith("finestra"): z = z[-252 * int(metodo[8:]):]
    if metodo in ("una_partenza",) or metodo.startswith("finestra"):
        par = list(SARIMAX(z, order=(2, 0, 2), trend="c").fit(disp=False, maxiter=500).params)
    elif metodo in ("sei", "otto_senza_rifinitura"):
        sys.path.insert(0, "/home/user/agentic_trading_system"); from stock.ricerca.prova_235.segnale import PARTENZE, stima as st
        rr = []
        for s in PARTENZE[:6] if metodo == "sei" else PARTENZE:
            try: rr.append(st(z, s))
            except np.linalg.LinAlgError: pass
        par = list(max([r for r in rr if np.isfinite(r.llf)], key=lambda r: r.llf).params)
    elif metodo == "css_molte": par, _ = css(z, GRIGLIA)
    elif metodo == "css_bfgs_una": par, _ = css(z, GRIGLIA[:1], "BFGS")
    elif metodo == "hannan":
        from statsmodels.tsa.arima.estimators.hannan_rissanen import hannan_rissanen
        p, _ = hannan_rissanen(z, ar_order=2, ma_order=2, demean=True); a1, a2 = p.ar_params; b1, b2 = p.ma_params; par = [z.mean() * (1 - a1 - a2), a1, a2, b1, b2, p.sigma2]
    elif metodo == "arma11": q = SARIMAX(z, order=(1, 0, 1), trend="c").fit(disp=False, maxiter=500).params; par = [q[0], q[1], 0, q[2], 0, q[3]]
    elif metodo == "ar1": b, s = ols_ar(z, 1); par = [b[0], b[1], 0, 0, 0, s]
    elif metodo == "ar2": b, s = ols_ar(z, 2); par = [b[0], b[1], b[2], 0, 0, s]
    elif metodo == "consegnata":
        s = pd.read_csv(m.R / "prova_235" / "stime.csv").set_index("mese").loc[str(mesi[k][0])]; par = [s["intercept"], s["ar.L1"], s["ar.L2"], s["ma.L1"], s["ma.L2"], s["sigma2"]]
    elif metodo == "diretta":                 # regressione diretta: log VIX fra h sedute sul log VIX di oggi e sulla media di 22 sedute
        med = pd.Series(z).rolling(22).mean().to_numpy(); out = []
        for t in giorni:
            h = int(seg.h[t]); X = np.column_stack([np.ones(n - h - 22), z[22:n - h], med[22:n - h]]); b, *_ = np.linalg.lstsq(X, z[22 + h:], rcond=None); r = z[22 + h:] - X @ b; i = pos[t]
            out.append((t, np.exp(b[0] + b[1] * y[i] + b[2] * y[i - 21:i + 1].mean() + r @ r / len(r) / 2)))
        return k, None, out
    out = []
    for t in giorni: media, var = arma(par, pos[t], [int(seg.h[t])])[int(seg.h[t])]; out.append((t, np.exp(media + var / 2)))
    return k, par, out

if __name__ == "__main__":
    fuori = Path(sys.argv[1]); fuori.mkdir(parents=True, exist_ok=True)
    for metodo in sys.argv[3:]:
        with ProcessPoolExecutor(int(sys.argv[2])) as ex: R = list(ex.map(stima, [(metodo, k) for k in range(len(mesi))]))
        p = pd.Series({t: x for _, _, o in R for t, x in o}); d = pd.DataFrame({"previsione": p, "p": seg.F - p}); d.index.name = "g"; d.to_csv(fuori / f"{metodo}.csv")
        a, b = (d.p < 0)["2016":], (seg.p < 0)["2016":]; e = (a & ~a.shift(1, fill_value=False)).sum()
        print(f"{metodo}: giorni p<0 {a.sum()} episodi {e} | stati diversi dalla prova {(a != b).sum()} | previsione diversa in media {(d.previsione / seg.previsione - 1).abs().mean():.3%}, max {(d.previsione / seg.previsione - 1).abs().max():.3%}", flush=True)
