"""Conti di chiusura: probabilità dell'esame comune, tutte le giornate senza scarto, differenza fra scadenze e altri giorni, un prezzo dubbio del 2023.  python3 -m forex.revisioni.repro.p001_ultimi"""
from forex.revisioni.repro.p001_base import *
from forex.revisioni.repro.p001_conti import calcola
from forex.ricerca import esame as E
S = scadenze(); o = pd.read_csv(R / "prova_001/operazioni_B.csv", parse_dates=["giorno"]); m = calcola(list(S), "fxcm"); m0 = calcola(list(S), "fxcm", scarto=0.); print("tutte le 643, scarto 0:", breve(voto(serie(m0.conto))))
b, t = serie(m.conto[m.index.isin(o.giorno)]), serie(m.conto)
q = pd.read_csv(R / "controllo_spese/prova_uno_fxcm.csv"); print("probabilità nel file (scarto 0,2):", dict(zip(q.versione[:3], q.probabilita[:3])), "| t", dict(zip(q.versione[:3], q.t[:3])))
def altre(ora):                                                                 # A e C con gli stessi prezzi e spese
    F = fxcm(); r = {}
    for g in S:
        i, j = primo(F.index, utc(g, ora), 5), primo(F.index, utc(g, "09:55"), 5)
        if min(i, j) >= 0: k = 3 if g.is_month_end else 1; r[g] = 5 * ((F.BidOpen.iloc[j] * (1 - .2e-4 * k) - F.AskOpen.iloc[i] * (1 + .2e-4)) / F.BidOpen.iloc[j] - .7e-4)
    return serie(pd.Series(r))
sa, sc = E.sharpe(altre("08:00")), E.sharpe(altre("09:00")); print("Sharpe di A e C:", round(sa, 2), round(sc, 2))
for n, x in (("624", b), ("643", t)):
    s = [sa, E.sharpe(x), sc]; e = E.esame(x, s); print(n, "esame comune:", e["scritta"], "| Sharpe", round(e["sharpe"], 2), "t semplice", round(e["sharpe"] * 3, 2), "| la soglia delle versioni usa", sum(abs(v) * 3 <= 3 for v in s), "versioni su 3: soglia", round(E.soglia_versioni(s), 3), "probabilità", round(e["probabilita"], 3), "| con la dispersione delle tre", round(voto(x, sharpes=s, n_versioni=None)["p"], 3), "| del puro caso", round(voto(x, n_versioni=3)["p"], 3))
    sd = np.std(s, ddof=1); print("   con tutte e tre nella dispersione: soglia", round(sd * ((1 - .5772) * stats.norm.ppf(2 / 3) + .5772 * stats.norm.ppf(1 - 1 / (3 * math.e))), 3), "| N a cui la probabilità scende sotto 0,80 (puro caso):", next(k for k in range(2, 500) if voto(x, n_versioni=k)["p"] < .8))
v = [g for g in pd.date_range("2016-01-01", "2024-12-31") if banca_aperta(g) and g not in S]; a = calcola(v, "fxcm", ripiego=False); f = calcola(list(S), "fxcm", ripiego=False); x, y = (f.uno + f.due) * 1e4, (a.uno + a.due) * 1e4
se = (x.var() / len(x) + y.var() / len(y)) ** .5; print("scadenze meno altri giorni, due tratti: %.2f pb, t %.2f" % (x.mean() - y.mean(), (x.mean() - y.mean()) / se), "| prima di commissione e scarto: scadenze %.2f, altri %.2f" % (x.mean() + 1.4 + .8, y.mean() + 1.4 + .8))
T2 = R / "dati/seconda/tmp"
def w(c, s): d = pd.read_csv(T2 / f"{c}_{s:02d}.csv.gz"); d.index = pd.to_datetime(d.DateTime, format="%m/%d/%Y %H:%M:%S.%f"); return (d.BidOpen + d.AskOpen) / 2
F = fxcm(); g = T("2023-02-20"); z = utc(g, "08:00"); mez = (F.BidOpen + F.AskOpen)[z] / 2; 
for s in (7, 8, 9):
    try:
        e, u, gj, gu = (w(c, s) for c in ("EURJPY", "EURUSD", "GBPJPY", "GBPUSD"))
        if z in e.index: print("20 febbraio 2023 alle 8:00, incroci di FXCM contro il dollaro-yen, pb:", round((e[z] / u[z] / mez - 1) * 1e4, 2), round((gj[z] / gu[z] / mez - 1) * 1e4, 2))
    except FileNotFoundError: pass
d = m[~m.index.isin(o.giorno)]; print("giorni aggiunti del 2023 senza il 24 febbraio e il 31 marzo: somma %.1f%%; tutti %.1f%%" % (100 * d.conto.drop([T("2023-02-24"), T("2023-03-31")]).sum(), 100 * d.conto.sum()))
