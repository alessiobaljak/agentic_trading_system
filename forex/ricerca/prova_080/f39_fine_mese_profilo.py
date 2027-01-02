"""Famiglia 39: fine mese, profilo per ora d'uscita nei tre giorni, 2013-2015 con gli indici giornalieri, segnale assoluto o relativo alla borsa dell'altro paese, soglia sull'ampiezza."""
from forex.ricerca.prova_080.f38_fine_mese import *
if __name__ == "__main__":
    I = ar.indici(); print("indici:", list(I.columns), I.index[0].date(), I.notna().sum().to_dict())
    LI = np.log(I.reindex(GG, method="ffill", limit=6)); us = LI["USD"] if "USD" in LI else None
    def mese(x): fp = x.groupby([GG.year, GG.month]).last().shift(1); return x.to_numpy() - np.array([fp.get((d.year, d.month), np.nan) for d in GG])
    mu = np.concatenate([[np.nan], mese(us)[:-1]])                       # noto: chiusura del giorno prima
    _, fm = borsa_mese(); BAS = lambda y: V9(y)[:, :7].mean(1) * 1e4
    def st(z, q): z = np.where(q, z, np.nan); i = np.isfinite(z) & IN; j = np.isfinite(z) & ~IN; return f"{z[i].mean():6.1f} t {z[i].mean() / z[i].std() * i.sum() ** .5:5.1f} {[round(z[i & (GA == a)].mean(), 1) for a in range(2016, 2021)]} | 2013-15: {z[j].mean():6.1f} (n {j.sum()})"
    for k, nome in ((2, "T-2"), (1, "T-1"), (0, "T")):
        for u, dg in ((1230, 0), (480, 1), (540, 1), (795, 1), (900, 1), (957, 1), (961, 1), (1080, 1)):
            y = (dopo(lg(u)) if dg else lg(u)) - lg(962); print(nome, "->", u // 60, u % 60, dg, "segno borsa", st(np.sign(mu) * BAS(y), fm == k))
    for k, nome in ((2, "T-2"), (1, "T-1"), (0, "T")):
        y = dopo(lg(961 if k else 540)) - lg(962); Y = V9(y) * 1e4
        for a, b in ((0, .01), (.01, .03), (.03, .5)): print(nome, "borsa del mese fra", a, b, st(np.sign(mu) * BAS(y), (fm == k) & (np.abs(mu) >= a) & (np.abs(mu) < b)))
        z = np.full((len(GG), 9), np.nan)
        for i, v in enumerate(VAL):
            if v in LI: z[:, i] = mu - np.concatenate([[np.nan], mese(LI[v])[:-1]])
        rel = np.sign(z) * Y; print(nome, "relativo alla borsa dell'altro paese", st(np.nanmean(rel[:, :7], 1), fm == k)); tr = np.sign(z - np.nanmean(z[:, :7], 1, keepdims=True)) * (Y - np.nanmean(Y[:, :7], 1, keepdims=True)); print(nome, "solo la differenza fra valute", st(np.nanmean(tr[:, :7], 1), fm == k))
        for n in (5, 10, 21): m2 = us.to_numpy() - us.shift(n).to_numpy(); m2 = np.concatenate([[np.nan], m2[:-1]]); print(nome, f"borsa di {n} giorni", st(np.sign(m2) * BAS(y), fm == k))
    for k in (4, 7, 10, 14): y = dopo(lg(961)) - lg(962); print("altri giorni, mancano", k, st(np.sign(mu) * BAS(y), fm == k))
