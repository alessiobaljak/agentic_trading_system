"""4. I venduti: prestito caro, titoli introvabili, elenco di oggi. V0 e V1."""
from base import *
a = pd.read_csv(D + "alpaca_titoli_2026-12-24.csv", keep_default_na=False, dtype=str); noti = set(a.symbol); facili = set(a.symbol[a.easy_to_borrow == "True"])
for et in FILE:
    Z, w = leggi(et); cal = w.index; c = tasso(cal); nn = ~cal.year.isin([2020, 2021]); an = len(cal) / 252
    osc = pd.concat([pd.read_parquet(D + f, columns=["g", "sim", "osc_g"]) for f in (f"p176_{et}.parquet", f"p176_500_{et}.parquet")]).drop_duplicates(["g", "sim"]); Z = Z.merge(osc, on=["g", "sim"], how="left"); Z["osc_p"] = Z.groupby("g").osc_g.rank(pct=True)
    print(f"\n==== {et}: SPY {riga(w)}" + (f", senza 2020-21 {ann(w[nn]):.1f}%" if et == "sviluppo" else ""))
    su = lambda x: sum(np.prod(1 + x[cal.year == y]) > np.prod(1 + w[cal.year == y]) for y in sorted(set(cal.year)))
    for v, nt in (("V0", False), ("V1", True)):
        f = scelta(Z, 10, netto=nt); x, f = conto(Z, f, 10, c=c); s = f[f.lato < 0]
        st = np.where(~s.sim.isin(noti), "uscito o sconosciuto", np.where(s.sim.isin(facili), "facile oggi", "non facile oggi")); print(v, riga(x), "| venduti per stato di oggi:", s.groupby(st).agg(n=("pl", "size"), punti=("pl", lambda q: round(q.sum() / 300 / an, 1))).to_dict("index"))
        print("   venduti: posto mediano per oscillazione %.2f (comprati %.2f); sotto 10 $ %.0f%%; caduta del giorno mediana %.1f%%; oscillazione giornaliera mediana %.1f%%" % (s.osc_p.median(), f[f.lato > 0].osc_p.median(), 100 * (s.P1 < 10).mean(), 100 * s.giu.median(), 100 * s.osc_g.median()))
        def mostra(nome, y): print(f"   {nome:72s} {riga(y)}" + (f" senza 2020-21 {ann(y[nn]):5.1f}%" if et == "sviluppo" else "") + f" anni sopra SPY {su(y)}, t contro SPY {tt(y-w):.2f}")
        mostra("com'e' (3%)", x)
        for p in (.1, .2, .3, .5, 1.0): mostra(f"prestito {100*p:.0f}% l'anno su tutti i venduti", conto(Z, f, 10, c=c, prestito=p)[0])
        caro = ((f.osc_p > .9) | (f.P1 < 10)) & (f.lato < 0); print("   «difficili» (10%% piu' mosso o sotto 10 $): %.0f%% dei venduti, %.1f punti l'anno" % (100 * caro.sum() / len(s), f.pl[caro].sum() / 300 / an))
        for p in (.3, 1.0): mostra(f"prestito {100*p:.0f}% sui soli «difficili»", conto(Z, f, 10, c=c, prestito=np.where(caro, p, .03))[0])
        am = ~((Z.osc_p > .9) | (Z.P1 < 10)).to_numpy(); mostra("«difficili» vietati, si passa al titolo dopo", conto(Z, scelta(Z, 10, netto=nt, ammessi_corti=am), 10, c=c)[0])
        mostra("«difficili» vietati, posto vuoto", conto(Z, f[~caro], 10, c=c)[0])
        am = Z.sim.isin(facili).to_numpy(); mostra("solo venduti facili oggi (anche gli usciti vietati), si passa al dopo", conto(Z, scelta(Z, 10, netto=nt, ammessi_corti=am), 10, c=c)[0])
        S = Z.V2 + (2 * .0043 / Z.P1 if nt else 0); ok = (Z.P1 * 1.01 <= 1500) & Z.V2.notna() & ~(Z.giu < SSR); k = S.where(ok).groupby(Z.g).rank(method="first")
        for m in (5, 10, 20, 40): mostra(f"i primi {m} della classifica dei venduti introvabili ogni notte", conto(Z, scelta(Z, 10, netto=nt, ammessi_corti=(k > m).to_numpy()), 10, c=c)[0])
        rng = np.random.default_rng(7); q = [ann(conto(Z, f[(f.lato > 0) | (rng.random(len(f)) > .5)], 10, c=c)[0]) for _ in range(30)]; print("   meta' dei venduti introvabili a caso, posto vuoto (30 giri): mediana %.1f%%, da %.1f a %.1f" % (np.median(q), min(q), max(q)))
        mostra("nessun venduto (50% comprati, 50% contanti)", conto(Z, f[f.lato > 0], 10, c=c)[0])
        h = Z.drop_duplicates("g").set_index("g").nspy.reindex(cal).fillna(0); mostra("venduto lo SPY al posto dei titoli (0,01% per lato, prestito 3%)", conto(Z, f[f.lato > 0], 10, c=c)[0] - .5 * h - 1e-4 - .5 * .03 / 360 * 1.45)
