"""3. Da dove viene il guadagno di V0 e V1: lati, titoli, prezzo, aste lontane dalle barre, giorni e mesi, volume d'asta."""
import glob
from base import *
def aste(cart):
    d = pd.concat([pd.read_parquet(x, columns=["sim", "g", "ap", "ap_n", "ch", "ch_n"]) for c in cart for x in glob.glob(D + c + "/*.parquet")]).drop_duplicates(["sim", "g"], keep="last"); return d
CA = {"sviluppo": ("aste500", "aste1500", "aste500c", "aste1500c"), "chiuso": ("aste500", "aste1500", "aste500c", "aste1500c", "aste1500x")}
if __name__ == "__main__":
    out = {}
    for et in FILE:
        Z, w = leggi(et); cal = w.index; c = tasso(cal); anniK = len(cal) / 252; nspy = Z.drop_duplicates("g").set_index("g").nspy.reindex(cal).fillna(0); A = aste(CA[et]); suc = dict(zip(cal[:-1], cal[1:]))
        for v, nt in (("V0", False), ("V1", True)):
            f = scelta(Z, 10, netto=nt); x, f = conto(Z, f, 10, c=c); print(f"\n===== {et} {v}: {riga(x)}; posizioni {len(f)}, titoli {f.sim.nunique()}, prezzo mediano {f.P1.median():.1f}, sotto 10 $ {100*(f.P1<10).mean():.0f}%, sotto 20 $ {100*(f.P1<20).mean():.0f}%, investito {f.groupby('g').val.sum().mean()/3e4:.3f}")
            # lati, punti di conto l'anno (somma semplice)
            for l, nome in ((1, "comprati"), (-1, "venduti")):
                k = f[f.lato == l]; s = k.groupby("g").pl.sum().reindex(cal).fillna(0) / 3e4; lo = k.lordo.sum() / 3e4 / anniK * 100; sp = k.spese.sum() / 3e4 / anniK * 100; b = np.cov(s, nspy)[0, 1] / nspy.var()
                print(f"  {nome}: lordo {lo:6.1f} punti l'anno, spese {sp:5.1f}, netto {100*s.mean()*252:6.1f} (t {tt(s):.2f}); lordo {1e4*(k.lato*k.y.fillna(0)).mean():.1f} pb a posizione (mediana {1e4*(k.lato*k.y.fillna(0)).median():.1f}), spese {1e4*(k.spese/k.val).mean():.1f} pb, beta notte {b:.2f}, netto tolto il mercato {100*(s-b*nspy).mean()*252:.1f} (t {tt(s-b*nspy):.2f}); per anno", (100 * s.groupby(s.index.year).sum()).round(1).to_dict())
            for l, nome in ((1, "solo comprati al 50% + contanti"), (-1, "solo venduti al 50% + contanti")): s = f[f.lato == l].groupby("g").pl.sum().reindex(cal).fillna(0) / 3e4 + c / 2; print(f"  conto {nome}: {riga(s)}", anni(s))
            s = f[f.lato == 1].groupby("g").pl.sum().reindex(cal).fillna(0) / 3e4 - .5 * nspy - 1e-4 + c / 2; print(f"  comprati coperti ogni notte con lo SPY venduto (0,01% per lato): {riga(s)}", anni(s))
            b = np.cov(x - c / 2, nspy)[0, 1] / nspy.var(); r = x - c / 2 - b * nspy; print(f"  tutto: beta notte {b:.2f}; oltre interessi e mercato {100*r.mean()*252:.1f} (t {tt(r):.2f})")
            # titoli
            t = f.groupby("sim").pl.sum().sort_values(ascending=False); T = t.sum(); print("  titoli: primi", (100 * t.head(8) / T).round(1).to_dict(), "| ultimi", (100 * t.tail(5) / T).round(1).to_dict(), "| primi 10 %.0f%%, primi 50 %.0f%%, in guadagno %.0f%%" % (100 * t.head(10).sum() / T, 100 * t.head(50).sum() / T, 100 * (t > 0).mean()))
            for m in (1, 5, 10, 25): via = set(t.index[:m]); s, _ = conto(Z, f[~f.sim.isin(via)], 10, c=c); f2 = scelta(Z[~Z.sim.isin(via)].reset_index(drop=True), 10, netto=nt); s2, _ = conto(Z, f2, 10, c=c); print(f"    tolti i {m} titoli migliori (visti dopo): posto vuoto {ann(s):.1f}%, posto preso dal titolo dopo {ann(s2):.1f}%")
            # posizioni, notti, mesi
            p = f.pl.sort_values(ascending=False); print("  posizioni: prime 5 %.1f%%, prime 50 %.0f%% del guadagno; in guadagno %.1f%%" % (100 * p.head(5).sum() / T, 100 * p.head(50).sum() / T, 100 * (f.pl > 0).mean())); m = x.groupby(x.index.to_period("M")).sum(); print("  mesi: primi 3 %.0f%% (%s); mesi in guadagno %.0f%%; notti in guadagno %.1f%%; notti migliori 5 = %.0f%%" % (100 * m.nlargest(3).sum() / m.sum(), ", ".join(map(str, m.nlargest(3).index)), 100 * (m > 0).mean(), 100 * (x > 0).mean(), 100 * x.nlargest(5).sum() / x.sum()))
            print("  notti peggiori", {str(a.date()): round(100 * b, 1) for a, b in x.nsmallest(5).items()}, "| migliori", {str(a.date()): round(100 * b, 1) for a, b in x.nlargest(5).items()})
            # prezzo
            f["fp"] = pd.cut(f.P1, [0, 7, 10, 20, 50, 100, 2000]); q = f.groupby(["lato", "fp"], observed=True).agg(n=("pl", "size"), punti=("pl", lambda s: s.sum() / 300 / anniK), lordo_pb=("lordo", lambda s: 1e4 * s.sum() / f.loc[s.index, "val"].sum())); print(q.round(1).unstack(0).to_string())
            # aste e barre
            sc = (f.y0 - f.yb).abs(); print("  asta contro barra: oltre 0,5/1/2/3/5%:", [int((sc > z).sum()) for z in (.005, .01, .02, .03, .05)], "| punti l'anno dalle posizioni oltre 1%%: %.1f, oltre 3%%: %.1f" % (f.pl[sc > .01].sum() / 300 / anniK, f.pl[sc > .03].sum() / 300 / anniK))
            for z in (.03, .02, .01, .005, 0): g = f.assign(y2=np.where(sc > z, f.lato * np.fmin(f.lato * f.y0, f.lato * f.yb), f.y0)); s, _ = conto(Z, g, 10, c=c, y="y2"); print(f"    prezzo peggiore fra asta e barra oltre {100*z:g}%: {riga(s)}")
            s, _ = conto(Z, f, 10, c=c, y="yb"); s0, _ = conto(Z, f, 10, c=c, y="y0"); print(f"    solo barre {riga(s)}; solo aste {riga(s0)}")
            print("  chiusura lontana dalle 15:45 oltre 5/10/15%:", [int(((f.ch0 / f.P1 - 1).abs() > z).sum()) for z in (.05, .1, .15)], "senza prezzo dopo:", int(f.y.isna().sum()), "| notti oltre 20/40%:", int((f.y.abs() > .2).sum()), int((f.y.abs() > .4).sum()))
            for z in (.4, .2, .1): s, _ = conto(Z, f[f.y.abs().fillna(0) <= z], 10, c=c); print(f"    senza le notti oltre {100*z:g}%: {riga(s)}")
            # volume d'asta
            f["g1"] = f.g.map(suc); h = f.merge(A.rename(columns={"ch": "c_", "ap": "_a"})[["sim", "g", "ch_n", "c_"]], on=["sim", "g"], how="left").merge(A[["sim", "g", "ap_n", "ap"]].rename(columns={"g": "g1"}), on=["sim", "g1"], how="left"); h["uc"] = h.ch_n * h.c_; h["ua"] = h.ap_n * h.ap
            print("  volume d'asta noto: chiusura %.1f%%, apertura %.1f%% delle posizioni (gli altri: societa' aggiunte)" % (100 * h.uc.notna().mean(), 100 * h.ua.notna().mean()), "| mediana $ chiusura %.0f, apertura %.0f; 5o centile %.0f e %.0f" % (h.uc.median(), h.ua.median(), h.uc.quantile(.05), h.ua.quantile(.05)))
            for K in (3e4, 1e5): qq = np.floor(K / 20 / (h.P1 * 1.01)); a1, a2 = qq / h.ch_n, qq / h.ap_n; print(f"    conto {K:,.0f} $: ordine/asta di apertura mediana {100*a2.median():.2f}%, 90o {100*a2.quantile(.9):.1f}%, 99o {100*a2.quantile(.99):.0f}%; oltre 1/5/10% nel {100*(a2>.01).mean():.1f}/{100*(a2>.05).mean():.1f}/{100*(a2>.1).mean():.1f}% ; chiusura mediana {100*a1.median():.2f}%, oltre 1/5/10% nel {100*(a1>.01).mean():.1f}/{100*(a1>.05).mean():.1f}/{100*(a1>.1).mean():.1f}%")
            mi = h[["uc", "ua"]].min(axis=1); h["fa"] = pd.cut(mi, [0, 5e4, 2e5, 1e6, 5e6, 1e12]); print(h.groupby("fa", observed=False).agg(n=("pl", "size"), punti=("pl", lambda s: s.sum() / 300 / anniK), lordo_pb=("lordo", lambda s: 1e4 * s.sum() / max(1, h.loc[s.index, "val"].sum()))).round(1).to_string(), "| ignoto: n", int(mi.isna().sum()), "punti %.1f" % (h.pl[mi.isna()].sum() / 300 / anniK))
            f2 = h[["g", "sim", "uc", "ua"]]; f = f.merge(f2, on=["g", "sim"], how="left"); out[et, v] = f
            for z in (5e4, 2e5, 1e6): s, _ = conto(Z, f[~(f[["uc", "ua"]].min(axis=1) < z)], 10, c=c); print(f"    senza le posizioni con un'asta sotto {z:,.0f} $ (posto vuoto): {riga(s)}")
            nuovi = f.sim.str.contains("~"); print("  societa' aggiunte con ~: %.1f%% delle posizioni, %.1f punti l'anno" % (100 * nuovi.mean(), f.pl[nuovi].sum() / 300 / anniK))
    pd.to_pickle(out, "/tmp/claude-0/s/783908924507/scratchpad/r3.pkl")
