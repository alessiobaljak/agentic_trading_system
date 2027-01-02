"""Famiglia 5: a ogni 5 minuti del giorno, il prezzo torna o segue dopo il movimento degli ultimi k minuti? Orologi di New York, Londra, Tokyo, Francoforte."""
from forex.ricerca.prova_080.motore import *
import sys
J = i28; righe = []
for z in ("LO", "NY", "TK"):
    for m in range(0, 1440, 5):
        p = posto(z, m)
        if np.isnan(p).mean() > .5: continue
        x = mny[p[~np.isnan(p)].astype(int)]
        if ((x >= 985) & (x < 1140)).mean() > .1: continue
        for k in (10, 30, 120):
            a = m - k; s = segnale(z, a, m) if a >= 0 else np.log(prendi(S, posto(z, m)) / prendi(S, posto(z, a + 1440, -1))); zz = zeta(s)
            for h in (60, 240, 720):
                u = m + h; f = prendi(P, posto(z, u % 1440, u // 1440)) / prendi(P, p) - 1; f[np.abs(f) > .2] = np.nan; 
                w = np.sign(zz) * (np.abs(zz) >= 1); M = np.zeros(48); M[J] = 1; w = w * M; ok = np.isfinite(w) & np.isfinite(f) & (w != 0); x = np.where(ok, w * f, 0).sum(1)[IN]; n = ok.sum(1)[IN]
                righe.append((z, f"{m // 60:02d}:{m % 60:02d}", k, h, n.sum(), x.sum() / n.sum() * 1e4, x.mean() / x.std() * len(x) ** .5, *[x[GA[IN] == y].sum() / max(1, n[GA[IN] == y].sum()) * 1e4 for y in range(2016, 2021)]))
t = pd.DataFrame(righe, columns="z ora k h n bp t a16 a17 a18 a19 a20".split()); t.to_csv(DOVE / "f5.csv", index=False)
for z in ("LO", "NY", "TK"):
    print(t[t.z == z].sort_values("t").head(22).round(2).to_string(index=False)); print(t[t.z == z].sort_values("t").tail(8).round(2).to_string(index=False))
print(t.groupby(["k", "h"])[["bp", "t"]].mean().round(2))
