"""Famiglia 30: la notte a stadi con pendenze imparate anno per anno: a ogni stadio contano il movimento dalle 15:30 a quel momento e quello dell'ultima mezz'ora."""
from forex.ricerca.prova_080.f22_scansione import *
def pend2(F, y, J, prima, da="2015-02-16", stringi=1.0):
    """Pesi di piu movimenti insieme con i soli giorni prima dell'anno, stretti quanto sono incerti (t per giorni)."""
    q = (GG.to_numpy() >= np.datetime64(da)) & (GA < prima); V = VG[q][:, J]; X = np.stack([np.clip(f[q][:, J] / V, -3, 3) for f in F], 2); Y = np.clip(y[q][:, J] / V, -5, 5); ok = np.isfinite(X).all(2) & np.isfinite(Y); X = np.where(ok[..., None], X, 0); Y = np.where(ok, Y, 0)
    A_ = np.einsum("tji,tjk->ik", X, X); w = np.linalg.solve(A_, np.einsum("tji,tj->i", X, Y)); g_ = np.einsum("tji,tj->ti", X, Y - X @ w); V_ = np.linalg.inv(A_) @ (g_.T @ g_) @ np.linalg.inv(A_); t = w / np.sqrt(np.diag(V_)); return w * np.maximum(0, 1 - stringi / t ** 2)
def alfa_stadio(F, y, J=G10P, anni=range(2016, 2021), **k):
    a = np.zeros_like(y); W = {}
    for z in anni: W[z] = w = pend2(F, y, J, z, **k); q = GA == z; a[q] = sum(np.nan_to_num(f[q]) * wi for f, wi in zip(F, w))
    return a, W
if __name__ == "__main__":
    u = 540; Y = lambda e: lm(1440 + u) - lm(e); dal = lambda e, da: lg(e - 1) - lg(da); S_ = {962: [dal(962, 930)], 1020: [dal(1020, 930)], 1065: [dal(1065, 930), dal(1065, 1034)], 1140: [dal(1140, 930), dal(1140, 1109)], 1230: [dal(1230, 930), dal(1230, 1199)]}
    al = {e: alfa_stadio(F, Y(e)) for e, F in S_.items()}
    for e, (a, W) in al.items(): print(e, {k: [round(float(x), 2) for x in v] for k, v in W.items()})
    for J, n in ((G10P, "v28+s"), (TUTTE_BU, "tutte")):
        for av in (12, 25):
            for E in ((962,), (962, 1065), (962, 1065, 1230), (962, 1230), (962, 1020, 1140), (962, 1065, 1140, 1230), (1065,), (1230,), (1065, 1230)): print(n, av, E, giudica(*corsa([al[e][0] for e in E], list(E), u, J, av=av)), flush=True)
