"""Domande 3, 6, 7, 8: pesi dei giorni e degli anni, conto delle versioni, scadenze contro gli altri giorni, prezzi un minuto dopo.  python3 -m forex.revisioni.repro.p001_pesi"""
from forex.revisioni.repro.p001_base import *
from forex.revisioni.repro.p001_conti import calcola, giornata
F = fxcm(); S = scadenze(); m = calcola(list(S), "fxcm"); o = pd.read_csv(R / "prova_001/operazioni_B.csv", parse_dates=["giorno"]); loro = m[m.index.isin(o.giorno)]
def dillo(n, c): print(f"{n}: {breve(voto(serie(c)))}")
for nome, d in (("le 624 della prova", loro), ("tutte le 643", m)):
    c = d.conto; print("\n==", nome); dillo("base", c); s = c.sort_values(ascending=False); tot = np.log1p(c).sum(); u = d.uno + d.due
    print("guadagno composto totale %.1f%%" % ((np.exp(tot) - 1) * 100), "| giorni positivi %.1f%%" % (100 * (c > 0).mean()), "| mediana del giorno %.3f%%" % (100 * c.median()), "media %.3f%%" % (100 * c.mean()), "| guadagni/perdite %.2f" % (c[c > 0].sum() / -c[c < 0].sum()))
    for n in (5, 10, 20): print(f"  quota dei {n} giorni migliori {100 * np.log1p(s.head(n)).sum() / tot:.0f}% | senza i {n} migliori:", breve(voto(serie(c.drop(s.index[:n])))))
    print("  senza i 10 peggiori:", breve(voto(serie(c.drop(s.index[-10:]))))); print("  senza i 10 migliori e i 10 peggiori:", breve(voto(serie(c.drop(s.index[:10]).drop(s.index[-10:])))))
    print("  migliori", {str(k.date()): round(v * 100, 1) for k, v in s.head(10).items()}); print("  peggiori", {str(k.date()): round(v * 100, 1) for k, v in s.tail(5).items()})
    me = np.log1p(c).groupby(c.index.to_period("M")).sum().sort_values(ascending=False); print("  quota dei 3 mesi migliori %.0f%%" % (100 * me.head(3).sum() / tot), list(map(str, me.index[:3])), "| mesi positivi %.0f%%" % (100 * (me > 0).mean()))
    for a in (2017, 2020): dillo(f"  senza il {a}", c[c.index.year != a])
    dillo("  senza il 2017 e il 2020", c[~c.index.year.isin([2017, 2020])]); dillo("  senza i 25 dicembre", c[~((c.index.month == 12) & (c.index.day == 25))])
    print("  per tipo di data, media del conto %:", {k: (len(x), round(100 * x.mean(), 3)) for k, x in c.groupby([",".join(S[g]) for g in c.index])}, "| per giorno della settimana:", {k: round(100 * x.mean(), 3) for k, x in c.groupby(c.index.dayofweek)})
# conto delle versioni: con la dispersione del puro caso (prudente) e con quella delle tre versioni
print("\nprobabilità contando N versioni, dispersione del puro caso:"); 
for nome, d in (("624", loro), ("643", m)): print(" ", nome, {n: round(voto(serie(d.conto), n_versioni=n)["p"], 3) for n in (1, 3, 9, 27, 40, 75, 150, 300, 2834)})
# altri giorni
v = set().union(*(feste(a) for a in range(2016, 2026))); altri = [g for g in pd.date_range("2016-01-01", "2024-12-31") if banca_aperta(g) and g not in S]
a = calcola(altri, "fxcm", ripiego=False); b = calcola(list(S), "fxcm", ripiego=False)
print("\nscadenze contro altri giorni lavorativi giapponesi, FXCM, netto pb per tratto, scarto 0,2"); print("  scadenze", len(b), b.uno.mean() * 1e4, b.due.mean() * 1e4, "| altri", len(a), a.uno.mean() * 1e4, a.due.mean() * 1e4); dillo("  gli altri giorni come strategia", a.conto)
q = pd.DataFrame({"uno": a.uno.groupby(a.index.year).mean() * 1e4, "due": a.due.groupby(a.index.year).mean() * 1e4, "s_uno": b.uno.groupby(b.index.year).mean() * 1e4, "s_due": b.due.groupby(b.index.year).mean() * 1e4}).round(2); q["scadenze meno altri"] = (q.s_uno + q.s_due - q.uno - q.due).round(2); print(q.to_string())
t = pd.concat([a.assign(s=0), b.assign(s=1)]).sort_index(); t["tot"] = t.uno + t.due; rng = np.random.default_rng(1)
def prova(col, gruppi):
    vero = t[col][t.s == 1].mean() - t[col][t.s == 0].mean(); x = t[col].to_numpy(); s = t.s.to_numpy(); ix = [np.flatnonzero(gruppi == k) for k in np.unique(gruppi)]; n = 0
    for _ in range(4000):
        z = s.copy()
        for i in ix: z[i] = s[rng.permutation(i)]
        n += x[z == 1].mean() - x[z == 0].mean() >= vero
    return round(vero * 1e4, 2), round(float(n + 1) / 4001, 4)
