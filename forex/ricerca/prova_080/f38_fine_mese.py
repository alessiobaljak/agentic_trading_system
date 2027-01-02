"""Famiglia 38: fine mese. Chi ha azioni americane coperte dal cambio vende dollari se la borsa è salita nel mese. Giorni attorno alla fine del mese, segnale, uscita, per valuta e anno."""
from forex.ricerca.prova_080.f34_abitudini_ottime import *
from forex.ricerca.prova_080.f10_altri import SA, pr
from forex.ricerca.prova_080.f6_valute_fix import KV, VAL
V9 = lambda x: np.stack([s * x[:, j] for j, s in KV], 1)
def borsa_mese(ritardo=1):
    """Borsa americana dall'inizio del mese alle 20:30 di Londra di `ritardo` giorni prima, e quanti giorni mancano alla fine del mese."""
    sp = pd.Series(np.log(pr(SA, posto("LO", 1230))[:, 0]), index=GG).ffill(limit=5); fine_prec = sp.groupby([GG.year, GG.month]).last().shift(1); base = np.array([fine_prec.get((d.year, d.month), np.nan) for d in GG]); fm = pd.Series(GG).groupby([GG.year, GG.month]).cumcount(ascending=False).to_numpy(); return sp.to_numpy() - base, fm
if __name__ == "__main__":
    mt, fm = borsa_mese(); usd = lambda a, b: -V9(b - a)[:, :7].mean(1) * 1e4; sh = lambda x, k: np.concatenate([x[k:], np.full(k, np.nan)]) if k else x
    print("entrata alle 16:02 del giorno T-k, uscita alle 15:57 del giorno dopo; verso = contro la borsa del mese fino a T-k-1 sera")
    for k in range(-3, 9):
        # giorno d'entrata i: mancano fm=k giorni alla fine del mese (negativo: dopo)
        im = pd.Series(GG).groupby([GG.year, GG.month]).cumcount().to_numpy(); q = (fm == k) if k >= 0 else (im == -k - 1); y = -V9(dopo(lg(957)) - lg(962))[:, :7].mean(1) * 1e4; s = np.concatenate([[np.nan], mt[:-1]]) if k >= 0 else np.full(len(GG), np.nan); 
        if k < 0: last = pd.Series(mt, index=GG).groupby([GG.year, GG.month]).last().shift(1); s = np.array([last.get((d.year, d.month), np.nan) for d in GG])
        z = -np.sign(s) * y; qq = q & IN & np.isfinite(z); print("giorni alla fine" if k >= 0 else "giorni dopo", k, "n", qq.sum(), "bp", round(z[qq].mean(), 1), "t", round(z[qq].mean() / z[qq].std() * qq.sum() ** .5, 1), [round(z[qq & (GA == a)].mean(), 1) for a in range(2016, 2021)], "pesato", round((-np.clip(s / .03, -2, 2) * y)[qq].mean(), 1), "t", round((-np.clip(s / .03, -2, 2) * y)[qq].mean() / (-np.clip(s / .03, -2, 2) * y)[qq].std() * qq.sum() ** .5, 1), "| dollaro senza segnale", round(y[qq].mean(), 1))
    q = (fm == 1) & IN; s = np.concatenate([[np.nan], mt[:-1]])
    for u, dg in ((1080, 0), (1230, 0), (120, 1), (480, 1), (600, 1), (795, 1), (900, 1), (930, 1), (945, 1), (957, 1), (961, 1), (1020, 1), (1200, 1)):
        y = V9((dopo(lg(u)) if dg else lg(u)) - lg(962)) * 1e4; z = np.sign(s)[:, None] * y; m = z[:, :7].mean(1); qq = q & np.isfinite(m); print("uscita", u // 60, u % 60, dg, "paniere", round(m[qq].mean(), 1), "t", round(m[qq].mean() / m[qq].std() * qq.sum() ** .5, 1), {v: round(np.nanmean(z[qq, i]), 1) for i, v in enumerate(VAL)})
