"""Passo 8: da dove viene il guadagno. Uso: python3 08_da_dove.py <yahoo>"""
import sys; sys.dont_write_bytecode = True
import motore as m, pandas as pd, numpy as np
Y = sys.argv[1]; g, A, C, K, dv = m.prezzi(Y); su = m.stato(g); spy = m.spy_tenuto(Y, g, A.SPY.iloc[0]); c = m.contanti(g)
F = lambda s, al=(.9, .1, 0): m.conto(g, A, C, K, dv, s, al, (1, 0, 0))[0]
v1 = F(su); dl = np.log1p(v1) - np.log1p(spy); base = F(np.zeros(len(g), bool))
print("SPY col motore (intere)", round(m.mis(base)["tot"], 1), "| vantaggio log totale V1-SPY", round(dl.sum(), 4))
ini = np.flatnonzero(su & ~np.r_[False, su[:-1]]); fin = np.flatnonzero(su & ~np.r_[su[1:], False]); E = []
for a, b in zip(ini, fin): E.append((g[a].date(), g[b].date(), b - a + 1, dl.iloc[a:min(b + 2, len(g))].sum(), spy.iloc[a:min(b + 2, len(g))].sum(), a, b))
E = pd.DataFrame(E, columns=["dal", "al", "sedute", "vantaggio", "spy", "a", "b"]).sort_values("vantaggio", ascending=False)
print("episodi", len(E), "in guadagno contro SPY", (E.vantaggio > 0).sum(), "mediana", round(E.vantaggio.median(), 4), "media", round(E.vantaggio.mean(), 4), "t fra episodi", round(E.vantaggio.mean() / E.vantaggio.std() * len(E) ** .5, 2), "| fuori dagli episodi", round(dl.sum() - E.vantaggio.sum(), 4))
print((E.head(8)[["dal", "al", "sedute", "vantaggio", "spy"]]).round(3).to_string(index=False)); print("peggiori"); print(E.tail(4)[["dal", "al", "sedute", "vantaggio", "spy"]].round(3).to_string(index=False))
for n in (1, 2, 3, 5, 10):
    s = su.copy()
    for a, b in E.head(n)[["a", "b"]].to_numpy(): s[a:b + 1] = False
    x = F(s); z = m.mis(x); p, nn, _, _ = m.prob({"V1": x}, spy, c); print(f"senza i {n} episodi migliori: tot {z['tot']:.1f} disc {z['disc']:.1f} 2a {p:.3f}")
rng = np.random.default_rng(1); B = rng.choice(E.vantaggio.to_numpy(), (20000, len(E))).sum(1); print("episodi ripescati a caso: vantaggio >0 nel", round((B > 0).mean() * 100, 1), "% dei casi; 5-95%", np.quantile(B, [.05, .95]).round(3))
print("senza l'anno (vantaggio log per anno)", dl.groupby(g.year).sum().round(3).to_dict())
for an in ([2018], [2020], [2018, 2020]):
    k = ~np.isin(g.year, an); print("senza", an, "V1", round(m.mis(v1[k])["tot"], 1), "SPY", round(m.mis(spy[k])["tot"], 1), "2a", round(m.prob({"V1": v1[k]}, spy[k], c[k])[0], 3))
t = v1.sort_values(ascending=False); mm = (1 + v1).groupby(g.to_period("M")).prod() - 1
print("senza i 5 giorni migliori V1", round(m.mis(v1.drop(t.index[:5]))["tot"], 1), "SPY senza i suoi 5", round(m.mis(spy.drop(spy.nlargest(5).index))["tot"], 1), "| senza i 3 mesi migliori", round(100 * ((1 + mm.drop(mm.nlargest(3).index)).prod() - 1), 1), [str(q) for q in mm.nlargest(3).index])
q = (v1 - spy).nlargest(5); print("5 giorni con piu' vantaggio", {str(k.date()): round(100 * z, 2) for k, z in q.items()}, "somma", round(100 * q.sum(), 1), "su", round(100 * (v1 - spy).sum(), 1))
print("--- protezione o meno borsa? negli stessi giorni"); 
for w in (.9, .8, .6, .5, .4, .2, 0): x = F(su, (w, 0, 0)); z = m.mis(x); print(f"SPY {w:.0%}, contanti il resto (senza interessi): tot {z['tot']:.1f} disc {z['disc']:.1f} sh {z['sh']:.2f} 2a {m.prob({'V1': x}, spy, c)[0]:.3f}")
for nome, s, al in (("VIXY 10% sempre", np.ones(len(g), bool), (.9, .1, 0)), ("VIXY 10% solo quando p>=0", ~su, (.9, .1, 0))): z = m.mis(F(s, al)); print(nome, {k: round(q, 2) for k, q in z.items()})
# VIXY da apertura ad apertura nei giorni di segnale
o = A * 1.0; oo = (o.VIXY.shift(-1) * K.VIXY.shift(-1) / o.VIXY - 1); os_ = ((o.SPY.shift(-1) + dv.shift(-1)) / o.SPY - 1)
for nome, k in (("p<0", su), ("p>=0", ~su)):
    a, b = oo[k].dropna(), os_[k].dropna(); be = np.polyfit(b, a, 1); r = a - be[0] * b; print(f"{nome}: VIXY media {1e4*a.mean():.1f} pb/giorno (t {a.mean()/a.std()*len(a)**.5:.2f}), SPY {1e4*b.mean():.1f} pb (t {b.mean()/b.std()*len(b)**.5:.2f}), oscillazione SPY {b.std()*252**.5:.1%}, beta VIXY {be[0]:.2f}, VIXY oltre il beta {1e4*be[1]:.1f} pb (t {r.mean()/r.std()*len(r)**.5:.2f})")
k = su & (g.year != 2018) & (g.year != 2020); a = oo[k].dropna(); b = os_[k].dropna(); print("p<0 senza 2018 e 2020: giorni", len(a), "VIXY", round(1e4 * a.mean(), 1), "SPY", round(1e4 * b.mean(), 1))
big = spy < -.02; print("giorni SPY < -2%:", big.sum(), "differenza somma", round(100 * (v1 - spy)[big].sum(), 1), "| SPY > +2%:", (spy > .02).sum(), round(100 * (v1 - spy)[spy > .02].sum(), 1), "| altri", round(100 * (v1 - spy)[(spy.abs() <= .02)].sum(), 1))
# clima: SPY sopra/sotto la media a 200 sedute della sera prima
ys = m.yahoo(Y, "SPY").adj; f = (ys > ys.rolling(200).mean()).shift(1).reindex(g).to_numpy(bool)
for n, k in (("sopra la media a 200", f), ("sotto", ~f)): print("clima", n, k.sum(), "sedute: V1-SPY log", round(dl[k].sum(), 3), "giorni VIXY", (su & k).sum())
E.drop(columns=["a", "b"]).to_csv(m.Path(__file__).parent / "episodi.csv", index=False)
