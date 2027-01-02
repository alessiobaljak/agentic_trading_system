"""Famiglia 64: rotture dell'intervallo (della notte, della prima ora di Londra, della mattina): si entra quando il prezzo esce dall'intervallo, con protezione all'altro lato o a meta, obiettivo in multipli, uscita a ora fissa; anche al contrario."""
from numba import njit
from forex.ricerca.prova_080.motore import *
M = np.load(DOVE / "min1.npy", mmap_mode="r")


@njit(cache=True)
def rotture(P, a, b, c, u, prot, obi, D, sc):
    """P giorni x minuti; intervallo [a, b), entrata fra b e c, uscita a u. Torna lordo e netto per giorno di chi segue la rottura e di chi va contro (con le stesse uscite)."""
    T = P.shape[0]; out = np.full((T, 4), np.nan)
    for t in range(T):
        hi, lo = -1e9, 1e9; n = 0
        for m in range(a, b):
            x = P[t, m]
            if np.isfinite(x): hi = max(hi, x); lo = min(lo, x); n += 1
        if n < (b - a) * .5 or hi <= lo: continue
        lato = 0; e = 0
        for m in range(b, c):
            x = P[t, m]
            if np.isfinite(x) and (x > hi or x < lo): lato = 1 if x > hi else -1; e = m + 1; break
        if lato == 0 or not np.isfinite(P[t, e]): continue
        pe = P[t, e]; larg = hi - lo; fine = u
        for m in range(e + 1, u):
            x = P[t, m]
            if not np.isfinite(x): continue
            g = lato * (x - pe)
            if g <= -prot * larg or (obi > 0 and g >= obi * larg): fine = m + 1; break
        k = fine
        while k < u + 30 and not np.isfinite(P[t, k]): k += 1
        if not np.isfinite(P[t, k]): continue
        g = lato * (P[t, k] / pe - 1); oe, ou = e // 60, k // 60; s = 2 * sc
        out[t, 0] = g; out[t, 1] = g - (D[t, oe] if lato > 0 else D[t, ou]) - s; out[t, 2] = -g; out[t, 3] = -g - (D[t, ou] if lato > 0 else D[t, oe]) - s
    return out


if __name__ == "__main__":
    J = i28 + [ix[c] for c in ("USDSEK", "USDNOK", "EURSEK", "EURNOK", "USDMXN", "USDZAR", "USDPLN", "USDTRY")]; Dh = np.stack([prendi(D, posto("LO", h * 60 + 15)) for h in range(22)], 1); righe = []; PP = {j: np.asarray(M[:, :, j], "f8") for j in J}; sc1 = np.array([spese.scarto(c) for c in TUTTE])
    for a, b, c, u in ((5, 420, 600, 960), (5, 420, 720, 1200), (5, 480, 720, 960), (420, 480, 720, 960), (480, 540, 720, 960), (480, 720, 900, 1200), (780, 870, 960, 1200), (5, 780, 960, 1200), (870, 960, 1080, 1200)):
        for prot in (.5, 1., 9.):
            for obi in (0., 1., 2.):
                R_ = np.stack([rotture(PP[j], a, b, c, u, prot, obi, Dh[:, :, j], sc1[j]) for j in J], 1)[IN]
                for nome, K in (("v28", slice(0, 28)), ("7 principali", [J.index(ix[c_]) for c_ in PRINCIPALI]), ("altre", slice(28, None))):
                    for verso, z in (("segue", 0), ("contro", 2)):
                        lo, ne = np.nan_to_num(R_[:, K, z]).mean(1), np.nan_to_num(R_[:, K, z + 1]).mean(1); A = GA[IN]; n = np.isfinite(R_[:, K, z]).sum(); righe.append(dict(da=f"{a // 60}-{b // 60}", fino=c // 60, esce=u // 60, prot=prot, obi=obi, gr=nome, verso=verso, n=n, lordo_bp=round(np.nansum(R_[:, K, z]) / n * 1e4, 2), netto_bp=round(np.nansum(R_[:, K, z + 1]) / n * 1e4, 2), sh_lordo=round(lo.mean() / lo.std() * 260 ** .5, 2), sh_netto=round(ne.mean() / ne.std() * 260 ** .5, 2), anni=[round(float(ne[A == y].sum() * 100), 1) for y in range(2016, 2021)]))
    t = pd.DataFrame(righe); t.to_csv(DOVE / "f64.csv", index=False); print(len(t)); print(t.sort_values("sh_netto", ascending=False).head(12).to_string(index=False)); print(t.sort_values("sh_lordo", ascending=False).head(8).to_string(index=False)); print(t.groupby(["verso", "gr"])[["sh_lordo", "sh_netto", "lordo_bp", "netto_bp"]].mean().round(2))