for col in ("uno", "due", "tot"): print("  rimescolo le etichette dentro ogni anno:", col, prova(col, t.index.year.to_numpy()), "| dentro anno e giorno della settimana:", prova(col, t.index.year.to_numpy() * 10 + t.index.dayofweek.to_numpy()))
lav = [g for g in pd.date_range("2016-01-01", "2024-12-31") if banca_aperta(g)]; pos = {g: i for i, g in enumerate(lav)}
for k in (-3, -2, -1, 1, 2, 3):
    gg = sorted({lav[pos[g] + k] for g in S if 0 <= pos[g] + k < len(lav)} - set(S)); d = calcola(gg, "fxcm", ripiego=False); print(f"  {k:+d} giorni lavorativi dalla scadenza (non scadenze): {len(d)} giorni, {d.uno.mean()*1e4:+.2f} {d.due.mean()*1e4:+.2f} pb")
# ore spostate, per vedere se è un picco isolato
def ore(h, n, fl=0.0, chiusura=False):
    out = {}
    for g in S:
        p = []
        for x, col in zip(h, ("Ask", "Bid", "Ask")):
            i = primo(F.index, utc(g, x), 5)
            if i < 0: break
            y = F.iloc[i]; k = "Close" if chiusura else "Open"; A, B = y["Ask" + k], y["Bid" + k]; lar = max(A / B - 1, fl * 1e-4); mez = (A + B) / 2; p.append(mez * (1 + lar / 2) if col == "Ask" else mez * (1 - lar / 2))
        if len(p) == 3: u, d = giornata(None, None, *p, g.is_month_end); out[g] = (u, d, (1 + 5 * u) * (1 + 5 * d) - 1)
    d = pd.DataFrame(out, index=["uno", "due", "conto"]).T; print(f"  {n}: {len(d)} giorni {d.uno.mean()*1e4:+.2f} {d.due.mean()*1e4:+.2f} pb | {breve(voto(serie(d.conto)))}")
print("\nsolo FXCM, tutte le scadenze"); ore(("08:00", "09:55", "11:00"), "come scritta"); ore(("08:00", "09:55", "11:00"), "ogni ordine alla fine del minuto (un minuto di ritardo)", chiusura=True)
for fl in (.2, .3, .5): ore(("08:00", "09:55", "11:00"), f"differenza mai sotto {fl} pb", fl)
for h in (("07:45", "09:55", "11:00"), ("08:15", "09:55", "11:00"), ("08:30", "09:55", "11:00"), ("09:00", "09:55", "11:00"), ("08:00", "09:50", "11:00"), ("08:00", "09:53", "11:00"), ("08:00", "09:54", "11:00"), ("08:00", "09:56", "11:00"), ("08:00", "09:57", "11:00"), ("08:00", "10:00", "11:00"), ("08:00", "10:05", "11:00"), ("08:00", "09:55", "10:30"), ("08:00", "09:55", "10:45"), ("08:00", "09:55", "11:15"), ("08:00", "09:55", "11:30"), ("08:00", "09:55", "12:00")): ore(h, "-".join(h))
