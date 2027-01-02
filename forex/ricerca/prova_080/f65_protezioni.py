"""Famiglia 65: protezioni e obiettivi sulla notte del cambio di Londra (ricetta 2): per tutto il conto e per ogni posizione, guardati ogni 5 minuti fuori dalle ore attorno alle 17:00 di New York; spese uguali a chi aspetta la mattina."""
from forex.ricerca.prova_080.prove import *
from forex.ricerca.prova_080.motore import GG
if __name__ == "__main__":
    d = dati(); g = d[0]; s, op, pe, W, pc = calcola(RICETTE[2], d); M = np.load(ar.DATI / "p080" / "min1.npy", mmap_mode="r"); jj = [TUTTE.index(c) for c in COPPIE]; gg = g[np.asarray(g.year) >= 2016]; i0 = GG.get_indexer(gg); i1 = GG.get_indexer(list(gg[1:]) + [gg[-1]]); F = np.log(d[3][960] / d[3][930])[np.asarray(g.year) >= 2016]
    passi1, passi2 = np.arange(961, 1436, 5), np.arange(1, 541, 5); ok_ora = np.r_[(passi1 < 1305) | (passi1 > 1410), np.ones(len(passi2), bool)]; conto_, posiz = [], []
    fine = []; base = []
    for t in range(len(gg) - 1):
        w = W[t]; K = np.where(np.abs(w) > 1e-9)[0]
        if len(K) == 0 or i0[t] < 0 or i1[t] < 0: conto_.append(None); continue
        P_ = np.vstack([np.asarray(M[i0[t], passi1][:, jj], "f8")[:, K], np.asarray(M[i1[t], passi2][:, jj], "f8")[:, K]]); P_ = pd.DataFrame(P_).ffill().bfill().to_numpy(); r = (P_ / P_[0] - 1) * w[K]; conto_.append((r, np.abs(F[t, K]) * np.abs(w[K])))
    costo = (s.costi - s.notti).to_numpy()
    def esito(fun): x = np.array([0.0 if c is None else fun(*c) for c in conto_] + [0.0]); return x
    def stampa(n, x): y = x - costo; A = np.asarray(gg.year); print(f"{n:52s} Sharpe lordo {es.sharpe(x):5.2f} netto {es.sharpe(y):5.2f} punti l'anno {y.mean() * 26000:5.1f} peggior notte {y.min() * 100:5.1f}", [round(float(y[A == a].sum() * 100), 1) for a in range(2016, 2021)])
    stampa("si aspetta la mattina", esito(lambda r, f: r[-1].sum()))
    def conto_intero(r, giu, su):
        e = r.sum(1); q = ok_ora & ((e <= -giu) | (e >= su)); k = np.argmax(q) if q.any() else len(e) - 1; return e[min(k + 1, len(e) - 1)]
    for giu in (.005, .01, .02, .03, 9): 
        for su in (.005, .01, .02, .03, 9):
            if giu == 9 and su == 9: continue
            stampa(f"conto: protezione {giu}, obiettivo {su}", esito(lambda r, f: conto_intero(r, giu, su)))
    def per_pos(r, f, giu, su):
        tot = 0.0
        for j in range(r.shape[1]): q = ok_ora & ((r[:, j] <= -giu * f[j]) | (r[:, j] >= su * f[j])); k = np.argmax(q) if q.any() else len(r) - 1; tot += r[min(k + 1, len(r) - 1), j]
        return tot
    for giu in (1., 2., 99.):
        for su in (.25, .5, 1., 2., 99.):
            if giu == 99. and su == 99.: continue
            stampa(f"posizione: protezione {giu} F, obiettivo {su} F", esito(lambda r, f: per_pos(r, f, giu, su)))
