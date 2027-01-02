"""Famiglia 28: la notte del cambio di Londra con il segnale pulito: tolta la parte spiegata da borsa e oro, e tolto il pezzo che gli ultimi minuti hanno gia rovesciato. Pendenza fissa e imparata."""
from forex.ricerca.prova_080.f22_scansione import *
from forex.ricerca.prova_080.f10_altri import SA, pr
import itertools
def spiegata(x, a, b, n=120, quali=(0, 1), cresta=1e-7):
    """Parte di x (movimento da a a b) spiegata dal movimento di borsa e oro nello stesso tratto, pesi degli ultimi n giorni (finiti il giorno prima)."""
    ra = np.nan_to_num(np.log(pr(SA, posto("LO", b)) / pr(SA, posto("LO", a))))[:, list(quali)]; ra = np.clip(ra, -.03, .03); X0 = np.nan_to_num(np.clip(x, -.03, .03)); out = np.zeros_like(x); k = len(quali); A_ = np.zeros((k, k)); B_ = np.zeros((k, 48))
    for t in range(len(GG)):
        if t >= n: out[t] = ra[t] @ np.linalg.solve(A_ + cresta * np.eye(k), B_)
        A_ += np.outer(ra[t], ra[t]); B_ += np.outer(ra[t], X0[t])
        if t >= n: A_ -= np.outer(ra[t - n], ra[t - n]); B_ -= np.outer(ra[t - n], X0[t - n])
    return out
def segnale_fix(e=962, pulisci=True, concorda=True, a=930):
    R5, R25 = lg(e - 1) - lg(e - 7), lg(e - 7) - lg(a)
    X = R5 + (R25 * (np.sign(R5) == np.sign(R25)) if concorda else R25)
    return X - (spiegata(X, a, 960) if pulisci else 0)
def con_pendenza(X, e, u):
    y = lm(u) - lm(e); b = {a: pendenza(X, y, G10P, a) for a in range(2016, 2021)}; return X * np.array([b.get(a, 0) for a in GA])[:, None], b
if __name__ == "__main__":
    for e in (961, 962):
        for pu, co in itertools.product((False, True), (False, True)):
            X = segnale_fix(e, pu, co)
            for nome, J in (("v28+s", G10P), ("tutte", TUTTE_BU)):
                print(e, "senza borsa" if pu else "intero     ", "concorde" if co else "tutto   ", nome, "fissa .27", giudica(*corsa([-.27 * X], [e], 540, J, av=25)), flush=True)
                A_, b = con_pendenza(X, e, 1980); print("      imparata", {k: round(float(v), 2) for k, v in b.items()}, giudica(*corsa([A_], [e], 540, J, av=25)), flush=True)
