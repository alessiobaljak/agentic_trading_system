"""Famiglia 11: quando il ritorno dopo il cambio di Londra è più forte (giorno, fine mese, ampiezza, accordo con la giornata, tasso, mercato agitato)."""
from forex.ricerca.prova_080.f7_regressione import *
X = np.load(DOVE / "min_lon.npz")["X"]; LV = np.log(valute_p(X)); k = lambda m: m - 900
if __name__ == "__main__":
    r = LV[:, k(961)] - LV[:, k(930)]; z = zeta(r); base = np.nanmean(r, 1, keepdims=True); rel = r - base; zr = zeta(rel); giornata = (LV[:, k(930)] - lv(0)) / VOL; notte_ = lv(960) - lv(960, -1)
    ff, cl, cv = esito("LO", 960, 540, 1); U = np.log(valute_p((1 + ff) * prendi(P, posto("LO", 960)))) ; y = U - LV[:, k(962)]
    y4 = np.log(valute_p(prendi(P, posto("LO", 1200)))) - LV[:, k(962)]
    me = pd.Series(GG).groupby([GG.year, GG.month]).transform("max").to_numpy() == GG.to_numpy(); nn = pd.Series(np.arange(len(GG))); fm = pd.Series(GG).groupby([GG.year, GG.month]).cumcount(ascending=False).to_numpy(); im = pd.Series(GG).groupby([GG.year, GG.month]).cumcount().to_numpy()
    st = np.repeat(pd.DataFrame(np.nanmean(VOL, 1)).rolling(250, min_periods=100).rank(pct=True).to_numpy(), 9, 1)
    def riga(nome, q, seg=z):
        q = q & IN[:, None] & np.isfinite(seg) & np.isfinite(y) & (np.abs(seg) >= 1); a = -np.sign(seg) * y * 1e4; a4 = -np.sign(seg) * y4 * 1e4; s = np.where(q, a, 0).sum(1); n = q.sum(1)
        print(f"{nome:28s} n {q.sum():5d} bp {a[q].mean():6.2f} t {s.sum() / np.sqrt((s ** 2).sum()):5.2f} | a 4 ore {np.nanmean(a4[q]):5.2f} |", [round(s[GA == b].sum() / max(1, n[GA == b].sum()), 1) for b in range(2016, 2021)])
    T = np.ones_like(z, bool); riga("tutti", T); riga("relativo", T, zr)
    for s in (1.5, 2, 2.5, 3): riga(f"z>{s}", np.abs(z) > s); riga(f"  relativo z>{s}", np.abs(zr) > s, zr)
    for d in range(5): riga(f"giorno {d}", (GG.dayofweek.to_numpy() == d)[:, None] & T)
    for a, b in ((0, 1), (1, 2), (2, 4), (4, 10), (10, 30)): riga(f"fine mese -{a}", ((fm >= a) & (fm < b))[:, None] & T)
    for a, b in ((0, 1), (1, 3), (3, 6)): riga(f"inizio mese {a}", ((im >= a) & (im < b))[:, None] & T)
    riga("d'accordo con la giornata", np.sign(giornata) == np.sign(z)); riga("contro la giornata", np.sign(giornata) == -np.sign(z)); riga("giornata forte d'accordo", giornata * np.sign(z) > .7); riga("giornata forte contro", giornata * np.sign(z) < -.7)
    for a, b in ((0, 5), (5, 10), (10, 15), (15, 25), (25, 999)): riga(f"ampiezza {a}-{b} bp", (np.abs(r) * 1e4 >= a) & (np.abs(r) * 1e4 < b))
    for a, b in ((0, .33), (.33, .67), (.67, 1.01)): riga(f"agitazione {a}", (st >= a) & (st < b))
    riga("il dollaro si muove", np.abs(zeta(np.repeat(base, 9, 1))) > 1); riga("dollaro fermo", np.abs(zeta(np.repeat(base, 9, 1))) < .5)
    for i, v in enumerate(VAL): q = np.zeros_like(T); q[:, i] = True; riga(v, q); 
    riga("compra la valuta", z < 0); riga("vende la valuta", z > 0)
