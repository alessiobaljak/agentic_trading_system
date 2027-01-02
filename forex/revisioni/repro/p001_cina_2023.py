"""Domanda 4: i dati cinesi delle 10:00 di Pechino cadono sull'uscita delle 11:00 di Tokyo. Domanda 3: i giorni del 2023 saltati, controllati con gli incroci di HistData.
python3 -m forex.revisioni.repro.p001_cina_2023"""
from forex.revisioni.repro.p001_base import *
from forex.revisioni.repro.p001_conti import calcola
S = scadenze()
def h(c, anni): return pd.concat([pd.read_parquet(R / f"dati/minuti/{c}_{a}.parquet") for a in anni]).astype(float).sort_index()
a = h("AUDUSD", range(2016, 2025)); amp = (a.h / a.l - 1) * 1e4; tutti = [g for g in pd.bdate_range("2016-01-01", "2024-12-31")]; r = {}
for g in tutti:
    w = amp[utc(g, "10:45"):utc(g, "11:04")]; p = w[w.index < utc(g, "10:59")]
    if len(p) > 5 and utc(g, "11:00") in w.index: r[g] = w[utc(g, "11:00")] / max(p.median(), .1)
r = pd.Series(r); fino = r.groupby(r.index.day).apply(lambda x: (x >= 4).mean()).round(2); print("quota dei giorni con il minuto delle 11:00 di Tokyo almeno 4 volte più ampio su dollaro australiano, per giorno del mese:", fino.to_dict())
cina = [g for g in r.index if 13 <= g.day <= 21 and r[g] >= 4]; cs = [g for g in cina if g in S]; print("giorni con il salto fra il 13 e il 21:", len(cina), "| di scadenza:", len(cs), pd.Series([g.year for g in cs]).value_counts().sort_index().to_dict())
m = calcola(list(S), "fxcm"); print("base                     ", breve(voto(serie(m.conto))))
for n, giorni, peso in (("scarto per 3 nei giorni del salto", cs, .4e-4), ("caso peggiore: scarto per 3 a ogni scadenza dal 13 al 21", [g for g in m.index if 13 <= g.day <= 21], .4e-4), ("anche la differenza per 3 (0,26 pb x 2)", cs, .92e-4)):
    e = pd.Series(0., index=m.index); e[[g for g in giorni if g in m.index]] = peso; x = (1 + 5 * m.uno) * (1 + 5 * (m.due - e)) - 1; print(n, int((e > 0).sum()), breve(voto(serie(x))))
F = fxcm(); o = pd.read_csv(R / "prova_001/operazioni_B.csv", parse_dates=["giorno"]); nuovi = [g for g in S if g.year == 2023 and g not in set(o.giorno) and g in m.index]
C = {c: h(c, [2023]) for c in ("EURJPY", "EURUSD", "GBPJPY", "GBPUSD", "AUDJPY", "AUDUSD", "CADJPY", "USDCAD", "CHFJPY", "USDCHF", "USDJPY")}; print("\ngiorni del 2023 che la prova non aveva:", len(nuovi)); dist = []
for g in nuovi:
    riga = []
    for q in ("08:00", "09:55", "11:00"):
        t = utc(g, q); mez = (F.BidOpen[t] + F.AskOpen[t]) / 2 if t in F.index else np.nan; st = []
        for x, y, seg in (("EURJPY", "EURUSD", 1), ("GBPJPY", "GBPUSD", 1), ("AUDJPY", "AUDUSD", 1), ("CADJPY", "USDCAD", -1), ("CHFJPY", "USDCHF", -1)):
            if t in C[x].index and t in C[y].index: st.append(C[x].o[t] / C[y].o[t] if seg == 1 else C[x].o[t] * C[y].o[t])
        d = (np.median(st) / mez - 1) * 1e4 if st else np.nan; dist.append(d); riga.append(f"{d:+.1f}({len(st)})")
    print(g.date(), *riga, f"tratti {m.uno[g]*1e4:+.1f} {m.due[g]*1e4:+.1f} pb, conto {m.conto[g]*100:+.2f}%")
d = pd.Series(dist); print("distanza degli incroci da FXCM, pb: mediana assoluta", d.abs().median().round(2), "massima", d.abs().max().round(2), "controlli", int(d.notna().sum()), "su", len(d))
