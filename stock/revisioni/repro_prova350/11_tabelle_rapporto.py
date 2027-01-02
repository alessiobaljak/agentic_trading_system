"""Numeri finali del rapporto: leva e momento con e senza 2020 e 2021 (somma fissa 1,1817 di tutto il periodo e pari oscillazione), spese in piu', tasse al centesimo, scenari sommati."""
import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, pandas as pd
import base as b
t = pd.read_parquet(b.TMP / "titoli_aste.parquet"); n = pd.DatetimeIndex(sorted(t.g.unique())); c = b.contanti(n); m, _ = b.somma_v0(n); sp = b.spy(n); Y = n.year; k = lambda z: pd.Series(float(z), index=n)
o, f, v, p = (b.rifai(t, a, c)[0] for a in (k(1), k(m.mean()), m, k(1.44)))
for nome, i in (("tutto", Y > 0), ("senza 2020", Y != 2020), ("senza 2021", Y != 2021), ("senza 2020-21", ~Y.isin([2020, 2021])), ("2021-24", Y >= 2021)):
    a = [100 * b.annuo(z[i]) for z in (o, f, v, p, sp)]; print(f"{nome:14s} originale {a[0]:.2f} fissa 1,18 {a[1]:.2f} V0 {a[2]:.2f} fissa 1,44 {a[3]:.2f} SPY {a[4]:.2f} | leva {a[1]-a[0]:.2f} momento {a[2]-a[1]:.2f} | oscillazione V0 {100*v[i].std()*252**.5:.1f} fissa 1,44 {100*p[i].std()*252**.5:.1f} | discesa V0 {100*b.discesa(v[i]):.1f} fissa 1,44 {100*b.discesa(p[i]):.1f}")
cor = t.lato < 0; con = cor & t.scende.notna() & t.ieri.notna(); vero = (t.scende <= -.10) | (t.ieri <= -.10); sti = cor & np.where(con, vero, (t.apre <= -.08) | (t.cert_ieri <= -.08))
def cent(mm, ma):
    q = np.floor(t.g.map(mm) * 200 / (t.P1 * 1.01)) * (1 if ma is None else ma); w = q * t.ch; a = (np.ceil(w * 20.6e-6 * 100 - 1e-9) / 100 - w * 20.6e-6) + (np.ceil(q * .000166 * 100 - 1e-9) / 100 - q * .000166); return a.groupby(t.g).sum() / 1e4
for nome, ma in (("", None), ("senza corti sotto divieto", (~sti).to_numpy())):
    for e in (0, 1e-4, 2e-4):
        for ce in (False, True):
            x = b.rifai(t, m, c, e, maschera=ma)[0] - (cent(m, ma) if ce else 0); a, g = b.anni(x), b.anni(x - c); print(f"V0 {nome} +{1e4*e:g} pb {'tasse al centesimo' if ce else ''}: {100*b.annuo(x):.2f} disc {100*b.discesa(x):.1f} t {b.t_robusto(x-c):.2f} | 21-24 conto {[round(a[y],1) for y in range(2021,2025)]} oltre {[round(g[y],1) for y in range(2021,2025)]}")
lo, lv = np.log1p(o), np.log1p(v); print("quota 2020-21 del guadagno: originale", round(lo[Y.isin([2020,2021])].sum()/lo.sum(), 2), "V0", round(lv[Y.isin([2020,2021])].sum()/lv.sum(), 2)); d = (v - f); print("dove nasce il vantaggio sulla somma fissa, punti di conto sommati per anno", (100 * d.groupby(Y).sum()).round(1).to_dict())
