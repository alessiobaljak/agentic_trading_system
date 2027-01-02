"""Famiglia 56: profilo per ora del dollaro prima della banca centrale americana e dell'euro prima di quella europea; valute, anni, 2013-2015 quando le date ci sono, giorni vicini come confronto."""
from forex.ricerca.prova_080.f38_fine_mese import *
def st(y, q): i = q & IN & np.isfinite(y); x = y[i]; return f"n {i.sum():3d} bp {x.mean():6.1f} t {x.mean() / x.std() * i.sum() ** .5:5.1f} {[round(float(x[GA[i] == a].mean()), 1) for a in range(2016, 2021)]}"
if __name__ == "__main__":
    R_ = ar.riunioni(); BAS = lambda y: V9(y)[:, :7].mean(1) * 1e4; gi = {b: GG.isin(pd.to_datetime(R_[R_.banca == b].data)) for b in ("FED", "BCE", "RIKSBANK")}; e0 = VAL.index("EUR"); EU = lambda y: V9(y)[:, e0] * 1e4 - BAS(y); sp = lambda q, k: np.r_[q[k:], np.zeros(k, bool)] if k > 0 else np.r_[np.zeros(-k, bool), q[:k]] if k < 0 else q
    for n, b, f in (("dollaro giu prima della FED", "FED", BAS), ("euro su prima della BCE", "BCE", EU)):
        q = gi[b]
        for a, da, u, du in ((540, -1, 961, -1), (962, -1, 1230, -1), (1230, -1, 420, 0), (420, 0, 540, 0), (540, 0, 710, 0), (710, 0, 795, 0), (795, 0, 961, 0), (962, 0, 1080, 0), (1080, 0, 1125, 0), (1125, 0, 1200, 0), (1200, 0, 1230, 0)):
            A0 = lg(a) if da == 0 else np.vstack([np.full((1, 48), np.nan), lg(a)[:-1]]); U = lg(u) if du == 0 else np.vstack([np.full((1, 48), np.nan), lg(u)[:-1]]); print(n, f"giorno {da} {a // 60}:{a % 60:02d} -> giorno {du} {u // 60}:{u % 60:02d}", st(f(U - A0), q))
        fine = 1125 if b == "FED" else 710
        for k in (-3, -2, -1, 0, 1, 2, 3): print("   finestra intera, spostata di", k, "giorni", st(f(lg(fine) - np.vstack([np.full((1, 48), np.nan), lg(962)[:-1]])), sp(q, k)))
        y = V9(lg(fine) - np.vstack([np.full((1, 48), np.nan), lg(962)[:-1]])) * 1e4; print("   per valuta", {v: (round(float(np.nanmean(y[q & IN, i])), 0), round(float(np.nanmean(y[q & IN, i]) / np.nanstd(y[q & IN, i]) * (q & IN).sum() ** .5), 1)) for i, v in enumerate(VAL)})
