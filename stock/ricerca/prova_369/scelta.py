"""Prova 369: le 10.700 combinazioni sommate per giorno e la scelta delle 20 regole al 1° gennaio di ogni anno."""
import itertools
import mattoni as MT            # prima di numpy: imposta un solo processore
import numpy as np

USCITE = (1, 3, 5, 10)
COMBI = [c for r in (1, 2, 3) for c in itertools.combinations(range(40), r)]


def maschera(M, c):
    m = M[:, c[0]]
    for i in c[1:]:
        m = m & M[:, i]
    return m


def per_giorno(B):
    """Per ogni combinazione: casi per giorno di segnale e somma degli eccessi per giorno, per le 4 uscite."""
    n = len(B["giorni"])
    v = B["vale"]
    M = np.asfortranarray(B["M"][v]); g = B["g"][v]; E = np.asfortranarray(B["E"][v])
    N = np.zeros((len(COMBI), n), np.int16); S = np.zeros((4, len(COMBI), n), np.float32)
    for i, c in enumerate(COMBI):
        x = np.flatnonzero(maschera(M, c))
        if not len(x):
            continue
        gx = g[x]
        N[i] = np.bincount(gx, minlength=n)
        for j in range(4):
            S[j, i] = np.bincount(gx, weights=E[x, j], minlength=n)
    return N, S, (M, g)


def voto(n, s, h):
    giorni = n > 0
    x = s[giorni].astype(np.float64) / n[giorni]
    T = len(x)
    if T <= h + 1:
        return -np.inf
    u = x - x.mean()
    v = float(u @ u) / T
    for k in range(1, h + 1):
        v += 2.0 * (1 - k / (h + 1)) * float(u[k:] @ u[:-k]) / T
    return float(x.mean() / np.sqrt(v / T)) if v > 0 else -np.inf


def scegli(anno, F, S, giorni_F, giorni_S):
    """F, S = risultati di per_giorno. anno None = regole della C (solo F). Rende le 20 regole (o meno) in ordine di voto."""
    ammesse = np.ones((len(COMBI), 4), bool)
    dati = {}
    usa_S = anno is not None and anno >= 2017
    for nome, P, giorni in (("F", F, giorni_F), ("S", S, giorni_S)):
        if nome == "S" and not usa_S:
            continue
        N, Som, _ = P
        ultimo = len(giorni) - 1 if nome == "F" else int((giorni.year < anno).sum()) - 1
        for j, h in enumerate(USCITE):
            fine = max(ultimo - h + 1, 0)          # segnali i cui casi chiudono entro l'ultimo giorno
            casi = N[:, :fine].sum(1, dtype=np.int64)
            somma = Som[j, :, :fine].sum(1, dtype=np.float64)
            ok = (somma > 0) & (casi >= (100 if nome == "F" else 300))
            if nome == "S":
                ok &= (N[:, :fine] > 0).sum(1) >= 100
            ammesse[:, j] &= ok
            dati[nome, j] = (fine, casi, somma)
    blocco = "S" if usa_S else "F"
    N, Som, (M, g) = S if usa_S else F
    cand = []
    for i, j in zip(*np.nonzero(ammesse)):
        fine = dati[blocco, j][0]
        t = voto(N[i, :fine], Som[j, i, :fine], USCITE[j])
        if np.isfinite(t):
            cand.append((-t, int(i), int(j)))
    cand.sort()
    prese, masche = [], []
    for meno_t, i, j in cand:
        fine = dati[blocco, j][0]
        m = maschera(M, COMBI[i]) & (g < fine)
        a = int(m.sum())
        doppia = False
        for b_m, b in masche:
            com = int(np.count_nonzero(m & b_m))
            if com > 0.5 * (a + b - com):
                doppia = True
                break
        if doppia:
            continue
        masche.append((m, a))
        f_F = dati["F", j]
        r = dict(combo=list(COMBI[i]), uscita=USCITE[j], voto=-meno_t, casi_F=int(f_F[1][i]), ecc_F=float(f_F[2][i] / f_F[1][i]))
        if usa_S:
            f_S = dati["S", j]
            r.update(casi_S=int(f_S[1][i]), ecc_S=float(f_S[2][i] / f_S[1][i]))
        prese.append(r)
        if len(prese) == 20:
            break
    return prese, int(ammesse.sum())
