"""Famiglia 42: altre coperture di calendario: settimana (borsa da lunedi verso il cambio del venerdi), giorno (borsa di ieri verso il cambio di oggi), trimestre, giorni dopo la fine del mese, oro e petrolio del mese."""
from forex.ricerca.prova_080.f38_fine_mese import *
def riga(n, z, q):
    i = q & IN & np.isfinite(z); x = z[i]; print(f"{n:52s} n {i.sum():5d} bp {x.mean():6.1f} t {x.mean() / x.std() * i.sum() ** .5:5.1f}", [round(float(x[GA[i] == a].mean()), 1) for a in range(2016, 2021)])
if __name__ == "__main__":
    I = ar.indici()["USD"].dropna(); l = np.log(I[~I.index.duplicated()]).reindex(GG, method="ffill", limit=6); gs = GG.dayofweek.to_numpy(); BAS = lambda y: V9(y)[:, :7].mean(1) * 1e4; su = lambda a: pd.Series(a, index=GG)
    per, _ = borsa_mese(); fm = pd.Series(GG).groupby([GG.year, GG.month]).cumcount(ascending=False).to_numpy(); im = pd.Series(GG).groupby([GG.year, GG.month]).cumcount().to_numpy(); norm = fm > 2
    r1 = (l.shift(1) - l.shift(2)).to_numpy(); r5 = (l.shift(1) - l.shift(6)).to_numpy(); vs = su(r1).rolling(60).std().to_numpy()
    wk = np.full(len(GG), np.nan); venp = l.where(gs == 4).ffill().shift(1); wk = (l.shift(1) - venp.shift(0)).to_numpy()
    notte, gior = BAS(dopo(lg(540)) - lg(962)), BAS(lg(961) - lg(540)); tutto = BAS(dopo(lg(961)) - lg(962)); pre = BAS(lg(961) - lg(930))
    for n, s in (("borsa di ieri", r1), ("borsa 5 giorni", r5)):
        riga(n + ": giorno 9:00-16:01, dollaro contro", np.sign(s) * gior, norm); riga(n + ": 15:30-16:01", np.sign(s) * pre, norm); riga(n + ": dopo 16:02-9:00", np.sign(s) * notte, norm); riga(n + " forte: giorno", np.sign(s) * gior, norm & (np.abs(s) > 1.5 * vs)); riga(n + " forte: dopo", np.sign(s) * notte, norm & (np.abs(s) > 1.5 * vs))
    for d in range(5): riga(f"borsa della settimana, giorno {d}: giorno 9-16:01", np.sign(wk) * gior, norm & (gs == d)); riga(f"borsa della settimana, giorno {d}: dopo", np.sign(wk) * notte, norm & (gs == d))
    fp = l.groupby([GG.year, GG.month]).last(); mtd = l.to_numpy() - np.array([fp.shift(1).get((d.year, d.month), np.nan) for d in GG]); mu = np.r_[np.nan, mtd[:-1]]; prec = np.array([(fp - fp.shift(1)).shift(1).get((d.year, d.month), np.nan) for d in GG])
    for k in range(6): riga(f"mese finito, giorno {k + 1} del mese nuovo: 16:02-16:01", np.sign(prec) * tutto, im == k)
    tri = np.isin(GG.month, [3, 6, 9, 12])
    for k in (2, 1, 0): riga(f"T-{k} nei mesi di fine trimestre", np.sign(mu) * tutto, (fm == k) & tri); riga(f"T-{k} negli altri mesi", np.sign(mu) * tutto, (fm == k) & ~tri)
    for nome, c in (("oro", 1), ("brent", 2)):
        x = pd.Series(np.log(pr(SA, posto("LO", 1230))[:, c]), index=GG).ffill(limit=5); q_ = x.groupby([GG.year, GG.month]).last().shift(1); m_ = np.r_[np.nan, (x.to_numpy() - np.array([q_.get((d.year, d.month), np.nan) for d in GG]))[:-1]]
        for k in (2, 1, 0): riga(f"{nome} del mese, T-{k}", np.sign(m_) * tutto, fm == k)
    usd20 = su(-BAS(lg(960)[:, :] * 1.0) / 1e4); u21 = (usd20.shift(1) - usd20.shift(21)).to_numpy()
    for k in (2, 1, 0): riga(f"dollaro dell'ultimo mese (segue), T-{k}", -np.sign(u21) * tutto, fm == k)
    for k in (15, 14, 13, 12, 11, 10, 9): riga(f"meta mese: mancano {k}, borsa del mese", np.sign(mu) * tutto, fm == k)
