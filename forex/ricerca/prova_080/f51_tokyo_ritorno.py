"""Famiglia 51: il ritorno dopo il cambio di Tokyo (9:55): pendenza del movimento 9:00-9:55 e 9:30-9:55 sulle coppie con lo yen, tutti i giorni e nei giorni di pagamento; orario di Tokyo esatto."""
from forex.ricerca.prova_080.f25_pagamenti import *
if __name__ == "__main__":
    X, cc = tokyo(); go = gotobi(GG); k = lambda m: m - 480; L = np.log(X); v = pd.DataFrame(np.log(p(960))).diff().rolling(60, min_periods=40).std().shift(1).to_numpy(); V = np.stack([v[:, ix[c]] for c in cc], 1); yen = [i for i, c in enumerate(cc) if "JPY" in c and c != "ZARJPY"]
    def pend(x, y, q): x, y = np.clip(x / V, -3, 3)[:, yen], (y / V)[:, yen]; ok = q[:, None] & np.isfinite(x) & np.isfinite(y); n_ = np.where(ok, x * y, 0).sum(1); d_ = np.where(ok, x * x, 0).sum(1); b = n_.sum() / d_.sum(); return round(b, 3), round(n_.sum() / np.sqrt(((n_ - b * d_) ** 2).sum()), 1)
    for a in (540, 570, 585):
        for e in (595, 596, 600):
            for u in (600 if e < 600 else 605, 630, 660, 720, 900):
                x, y = L[:, k(e - 1)] - L[:, k(a)], L[:, k(u)] - L[:, k(e)]; print(a // 60, a % 60, "->", e - 595, "uscita", u // 60, u % 60, "tutti", pend(x, y, IN), "pagamenti", pend(x, y, IN & go), "altri", pend(x, y, IN & ~go), [pend(x, y, GA == z)[0] for z in range(2016, 2021)])
