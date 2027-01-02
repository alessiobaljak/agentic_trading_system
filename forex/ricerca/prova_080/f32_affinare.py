"""Famiglia 32: affinamenti della notte del cambio di Londra (pendenze imparate): pendenza per coppia stretta verso quella comune, taglio dei movimenti enormi, rischio piu recente, storia piu corta, insieme delle coppie."""
from forex.ricerca.prova_080.f30_stadi_imparati import *
def cov_esp(Y, meta=30, stringi=.1, sposta=1):
    Y = np.clip(np.nan_to_num(Y), -.05, .05); d = .5 ** (1 / meta); S = np.zeros((48, 48)); n = 0; out = np.zeros((len(Y), 48, 48))
    for t in range(len(Y)):
        i = t - sposta
        if i >= 0: S = d * S + (1 - d) * np.outer(Y[i], Y[i]); n = d * n + (1 - d)
        if t > 120: C = S / n; out[t] = C * (1 - stringi) + np.diag(np.diag(C)) * stringi
    return out
def alfa_coppie(x, y, J, tau=0.10, comune=G10P):
    """Pendenza di ogni coppia = media fra la sua e quella comune, pesata con l'incertezza; tau = quanto possono essere diverse davvero."""
    a = np.zeros_like(y)
    for z in range(2016, 2021):
        b0 = pendenza(x, y, comune, z); q = (GG.to_numpy() >= np.datetime64("2015-02-16")) & (GA < z)
        for j in J:
            u_, v_ = np.clip(x[q, j] / VG[q, j], -3, 3), np.clip(y[q, j] / VG[q, j], -5, 5); ok = np.isfinite(u_) & np.isfinite(v_); xx = (u_[ok] ** 2).sum(); b = (u_[ok] * v_[ok]).sum() / xx; se = np.sqrt((u_[ok] ** 2 * (v_[ok] - b * u_[ok]) ** 2).sum()) / xx; w = tau ** 2 / (tau ** 2 + se ** 2); a[GA == z, j] = (x[GA == z, j]) * min(0, (w * b + (1 - w) * b0))
    return a
if __name__ == "__main__":
    u = 540; x = lg(961) - lg(930); y = lm(1980) - lm(962); a0 = alfa_stadio([x], y)[0]; J = TUTTE_BU; st = lambda n, *a, **k: print(f"{n:34s}", giudica(*corsa(*a, **k)), flush=True)
    ff = np.exp(y) - 1; ff = np.where(np.abs(ff) < .15, ff, np.nan)
    st("base av 15", [a0], [962], u, J, av=15)
    for tau in (.05, .1, .2): st(f"pendenza per coppia tau {tau}", [alfa_coppie(x, y, J, tau)], [962], u, J, av=15)
    for k in (1., 2., 3.): st(f"movimento tagliato a {k}", [np.clip(a0, -.2 * k * VG * .2, .2 * k * VG * .2) if False else a0 * np.minimum(1, k * .3 * VG / np.maximum(np.abs(x), 1e-9))], [962], u, J, av=15)
    for m in (15, 30, 60): st(f"rischio esponenziale {m}", [a0], [962], u, J, av=15, C=cov_esp(ff, m))
    for da in ("2013-01-02", "2014-01-02"): st(f"impara da {da}", [alfa_stadio([x], y, da=da)[0]], [962], u, J, av=15)
    st("impara su tutte le coppie", [alfa_stadio([x], y, J=TUTTE_BU)[0]], [962], u, J, av=15)
    nomi = {"senza emergenti": G10P, "solo col dollaro": [ix[c] for c in TUTTE if "USD" in c and c not in LEGATE + ["USDTRY"]], "solo col dollaro G10": [ix[c] for c in PRINCIPALI + ["USDSEK", "USDNOK"]], "anche lira": TUTTE_BU + [ix["USDTRY"], ix["EURTRY"]], "solo emergenti e scand": [j for j in TUTTE_BU if j not in i28], "incroci": [ix[c] for c in INCROCI]}
    for n, K in nomi.items(): st(n, [a0], [962], u, K, av=15)
    for av in (4, 6, 8, 10, 12, 20): st(f"avversione {av}", [a0], [962], u, J, av=av)
    for av in (6, 10): st(f"avversione {av} tetto 4", [a0], [962], u, J, av=av, tetto=4.)
