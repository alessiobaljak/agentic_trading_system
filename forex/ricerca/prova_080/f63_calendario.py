"""Famiglia 63: calendario senza segnale (giorno di borsa dall'inizio e dalla fine del mese, giorno della settimana nel mese) per ogni valuta; rendimenti dei titoli americani nel mese come segnale di fine mese; confronto con giorni rimescolati."""
from forex.ricerca.prova_080.f38_fine_mese import *
if __name__ == "__main__":
    im = pd.Series(GG).groupby([GG.year, GG.month]).cumcount().to_numpy(); fm = pd.Series(GG).groupby([GG.year, GG.month]).cumcount(ascending=False).to_numpy(); notte_ = V9(dopo(lg(540)) - lg(962)) * 1e4; giorno_ = V9(lg(961) - lg(540)) * 1e4; A = GA[IN]
    def tabella(Y, n):
        Y = np.c_[Y, Y[:, :7].mean(1)][IN]; r = []
        for nome, q in [(f"inizio {k}", im[IN] == k) for k in range(8)] + [(f"fine {k}", fm[IN] == k) for k in range(8)] + [(f"venerdi {s_ + 1}", (GG.dayofweek.to_numpy()[IN] == 4) & (((GG.day.to_numpy()[IN] - 1) // 7) == s_)) for s_ in range(4)]:
            for i, v in enumerate(VAL + ["dollaro giu"]): x = Y[q, i]; x = x[np.isfinite(x)]; r.append((n, nome, v, len(x), x.mean(), x.mean() / x.std() * len(x) ** .5, *[np.nanmean(Y[q & (A == a), i]) for a in range(2016, 2021)]))
        return r
    t = pd.DataFrame(tabella(notte_, "notte 16:02-9:00") + tabella(giorno_, "giorno 9:00-16:01"), columns="pezzo quando valuta n bp t a16 a17 a18 a19 a20".split()); print(len(t)); print(t.reindex(t.t.abs().sort_values(ascending=False).index).head(14).round(1).to_string(index=False))
    rng = np.random.default_rng(0); mx = []
    for _ in range(200):
        p_ = rng.permutation(IN.sum()); m = 0
        for Y in (notte_, giorno_):
            Z = Y[IN][p_]
            for q in [im[IN] == k for k in range(8)] + [fm[IN] == k for k in range(8)]: x = Z[q]; m = max(m, np.nanmax(np.abs(np.nanmean(x, 0) / np.nanstd(x, 0) * q.sum() ** .5)))
        mx.append(m)
    print("t piu grande con i giorni rimescolati: mediana e 95", np.quantile(mx, [.5, .95]).round(2))
    Rn = ar.rendimenti(); print("rendimenti:", list(Rn.columns)); u = Rn["USD"].dropna().reindex(GG, method="ffill", limit=6); fp = u.groupby([GG.year, GG.month]).last().shift(1); m2 = np.r_[np.nan, (u.to_numpy() - np.array([fp.get((d.year, d.month), np.nan) for d in GG]))[:-1]]; tutto = V9(dopo(lg(961)) - lg(962))[:, :7].mean(1) * 1e4
    for k in (2, 1, 0): z = -np.sign(m2) * tutto; q = IN & (fm == k) & np.isfinite(z); x = z[q]; print("titoli americani saliti nel mese (tasso giu), dollaro giu, mancano", k, len(x), round(x.mean(), 1), "t", round(x.mean() / x.std() * len(x) ** .5, 1), [round(z[q & (GA == a)].mean(), 1) for a in range(2016, 2021)])
