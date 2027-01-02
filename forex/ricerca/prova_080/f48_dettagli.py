"""Famiglia 48: dettagli delle tre ricette: perdita peggiore dentro la notte minuto per minuto, giorni famosi, quota per valuta, trimestri, spese doppie, segnali mescolati con pendenza fissa, ripetizioni a blocchi."""
from forex.ricerca.prova_080.prove import *
from forex.ricerca.prova_080 import ricette as R
def minuto_per_minuto(op, g):
    M = np.load(ar.DATI / "p080" / "min1.npy", mmap_mode="r"); 
    from forex.ricerca.prova_080.motore import GG
    j_ = [TUTTE.index(c) for c in COPPIE]; o = pd.DataFrame(op, columns="g ora c dv pos costo sl".split()); o["g"] = pd.to_datetime(o.g); o["m"] = o.ora.str[:2].astype(int) * 60 + o.ora.str[3:].astype(int); k = {c: i for i, c in enumerate(COPPIE)}; w = np.zeros(len(COPPIE)); peggio = []
    righe = [(a, b, x) for (a, b), x in o.groupby(["g", "m"])]; 
    for i, (d, m, x) in enumerate(righe):
        for r in x.itertuples(): w[k[r.c]] = r.pos
        if i + 1 == len(righe) or not w.any(): continue
        d2, m2, _ = righe[i + 1]; a, b = GG.get_indexer([d, d2]); 
        if a < 0 or b < 0 or b - a > 2: continue
        tratti = [np.asarray(M[a, m:1440 if b > a else m2 + 1][:, j_], "f8")] + [np.asarray(M[z, 0:(m2 + 1 if z == b else 1440)][:, j_], "f8") for z in range(a + 1, b + 1)]
        p = pd.DataFrame(np.vstack(tratti)).ffill().bfill().to_numpy(); q = np.where(w != 0)[0]; e = ((p[:, q] / p[0, q] - 1) * w[q]).sum(1); peggio.append((d.date(), round(float(np.nanmin(e)) * 100, 2), round(float(e[-1]) * 100, 2)))
    return sorted(peggio, key=lambda z: z[1])[:6]
if __name__ == "__main__":
    d = dati(); g = d[0]; A = np.asarray(g.year); val = sorted({c[:3] for c in COPPIE} | {c[3:] for c in COPPIE})
    tutte = [es.sharpe(calcola(RICETTE[N], d)[0].netto.to_numpy()) for N in (1, 2, 3)]
    for N in (1, 2, 3):
        s, op, pe, W, pc = prova(f"ricetta {N}", RICETTE[N], d); x = s.netto
        q = x.groupby([x.index.year, x.index.quarter]).sum() * 100; print("  trimestri", [round(float(v), 1) for v in q]); tot = pc.sum(0); v_ = {v: 0.0 for v in val}
        for j, c in enumerate(COPPIE): v_[c[:3]] += tot[j] / 2; v_[c[3:]] += tot[j] / 2
        print("  quota per valuta (meta a ogni gamba) %", {k: round(a / tot.sum() * 100) for k, a in sorted(v_.items(), key=lambda z: -z[1])}); print("  coppie in guadagno", int((tot > 0).sum()), "su", int((tot != 0).sum()))
        print("  giorni famosi %", {k: round(float(x.get(pd.Timestamp(k), np.nan)) * 100, 2) for k in ("2016-06-24", "2016-10-07", "2016-11-09", "2018-08-10", "2019-01-03", "2020-03-18")}, "peggior giorno", round(x.min() * 100, 1)); print("  dentro la notte, le peggiori:", minuto_per_minuto(op, g))
        giri = s.mosso.sum() / 2; print("  ordini", len(op), "giorni con posizioni", int((s.leva > 0).sum()), "lordo per giro", round(s.lordo.sum() / giri * 1e4, 2), "netto", round(s.netto.sum() / giri * 1e4, 2)); prova("  spese doppie", RICETTE[N], d, mult=2.0)
        r = np.random.default_rng(3); v = x.to_numpy(); b = 20; sh = []
        for _ in range(2000): i = (r.integers(0, len(v) - b, len(v) // b + 1)[:, None] + np.arange(b)).ravel()[:len(v)]; sh.append(es.sharpe(v[i]))
        print("  Sharpe, ripetizioni a blocchi di 20 giorni: 5, 50, 95 su 100", np.quantile(sh, [.05, .5, .95]).round(2), "probabilita con 3 ricette", end=" "); rr = es.sharpe(v) / 260 ** .5; n = es.giorni_efficaci(v); from scipy import stats as st; den = np.sqrt(1 - st.skew(v) * rr + (st.kurtosis(v) + 2) / 4 * rr ** 2); r0 = es.soglia_versioni(tutte, len(v)) / 260 ** .5; print(round(float(st.norm.cdf((rr - r0) * np.sqrt(n - 1) / den)), 3))
