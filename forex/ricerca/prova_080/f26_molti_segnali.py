"""Famiglia 26: a ogni ora piena e mezza, tutti i movimenti passati insieme (5 minuti - 5 giorni) piu l'abitudine del tratto, pesi imparati solo dagli anni prima (cresta), quote ottime. Uso: f26 parte di"""
import sys
from forex.ricerca.prova_080.f22_scansione import *
KK = (5, 15, 30, 60, 120, 240, 480, 1440)
def segnali(e, u):
    b = lm(e - 1); F = []; prec = b
    for a_, k in zip((0,) + KK[:-1], KK): F.append((lm(e - 1 - a_) if e - 1 - a_ > -1440 else np.nan * b) - (lm(e - 1 - k) if e - 1 - k >= -1440 else np.nan * b))
    F.append((pd.DataFrame(b).shift(1) - pd.DataFrame(b).shift(5)).to_numpy()); y = lm(u) - lm(e); F.append(pd.DataFrame(y).rolling(250, min_periods=150).mean().shift(1 + (u >= 1440)).to_numpy()); return F, y
def stima(F, y, J, prima, lam, da="2015-02-16"):
    q = (GG.to_numpy() >= np.datetime64(da)) & (GA < prima); V = VG[q][:, J]; Y = np.clip(y[q][:, J] / V, -4, 4); X = []
    sc_ = []
    for f in F: x = np.clip(f[q][:, J] / V, -4, 4); s = np.nanstd(x) + 1e-12; X.append(x / s); sc_.append(s)
    X = np.stack(X, 2); ok = np.isfinite(X).all(2) & np.isfinite(Y); g_ = ok.sum(1); A_ = X[ok]; n = (g_ > 0).sum(); w = np.linalg.solve(A_.T @ A_ / ok.sum() + lam / n * np.eye(A_.shape[1]) , A_.T @ Y[ok] / ok.sum()); return w / np.array(sc_)
def una_molti(e, h, lam=150., J=G10P, av=25., mescola=None, sel=None):
    u = e + h; F, y = segnali(e, u); F = F if sel is None else [F[i] for i in sel]; alfa = np.full(y.shape, np.nan); W = {}
    for a in range(2016, 2021): W[a] = w = stima(F, y, J, a, lam); q = GA == a; alfa[q] = sum(np.clip(f[q] / VG[q], -4, 4) * wi for f, wi in zip(F, w)) * VG[q]
    if mescola is not None: alfa = alfa[mescola]
    if u >= 1440: lo, ne, lev = corsa([alfa], [e], u - 1440, J, av=av)
    else:
        pr = [p(e), p(u)]; d = [spesa_a(e), spesa_a(u)]; ff = pr[1] / pr[0] - 1; ff = np.where(np.abs(ff) < .15, ff, np.nan); C = covarianze(ff, sposta=1); z = np.zeros((len(GG), len(J)))
        lo, co, nt, lev, _ = stadi(np.stack([alfa[:, J]]), np.stack([x_[:, J] for x_ in pr]), np.stack([x_[0][:, J] for x_ in d]), np.stack([x_[1][:, J] for x_ in d]), z, z, C[:, J][:, :, J], av, 5.0, GA >= 2016); ne = lo - co
    return lo, ne, lev, W
if __name__ == "__main__":
    parte, di = int(sys.argv[1]), int(sys.argv[2]); righe = []; E = sorted(list(range(30, 1245, 30)) + [797, 962])
    for e in E[parte::di]:
        for h in (120, 240, 480, 960, 1440):
            u = e + h
            if 1245 < u < 1450 or 1245 < u - 1440: continue
            for lam in (100., 400.): lo, ne, lev, W = una_molti(e, h, lam); righe.append(dict(e=e, h=h, lam=lam, **giudica(lo, ne, lev)))
        pd.DataFrame(righe).to_csv(DOVE / f"f26_{parte}.csv", index=False)
    print("fatto")
