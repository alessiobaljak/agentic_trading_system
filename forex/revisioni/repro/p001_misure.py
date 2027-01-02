"""Sezione D della lista: misure a operazioni, clima, esposizione, perdita dentro l'operazione.  python3 -m forex.revisioni.repro.p001_misure"""
from forex.revisioni.repro.p001_base import *
from forex.revisioni.repro.p001_conti import calcola
S = scadenze(); F, H = fxcm(), hist(); o = pd.read_csv(R / "prova_001/operazioni_B.csv", parse_dates=["giorno"]); tutte = calcola(list(S), "fxcm")
for nome, m in (("624", tutte[tutte.index.isin(o.giorno)]), ("643", tutte)):
    u = pd.concat([m.uno, m.due]); x = serie(m.conto); c = (1 + x).cumprod(); picco = c.cummax().clip(lower=1); sotto = c < picco; gr = (~sotto).cumsum(); dur = sotto.groupby(gr).sum(); k = dur.idxmax(); ix = gr[gr == k].index
    print(f"{nome}: operazioni {len(u)}, netto medio {u.mean()*1e4:.2f} pb, positive {100*(u>0).mean():.1f}%, guadagni/perdite {u[u>0].sum()/-u[u<0].sum():.2f}, Sortino {x.mean()/np.sqrt((np.minimum(x,0)**2).mean())*260**.5:.2f}, discesa più lunga {int(dur.max())} giorni di scambio ({ix[0].date()} - {ix[-1].date()}), mesi positivi {100*((1+x).groupby(x.index.to_period('M')).prod()>1).mean():.0f}%")
    per = pd.DataFrame({"uno": m.uno.groupby(m.index.year).mean() * 1e4, "due": m.due.groupby(m.index.year).mean() * 1e4, "conto%": ((1 + m.conto).groupby(m.index.year).prod() - 1) * 100}).round(2); g = F.BidClose.resample("YE").last(); g.index = g.index.year; ap = F.BidOpen.resample("YE").first(); ap.index = ap.index.year
    per["dollaro-yen %"] = ((g / ap - 1) * 100).round(1); per["clima"] = np.where(per["dollaro-yen %"] > 5, "sale", np.where(per["dollaro-yen %"] < -5, "scende", "fermo")); print(per.to_string())
    me = F.BidClose.resample("ME").last().pct_change() * 100; me.index = me.index.to_period("M"); cl = pd.Series(pd.cut(me, [-99, -1.5, 1.5, 99], labels=["scende", "fermo", "sale"]).astype(str), index=me.index); print("per mese (oltre 1,5% in su o in giù):", {k: (len(y), round(100 * y.mean(), 3)) for k, y in m.conto.groupby(cl.reindex(m.index.to_period("M")).to_numpy())})
    print("le due gambe da sole:", {n: breve(voto(serie(5 * m[n])))[:75] for n in ("uno", "due")}, "legame fra le due", round(m.uno.corr(m.due), 2))
peg = []
for g in tutte.index:
    for a, b, l in (("08:00", "09:55", 1), ("09:55", "11:00", -1)):
        w = H[utc(g, a):utc(g, b) - MIN]
        if len(w): peg.append((g, l, (w.l.min() / w.o.iloc[0] - 1) if l > 0 else -(w.h.max() / w.o.iloc[0] - 1)))
p = pd.DataFrame(peg, columns=["g", "l", "x"]); p.x *= 500; print("peggio dentro l'operazione, % del conto:", [(str(r.g.date()), r.l, round(r.x, 1)) for r in p.nsmallest(5, "x").itertuples()], "| margine: a 5 volte il conto la perdita che azzera è 20% del prezzo; esposizione", round(100 * len(tutte) * 3 / (len(giorni_esame()) * 24), 2), "% del tempo")
q = (H.o.reindex(F.index) / F.BidOpen - 1) * 1e4
for g in ("2023-04-05", "2023-04-28", "2023-05-02", "2016-07-29"): print(g, "HistData contro FXCM", {h: (None if utc(T(g), h) not in q.index else round(float(q[utc(T(g), h)]), 1)) for h in ("08:30", "09:30", "09:54", "09:55", "09:56", "10:30", "11:00")})
for v in "ABC":
    z = pd.read_csv(R / f"prova_001/operazioni_{v}.csv", parse_dates=["giorno"]); print(v, "25 dicembre:", sorted({g.year for g in z.giorno if (g.month, g.day) == (12, 25)}))
print("FXCM il 25 dicembre fra le 8 e le 11 di Tokyo, minuti:", {a: len(F[utc(T(a, 12, 25), '08:00'):utc(T(a, 12, 25), '11:00')]) for a in range(2016, 2025)}, "| HistData:", {a: len(H[utc(T(a, 12, 25), '08:00'):utc(T(a, 12, 25), '11:00')]) for a in range(2016, 2025)})
rip = tutte[tutte.fonte == "hist"]; print("giorni di ripiego, conto %:", {str(g.date()): round(100 * c, 2) for g, c in rip.conto.items()})
