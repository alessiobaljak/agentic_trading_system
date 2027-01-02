"""Domande 3, 4, 5: scelta del momento contro sola leva, spese in piu', anni dal 2021. Con e senza 2020 e 2021."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
pd.set_option("display.width", 250, "display.max_columns", 40)
t = b.titoli(); notti = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(notti); sp = b.spy(notti); m, _ = b.somma_v0(notti)
k = lambda v: pd.Series(float(v), index=notti)
Y = notti.year
insiemi = {"tutto": np.ones(len(notti), bool), "senza 2020-21": ~Y.isin([2020, 2021]), "senza 2020": Y != 2020, "2021-24": Y >= 2021, "2022-24": Y >= 2022, "2018-19": Y <= 2019}
# 1. scomposizione
R = []
for e in (0, 1e-4, 2e-4, 3e-4, 5e-4):
    o, v, f = (b.rifai(t, x, c, e)[0] for x in (k(1), m, k(m.mean())))
    for n, i in insiemi.items():
        fi = f if n == "tutto" else b.rifai(t, k(m[i].mean()), c, e)[0]                 # somma fissa con la media di QUEI giorni
        # leva fissa con la stessa oscillazione della V0
        sv = v[i].std()
        r1 = (o - c * .5)[i]; kk = sv / r1.std()
        u = (o - .5 * c)                                                            # guadagno per unita' di somma, senza contanti
        st = (kk * u + c * max(0, 1 - kk / 2))[i]
        R.append(dict(spesa=f"{1e4*e:g} pb", giorni=n, m_medio=round(m[i].mean(), 3), originale=100*b.annuo(o[i]), fissa=100*b.annuo(fi[i]), V0=100*b.annuo(v[i]), leva=100*(b.annuo(fi[i])-b.annuo(o[i])), momento=100*(b.annuo(v[i])-b.annuo(fi[i])),
                      m_stessa_osc=round(kk, 2), stessa_osc=100*b.annuo(st), SPY=100*b.annuo(sp[i]), t_V0=b.t_robusto((v-c)[i]), t_orig=b.t_robusto((o-c)[i]), sh_V0=b.sharpe((v-c)[i]), sh_orig=b.sharpe((o-c)[i]), sh_SPY=b.sharpe((sp-c)[i]), disc_V0=100*b.discesa(v[i]), disc_orig=100*b.discesa(o[i]), disc_fissa=100*b.discesa(fi[i]), disc_SPY=100*b.discesa(sp[i])))
R = pd.DataFrame(R); R.to_csv(b.TMP / "scomposizione.csv", index=False); print(R.round(2).to_string())
# 2. anni, sul conto e oltre gli interessi (composto e somma), per spesa
print("\nanni")
for e in (0, 1e-4, 2e-4, 3e-4, 5e-4):
    for nome, x in (("V0", m), ("originale", k(1))):
        v = b.rifai(t, x, c, e)[0]
        a, o = b.anni(v), b.anni(v - c); ci = b.anni(c)
        som = {int(y): 100 * s.sum() for y, s in (v - c).groupby((v - c).index.year)}
        print(f"{1e4*e:g} pb {nome:9s} conto", {y: round(z, 1) for y, z in a.items()}, "| meno interessi", {y: round(min(z, a[y] - ci[y], som[y]), 1) for y, z in o.items()})
# 3. pareggio per anno: quanta spesa per lato in piu' azzera l'anno oltre gli interessi
v0 = b.rifai(t, m, c, 0)[1]; x0 = v0.netto / 1e4 - c; val = v0.val / 1e4
print("\nspesa per lato in piu' che azzera l'anno oltre gli interessi (punti base):", {int(y): round(1e4 * x0[Y == y].sum() / (2 * val[Y == y].sum()), 2) for y in range(2018, 2025)}, "tutto", round(1e4 * x0.sum() / (2 * val.sum()), 2))
lordi = v0.guadagno.groupby(Y).sum() / v0.val.groupby(Y).sum() * 1e4
print("guadagno lordo per notte, punti base della somma scambiata:", lordi.round(2).to_dict(), "| commissioni pb andata e ritorno", (v0.com.groupby(Y).sum() / v0.val.groupby(Y).sum() * 1e4).round(2).to_dict())
# 4. dipendenza del guadagno per unita' da m
u = b.rifai(t, k(1), c * 0, 0)[0]
for n, i in insiemi.items():
    w, z = m[i], u[i]; be = np.cov(w, z)[0, 1] / w.var(); res = (z - z.mean() - be * (w - w.mean())); s = ((w - w.mean()) * res).to_numpy(); se = (b.nw(s, 20) * len(s)) ** .5 / (w.var() * (len(s) - 1))
    print(f"{n:14s} pendenza del guadagno per unita' su m: {1e4*be:.1f} pb per 1 di m, t {be/se:.2f}; media per unita' con m>1,5 {1e4*z[w>1.5].mean():.1f} pb ({(w>1.5).sum()} notti), fra 1 e 1,5 {1e4*z[(w>1)&(w<=1.5)].mean():.1f} ({((w>1)&(w<=1.5)).sum()}), m=1 {1e4*z[w==1].mean():.1f} ({(w==1).sum()})")
print("per anno, m>1,5 contro m<=1,5 (pb per notte, per unita'):", {y: (round(1e4*u[(Y==y)&(m>1.5)].mean(), 1), int(((Y==y)&(m>1.5)).sum()), round(1e4*u[(Y==y)&(m<=1.5)].mean(), 1)) for y in range(2018, 2025)})
