"""Famiglia 34: solo l'abitudine di ogni tratto della giornata (media dei giorni passati, stretta quanto è incerta), quote ottime; ogni tratto della giornata."""
import sys
from forex.ricerca.prova_080.f22_scansione import *
def tratto(alfa, e, u, J, av=25., tetto=5.):
    if u >= 1440: return corsa([alfa], [e], u - 1440, J, av=av, tetto=tetto)
    pr = [p(e), p(u)]; d = [spesa_a(e), spesa_a(u)]; ff = pr[1] / pr[0] - 1; ff = np.where(np.abs(ff) < .15, ff, np.nan); C = covarianze(ff, sposta=1); z = np.zeros((len(GG), len(J)))
    lo, co, nt, lev, W = stadi(np.stack([alfa[:, J]]), np.stack([x_[:, J] for x_ in pr]), np.stack([x_[0][:, J] for x_ in d]), np.stack([x_[1][:, J] for x_ in d]), z, z, C[:, J][:, :, J], av, tetto, GA >= 2016); return lo, lo - co, lev
def abitudine(e, u, n, stretta=True):
    y = pd.DataFrame(np.clip(np.nan_to_num((lm(u) - lm(e)) / VG), -4, 4)); m = y.rolling(n, min_periods=250).mean().shift(1 + (u >= 1440)).to_numpy(); s = y.rolling(n, min_periods=250).std().shift(1 + (u >= 1440)).to_numpy(); t2 = m ** 2 * n / s ** 2
    return m * VG * (np.maximum(0, 1 - 1 / np.maximum(t2, 1e-9)) if stretta else 1)
if __name__ == "__main__":
    righe = []; tempi = [30, 55, 120, 240, 360, 420, 480, 540, 600, 660, 720, 795, 840, 900, 962, 1080, 1200, 1230]
    for i, e in enumerate(tempi):
        for u in tempi[i + 1:] + [t + 1440 for t in tempi if t < e]:
            if u - e > 1200: continue
            for n in (500, 750):
                a = abitudine(e, u, n)
                for nome, J in (("v28+s", G10P), ("tutte", TUTTE_BU)): righe.append(dict(e=f"{e // 60}:{e % 60:02d}", u=f"{u % 1440 // 60}:{u % 60:02d}", n=n, gr=nome, **giudica(*tratto(a, e, u, J))))
    t = pd.DataFrame(righe); t.to_csv(DOVE / "f34.csv", index=False); print(len(t)); print(t.sort_values("sh_netto", ascending=False).head(25).to_string(index=False).replace("np.float64", "")); print(t.sh_netto.describe().round(2).to_dict())
