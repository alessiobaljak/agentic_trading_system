"""Famiglia 17: ritorno dopo il cambio di Londra con quote ottime (spese, rischio, leva). Varia: pendenza, avversione al rischio, uscita, coppie, tetto."""
from forex.ricerca.prova_080.f15_fix_coppie import *
from forex.ricerca.prova_080.ottimo import *
def ott(alfa, ff, cl, cv, Ccov, J, av, tetto):
    w = np.zeros((len(GG), 48)); J = np.array(J)
    for t in np.where(GA >= 2016)[0]:
        a = alfa[t, J]; q = np.isfinite(a) & np.isfinite(ff[t, J]) & np.isfinite(cl[t, J]) & np.isfinite(cv[t, J]) & (np.diag(Ccov[t])[J] > 0)
        if q.sum() < 5: continue
        K = J[q]; w[t, K] = quote(a[q], cl[t, K], cv[t, K], Ccov[t][np.ix_(K, K)], av, tetto)
    return w
if __name__ == "__main__":
    import sys
    r = np.log(p(961) / p(930)); righe = []
    G = {"principali": [ix[c] for c in PRINCIPALI], "v28": i28, "v28+scand": i28 + [ix[c] for c in ("USDSEK", "USDNOK", "EURSEK", "EURNOK")], "tutte": [ix[c] for c in TUTTE if c not in LEGATE + ["USDTRY", "EURTRY"]]}
    for u, dg in ((1080, 0), (1200, 0), (60, 1), (420, 1), (540, 1), (600, 1)):
        z, ff, cl, cv = fix(u=u, dg=dg); ff = np.where(np.abs(ff) < .2, ff, np.nan); C = covarianze(ff, sposta=1 + dg if dg else 1)
        for gr, J in G.items():
            for b in (0.15, 0.25):
                for av in (5, 15):
                    w = ott(-b * r, ff, cl, cv, C, J, av, 5.0); lo, ne, n, lev = conto(w, ff, cl, cv); v = voto(lo, ne, n, lev); dd = np.cumsum(ne[IN]); righe.append(dict(u=u, gr=gr, b=b, av=av, leva=round(lev[IN].mean(), 2), dd=round((dd - np.maximum.accumulate(dd)).min() * 100, 1), **v)); print(righe[-1], flush=True)
    pd.DataFrame(righe).to_csv(DOVE / "f17.csv", index=False)
