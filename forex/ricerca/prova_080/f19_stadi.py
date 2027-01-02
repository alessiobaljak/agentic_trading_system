"""Famiglia 19: una notte sola con piu momenti d'entrata (16:02, 17:45, 20:30 di Londra), quote ottime, uscita la mattina dopo."""
from forex.ricerca.prova_080.f15_fix_coppie import *
from forex.ricerca.prova_080.ottimo import *
TUTTE_BU = [ix[c] for c in TUTTE if c not in LEGATE + ["USDTRY", "EURTRY"]]; G10P = i28 + [ix[c] for c in ("USDSEK", "USDNOK", "EURSEK", "EURNOK")]
def dopo(x): return np.vstack([x[1:], np.full((1, 48), np.nan)])
_c = {}
def spesa_a(m, dg=0):
    if (m, dg) not in _c: q = posto("LO", m - m % 5, dg); _c[(m, dg)] = (prendi(D, q), prendi(sc, q))
    return _c[(m, dg)]
def notte_():
    """Interesse della notte che comincia nel giorno GG (chi entra il giorno GG ed esce il giorno dopo)."""
    return NT[1], NT[-1]
def corsa(alfe, ore, uscita, J, av=15., tetto=5., n=120, da=2016, dett=False, mult=1.0, stringi=0.1, C=None):
    """alfe: lista di matrici; ore: minuti di Londra delle entrate; uscita: minuto del giorno dopo."""
    pr = [p(m) for m in ore] + [dopo(p(uscita))]; d = [spesa_a(m) for m in ore] + [spesa_a(uscita, 1)]; ff = pr[-1] / pr[0] - 1; ff = np.where(np.abs(ff) < .15, ff, np.nan)
    if C is None: C = covarianze(ff, n=n, stringi=stringi, sposta=1)
    A_ = np.stack([a[:, J] for a in alfe]); Pz = np.stack([x[:, J] for x in pr]); nl, nv = notte_()
    lo, co, nt, lev, W = stadi(A_, Pz, mult * np.stack([x[0][:, J] for x in d]), mult * np.stack([x[1][:, J] for x in d]), nl[:, J], nv[:, J], C[:, J][:, :, J], av, tetto, (GA >= da))
    return (lo, lo - co + nt, lev, W, co, nt) if dett else (lo, lo - co + nt, lev)
def giudica(lo, ne, lev, da=2016):
    q = GA >= da; v = voto(lo, ne, None, None, da); c = np.cumsum(ne[q]); v["dd"] = round((c - np.maximum.accumulate(np.maximum(c, 0))).min() * 100, 1); v["leva"] = round(lev[q].mean(), 2); v.pop("giri"); v.pop("lordo_bp"); v.pop("netto_bp"); v["lordo"] = round(lo[q].mean() * 26000, 1); return v
lg = lambda m: np.log(p(m))
if __name__ == "__main__":
    F = lg(961) - lg(930); R1745 = lg(1064) - lg(1035); R1745b = lg(1064) - lg(962); R2030 = lg(1229) - lg(1200)
    for nome, J in (("v28+s", G10P), ("tutte", TUTTE_BU)):
        for u in (480, 540, 600):
            print(nome, u, "solo 16:02", giudica(*corsa([-.25 * F], [962], u, J)))
            print(nome, u, "solo 17:45", giudica(*corsa([-.28 * R1745], [1065], u, J)))
            print(nome, u, "solo 20:30", giudica(*corsa([-.38 * R2030], [1230], u, J)))
            print(nome, u, "16:02+17:45", giudica(*corsa([-.25 * F, -.09 * F - .28 * R1745], [962, 1065], u, J)))
            print(nome, u, "tutti e tre", giudica(*corsa([-.25 * F, -.09 * F - .28 * R1745, -.09 * F - .1 * R1745 - .38 * R2030], [962, 1065, 1230], u, J)))
