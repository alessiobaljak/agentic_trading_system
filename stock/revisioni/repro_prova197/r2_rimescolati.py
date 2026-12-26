"""2. Condizione 7 con seme del revisore: punteggi scambiati a caso fra i titoli dello stesso giorno (V0 e V1), poi scambi solo fra titoli simili per prezzo e oscillazione.
Uso: python3 r2_rimescolati.py V0|V1 giri [simili]"""
import sys
from base import *
v, giri = sys.argv[1], int(sys.argv[2]); simili = len(sys.argv) > 3; n, K, az = 10, 3e4, .0043; netto = v == "V1"; parte = K / 2 / n
R = {}
rng = np.random.default_rng(20261226 + (v == "V1") + 10 * simili)
for et in FILE:
    Z, w = leggi(et); Z = Z[(Z.P1 * 1.01 <= parte) & Z.V2.notna()].reset_index(drop=True); cal = pd.DatetimeIndex(w.index); c = tasso(cal) / 2
    q = np.floor(parte / (Z.P1 * 1.01)).to_numpy(); val = q * Z.ch.to_numpy(); y = Z.y.fillna(0).to_numpy(); com = 2 * az * q; fisse = SEC + 2e-4
    lu = (val * (y - fisse) - com) / K; co = (val * (-y - fisse - PRESTITO / 360 * Z.giorni.fillna(0).to_numpy()) - com) / K; corto = ~(Z.giu.to_numpy() < SSR); V2 = Z.V2.to_numpy(); cc = 2 * az / Z.P1.to_numpy() if netto else np.zeros(len(Z))
    if simili:
        o = pd.concat([pd.read_parquet(D + f, columns=["g", "sim", "osc_g"]) for f in (f"p176_{et}.parquet", f"p176_500_{et}.parquet")]).drop_duplicates(["g", "sim"]); o = Z[["g", "sim"]].merge(o, on=["g", "sim"], how="left").osc_g
        cp = Z.groupby("g").P1.rank(pct=True); co_ = o.groupby(Z.g).rank(pct=True); gr = (np.minimum((cp * 5).astype(int), 4) * 10 + np.minimum((co_ * 8).fillna(8).astype(int), 8)).to_numpy(); print(et, "senza oscillazione %.1f%%" % (100 * o.isna().mean()))
    g = Z.g.to_numpy(); t = np.flatnonzero(np.r_[True, g[1:] != g[:-1], True]); X = np.zeros((len(cal), giri)); pos = {pd.Timestamp(k): i for i, k in enumerate(cal)}
    for a, b in zip(t[:-1], t[1:]):
        m = b - a
        if m < 2 * n + 20: continue
        d = pos[pd.Timestamp(g[a])]; ok = corto[a:b]; s0 = V2[a:b]; k = cc[a:b]; L_, C_ = lu[a:b], co[a:b]
        if simili: ordine = np.argsort(gr[a:b], kind="stable"); gg = gr[a:b][ordine]
        for s in range(giri):
            if simili:
                r = rng.random(m); p = np.empty(m, int); p[ordine] = np.lexsort((r, gr[a:b])); z = s0[p]          # scambio dentro il gruppo
            else: z = s0[rng.permutation(m)]
            i = np.argpartition(-(z - k), n)[:n]; h = z + k; h = np.where(ok, h, np.inf); h[i] = np.inf; j = np.argpartition(h, n)[:n]; X[d, s] = L_[i].sum() + C_[j].sum()
    R[et] = (pd.DataFrame(X + c[:, None], index=cal), w)
    print(et, "mediana %.2f  95o %.2f  max %.2f" % tuple(np.quantile([ann(R[et][0][s]) for s in range(giri)], (.5, .95, 1))), flush=True)
A, w = R["sviluppo"]; B, w2 = R["chiuso"]; nn = ~w.index.year.isin([2020, 2021]); y = w.index.year; wa = {a: np.prod(1 + w[y == a]) for a in range(2018, 2025)}
c1 = [ann(A[s]) > ann(w) and dis(A[s]) >= dis(w) and ann(B[s]) > ann(w2) and dis(B[s]) >= dis(w2) for s in A]; c2 = [ann(A[s][nn]) > ann(w[nn]) for s in A]; c4 = [sum(np.prod(1 + A[s][y == a]) > wa[a] for a in wa) >= 4 for s in A]
print(v, "simili" if simili else "a caso", giri, "giri: passano 1:", sum(c1), " 2:", sum(c2), " 4:", sum(c4), " insieme:", sum(p and q and r for p, q, r in zip(c1, c2, c4)))
