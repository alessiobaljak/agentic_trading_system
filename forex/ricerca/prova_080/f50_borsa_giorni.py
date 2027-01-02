"""Famiglia 50: nei giorni normali, la borsa degli ultimi giorni e il dollaro prima e dopo il cambio di Londra (le coperture si aggiustano un po' ogni giorno?)."""
from forex.ricerca.prova_080.f42_coperture import *
if __name__ == "__main__":
    I = ar.indici()["USD"].dropna(); l = np.log(I[~I.index.duplicated()]).reindex(GG, method="ffill", limit=6); BAS = lambda y: V9(y)[:, :7].mean(1) * 1e4; fm = pd.Series(GG).groupby([GG.year, GG.month]).cumcount(ascending=False).to_numpy(); q0 = IN & (fm > 2)
    dopo_, prima, giorno_ = BAS(dopo(lg(540)) - lg(962)), BAS(lg(961) - lg(930)), BAS(lg(930) - lg(540))
    for n, y in (("dopo 16:02-9:00", dopo_), ("15:30-16:01", prima), ("9:00-15:30", giorno_)):
        for a, b in ((1, 2), (2, 3), (3, 4), (4, 6), (6, 11), (11, 22), (1, 6), (1, 11), (1, 22)):
            x = (l.shift(a) - l.shift(b)).to_numpy() * 100; x = np.clip(x, -8, 8); i = q0 & np.isfinite(x) & np.isfinite(y); bb = (x[i] * y[i]).sum() / (x[i] ** 2).sum(); e = x[i] * (y[i] - bb * x[i]); t = (x[i] * y[i]).sum() / np.sqrt((e ** 2).sum()); print(n, f"borsa da {b} a {a} giorni prima: punti base per 1%", round(bb, 2), "t", round(t, 1), [round((x[i & (GA == k)] * y[i & (GA == k)]).sum() / (x[i & (GA == k)] ** 2).sum(), 1) for k in range(2016, 2021)])
