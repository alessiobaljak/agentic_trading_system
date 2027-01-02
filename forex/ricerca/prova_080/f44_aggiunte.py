"""Famiglia 44: aggiunte alla ricetta insieme: pendenza di partenza, pendenze per valuta, segnale della borsa di 5 giorni, giorno della settimana, avversione diversa a fine mese, freno quando il mercato è agitato."""
from forex.ricerca.prova_080 import motore_prove as MP
from forex.ricerca.prova_080.prove import *
from forex.ricerca.prova_080.f41_insieme import mese
def prova2(nome, r, dd, **k): s, op, pe, W, pc = MP.calcola(r, dd, **k); print(f"{nome:44s}", voto(s), flush=True); return s, op, pe, W, pc
def base_dati(d):
    g, E, T, Z, CH = d; k = len(COPPIE); F = np.log(Z[961] / Z[930]); v = ampiezza(np.log(Z[960])); dopo = lambda x: np.vstack([x[1:], np.full((1, k), np.nan)]); y = np.log(dopo(E[MATTINA]) / E[DECISIONE]); return g, F, v, np.where(np.abs(y) < .15, y, np.nan)
def somme(F, y, v, g, a, cols):
    q = np.asarray((g >= INIZIO_FINESTRA) & (g.year < a)); x, z = np.clip(F[q][:, cols] / v[q][:, cols], -3, 3), np.clip(y[q][:, cols] / v[q][:, cols], -5, 5); ok = np.isfinite(x) & np.isfinite(z); return np.where(ok, x * z, 0).sum(), np.where(ok, x * x, 0).sum(), q.sum()
def pend_prior(F, y, v, g, cols, b0=-.2, giorni=250, anni=range(2016, 2021)):
    out = {}
    for a in anni: xy, xx, n = somme(F, y, v, g, a, cols); w0 = xx / n * giorni; out[a] = (w0 * b0 + xy) / (w0 + xx)
    return out
if __name__ == "__main__":
    d = dati(); r1 = {**BASE, "mese": mese()}; g, F, v, y = base_dati(d); cols = [COPPIE.index(c) for c in IMPARA]; A = np.asarray(g.year)
    prova2("insieme", r1, d)
    for b0, n in ((-.2, 125), (-.2, 250), (-.2, 500), (-.25, 250)): pf = pend_prior(F, y, v, g, cols, b0, n); print({k: round(x, 3) for k, x in pf.items()}); prova2(f"pendenza di partenza {b0} pesa {n} giorni", r1, d, pend_fisse=pf)
    pf = pend_prior(F, y, v, g, cols); prova2("  la stessa, solo cambio", BASE, d, pend_fisse=pf)
    val = sorted({c[:3] for c in COPPIE} | {c[3:] for c in COPPIE}); EUR = {"EUR", "GBP", "CHF"}
    for tau in (.03, .05, .1):                                               # pendenza per coppia stretta verso quella comune
        pes = np.zeros_like(F)
        for a in range(2016, 2021):
            for j in range(len(COPPIE)):
                xy, xx, n = somme(F, y, v, g, a, [j]); b = xy / xx; q = np.asarray((g >= INIZIO_FINESTRA) & (g.year < a)); e = np.clip(y[q][:, j] / v[q][:, j], -5, 5) - b * np.clip(F[q][:, j] / v[q][:, j], -3, 3); se = np.nanstd(e) / xx ** .5; w = tau ** 2 / (tau ** 2 + se ** 2); pes[A == a, j] = min(0, w * b + (1 - w) * pf[a])
        prova2(f"pendenza per coppia tau {tau}", r1, d, pesi=pes)
    I = ar.indici()["USD"].dropna(); l = np.log(I[~I.index.duplicated()]).reindex(g, method="ffill", limit=6); r5 = np.nan_to_num((l.shift(1) - l.shift(6)).to_numpy()); _, fm = borsa_del_mese(g); vd = verso_dollaro()
    for s_ in (.0001, .0002, .0004): prova2(f"borsa di 5 giorni {s_}", r1, d, pend_fisse=pf, piu=np.outer(np.where(fm > 2, -np.clip(r5 / .02, -1, 1) * s_, 0), vd))
    fase = (fm <= 2); 
    for a1, a2 in ((10, 15), (10, 20), (8, 12), (12, 12), (15, 10)): prova2(f"avversione {a1}, fine mese {a2}", r1, d, pend_fisse=pf, avv=np.where(fase, float(a2), float(a1)))
    for t1, t2 in ((5, 4), (5, 3), (4, 4), (3, 5)): prova2(f"tetto {t1}, fine mese {t2}", r1, d, pend_fisse=pf, tetti=np.where(fase, float(t2), float(t1)))
