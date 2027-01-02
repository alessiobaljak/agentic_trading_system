"""Famiglia 22: la stessa macchina (pendenza imparata solo dagli anni prima, quote ottime, spese) a ogni ora del giorno di Londra, per lunghezza del movimento e durata. Uso: f22_scansione parte di"""
import sys
from forex.ricerca.prova_080.f19_stadi import *
VG = pd.DataFrame(np.log(p(960))).diff().rolling(60, min_periods=40).std().shift(1).to_numpy()
L1 = {}
def lm(m):
    if m not in L1: L1[m] = lg(m) if 0 <= m < 1440 else dopo(lg(m - 1440)) if m >= 1440 else np.vstack([np.full((1, 48), np.nan), lg(m + 1440)[:-1]])
    return L1[m]
def pendenza(x, y, J, prima, da="2015-02-16", rit=250):
    """Pendenza comune con i soli giorni prima dell'anno `prima`, stretta verso zero."""
    q = (GG.to_numpy() >= np.datetime64(da)) & (GA < prima); a, b = np.clip(x[q][:, J] / VG[q][:, J], -3, 3), np.clip(y[q][:, J] / VG[q][:, J], -5, 5); ok = np.isfinite(a) & np.isfinite(b); num = np.where(ok, a * b, 0).sum(1); xx = np.where(ok, a * a, 0).sum(1)
    b0 = num.sum() / xx.sum(); se = np.sqrt(((num - b0 * xx) ** 2).sum()) / xx.sum(); t = b0 / se; return b0 * max(0, 1 - 1 / t ** 2)          # si stringe quanto è incerta
def una(e, k, h, J=G10P, av=25., mescola=None):
    u = e + h; x = lm(e - 1) - lm(e - 1 - k); y = lm(u) - lm(e); bet = {a: pendenza(x, y, J, a) for a in range(2016, 2021)}; alfa = x * np.array([bet.get(a, 0) for a in GA])[:, None]
    if mescola is not None: alfa = alfa[mescola]
    if u >= 1440: lo, ne, lev = corsa([alfa], [e], u - 1440, J, av=av)
    else:
        pr = [p(e), p(u)]; d = [spesa_a(e), spesa_a(u)]; ff = pr[1] / pr[0] - 1; ff = np.where(np.abs(ff) < .15, ff, np.nan); C = covarianze(ff, sposta=1); z = np.zeros((len(GG), len(J)))
        lo, co, nt, lev, W = stadi(np.stack([alfa[:, J]]), np.stack([x_[:, J] for x_ in pr]), np.stack([x_[0][:, J] for x_ in d]), np.stack([x_[1][:, J] for x_ in d]), z, z, C[:, J][:, :, J], av, 5.0, GA >= 2016); ne = lo - co
    return lo, ne, lev, bet
if __name__ == "__main__":
    parte, di = int(sys.argv[1]), int(sys.argv[2]); righe = []; E = sorted(list(range(15, 1245, 15)) + [590 - 1, 796, 962, 811])
    for e in E[parte::di]:
        for k in (5, 15, 30, 60, 240):
            for h in (60, 180, 480, 960):
                u = e + h
                if 1245 < u < 1450: continue
                lo, ne, lev, bet = una(e, k, h); righe.append(dict(e=e, k=k, h=h, b20=round(bet[2020], 3), **giudica(lo, ne, lev)))
        pd.DataFrame(righe).to_csv(DOVE / f"f22_{parte}.csv", index=False)
