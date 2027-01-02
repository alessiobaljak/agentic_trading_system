"""Famiglia 58: la stessa ricerca sulla fine del mese con il segno della borsa tirato a sorte: ogni volta si scelgono i tre giorni del mese migliori, con il verso migliore, e si guarda quanto viene il loro insieme."""
from forex.ricerca.prova_080.f38_fine_mese import *
from forex.ricerca.prova_080.f40_fine_mese_valute import segno_mese
if __name__ == "__main__":
    mu = segno_mese(); fm = pd.Series(GG).groupby([GG.year, GG.month]).cumcount(ascending=False).to_numpy(); y = V9(dopo(lg(961)) - lg(962))[:, :7].mean(1) * 1e4; mese_ = GG.year * 12 + GG.month; um = np.unique(mese_[IN]); f = np.clip(mu / .02, -1.5, 1.5)
    def migliori(segni):
        s = pd.Series(segni, index=um).reindex(mese_).to_numpy() * f * y; r = []
        for k in range(0, 20): q = IN & (fm == k) & np.isfinite(s); x = s[q]; r.append((x.sum() / np.sqrt((x ** 2).sum()), k, x))
        r.sort(key=lambda z: -abs(z[0])); tre = np.concatenate([np.sign(t) * x for t, k, x in r[:3]]); return tre.sum() / np.sqrt((tre ** 2).sum()), [(k, round(float(t), 1)) for t, k, _ in r[:3]]
    vero = migliori(np.ones(len(um))); print("vero: t dell'insieme", round(float(vero[0]), 2), "giorni scelti (mancano k alla fine del mese, t)", vero[1]); q = np.random.default_rng(0); m = np.array([migliori(q.choice([-1., 1.], len(um)))[0] for _ in range(2000)]); print("a sorte: mediana, 95, 99 su 100, massimo", np.quantile(m, [.5, .95, .99, 1]).round(2), "quante volte su 2000 almeno come il vero", int((m >= vero[0]).sum()))
