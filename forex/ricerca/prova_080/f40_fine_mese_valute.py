"""Famiglia 40: fine mese per valuta e per coppia, compreso il resto del mondo; giorni subito dopo; effetto tolto il ritorno normale del cambio di Londra."""
from forex.ricerca.prova_080.f38_fine_mese import *
def segno_mese():
    I = ar.indici()["USD"].dropna(); I = I[~I.index.duplicated()]; l = np.log(I).reindex(GG, method="ffill", limit=6); fp = l.groupby([GG.year, GG.month]).last().shift(1); m = l.to_numpy() - np.array([fp.get((d.year, d.month), np.nan) for d in GG]); return np.concatenate([[np.nan], m[:-1]])
if __name__ == "__main__":
    mu = segno_mese(); m2, fm = borsa_mese(); m2 = np.concatenate([[np.nan], m2[:-1]]); print("accordo fra le due misure della borsa", np.nanmean(np.sign(mu) == np.sign(m2)), np.nanmax(np.abs(mu - m2)[IN]))
    F = lg(961) - lg(930); sg = np.sign(mu)[:, None] * (np.abs(mu)[:, None] > .01); ok = IN
    alt = ["USDMXN", "USDZAR", "USDPLN", "USDHUF", "USDCZK", "USDSGD", "USDTRY", "EURGBP", "EURCHF", "EURJPY", "AUDJPY", "GBPJPY"]
    for k, u, nome in ((2, 961, "T-2"), (1, 961, "T-1"), (0, 900, "T")):
        y = (dopo(lg(u)) - lg(962)) * 1e4; res = y + (.2 * F * 1e4); out = {}
        for nm, j, s in [(v, j, s) for v, (j, s) in zip(VAL, KV)] + [(c, ix[c], 1) for c in alt]:
            z = (sg[:, 0] * s * y[:, j])[ok & (fm == k)]; z = z[np.isfinite(z) & (z != 0)]; out[nm] = (round(z.mean(), 0), round(z.mean() / z.std() * len(z) ** .5, 1))
        zz = sg * V9(res); b = np.nanmean(zz[:, :7], 1)[ok & (fm == k) & (sg[:, 0] != 0)]; print(nome, out); print("    paniere tolto il ritorno normale", round(np.nanmean(b), 1), "t", round(np.nanmean(b) / np.nanstd(b) * len(b) ** .5, 1), "movimento 15:30-16:01 quel giorno", round(np.nanmean((sg * V9(F) * 1e4)[:, :7].mean(1)[ok & (fm == k)]), 1))
    # dentro l'ultimo giorno
    for a, u in ((962, 1230), (1230, 1440 + 480), (480, 795), (795, 900), (900, 930), (930, 957), (957, 961)):
        for k in (1, 0):
            A_ = lm(a) if a < 1440 else lm(a); y = (lm(u) - A_) * 1e4; b = (sg * V9(y))[:, :7].mean(1); q = ok & (fm == k) & np.isfinite(b) & (sg[:, 0] != 0); print("giorno T" if k == 0 else "giorno T-1", a // 60, a % 60, "->", u % 1440 // 60, u % 60, round(b[q].mean(), 1), "t", round(b[q].mean() / b[q].std() * q.sum() ** .5, 1), [round(b[q & (GA == z)].mean(), 1) for z in range(2016, 2021)])
