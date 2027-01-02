"""Domande 2 e 3: orologio dei due archivi attorno alle ore della prova e qualità dei prezzi di FXCM.  python3 -m forex.revisioni.repro.p001_orari"""
from forex.revisioni.repro.p001_base import *
F, H = fxcm(), hist(); S = scadenze()
def fase(t):                                                                    # le quattro stagioni degli orologi: inverno, estate, e le settimane in cui New York è già in estate e Londra no
    u = t.tz_localize("UTC"); ny = np.array([x != pd.Timedelta(hours=-5) for x in pd.Series(u.tz_convert("America/New_York")).map(lambda x: x.utcoffset())]); lo = np.array([x != pd.Timedelta(0) for x in pd.Series(u.tz_convert("Europe/London")).map(lambda x: x.utcoffset())])
    return np.where(ny & lo, "estate", np.where(ny, "fra i due", "inverno"))
def tokyo(ix): return ix + pd.Timedelta(hours=9)
def banda(d): t = tokyo(d.index); m = t.hour * 60 + t.minute; return d[(m >= 450) & (m < 700) & (t.dayofweek < 5)]
hf, hh = banda(F), banda(H); rf = np.log((hf.BidOpen)).diff(); rh = np.log(hh.o).diff(); k = rf.index.intersection(rh.index); rf, rh = rf.reindex(k), rh.reindex(k); ok = pd.Series(k, index=k).diff() == MIN
x = pd.DataFrame({"f": rf, "h": rh, "anno": k.year}); g = pd.Series(k.normalize(), index=k); u = pd.DatetimeIndex(sorted(set(g))); x["fase"] = g.map(dict(zip(u, fase(u + pd.Timedelta(hours=1))))).to_numpy()
righe = []
for (a, f), y in x.groupby(["anno", "fase"]):
    righe.append({"anno": a, "fase": f, "minuti": len(y), **{s: round(y.h.corr(y.f.shift(s)), 2) for s in (-60, -2, -1, 0, 1, 2, 60)}})
print("legame al minuto HistData-FXCM fra le 7:30 e le 11:40 di Tokyo, per spostamento in minuti"); print(pd.DataFrame(righe).to_string(index=False))
q = F.BidOpen.reindex(H.index); dd = (H.o / q - 1) * 1e4; t = tokyo(dd.index)
print("\ndistanza fra le due vendite al minuto esatto degli ordini, punti base: mediana, 95°, massima"); 
for o in ("08:00", "09:55", "11:00"):
    w = dd.reindex([utc(g, o) for g in S]).dropna(); print(o, len(w), w.median().round(2), w.abs().quantile(.95).round(2), w.abs().max().round(2), str(w.abs().idxmax().date()), "| per anno mediana", w.groupby(w.index.year).median().round(2).to_dict())
amp = {"HistData": (H.h / H.l - 1) * 1e4, "FXCM": (F.BidHigh / F.BidLow - 1) * 1e4}
for n, a in amp.items():
    t = tokyo(a.index); hm = t.hour * 100 + t.minute; w = a[(t.dayofweek < 5)]; hm = hm[(t.dayofweek < 5)]; v = pd.DataFrame({"a": w.to_numpy(), "hm": hm, "anno": w.index.year})
    p = v[v.hm.isin([848, 849, 850, 851, 952, 953, 954, 955, 956, 957, 1059, 1100, 1101, 759, 800, 801])].pivot_table(index="anno", columns="hm", values="a").round(2); print("\nampiezza media del minuto,", n); print(p.to_string())
    z = v[(v.hm >= 945) & (v.hm < 1005)].groupby(["anno", "hm"]).a.mean().unstack(); print("minuto più agitato fra 9:45 e 10:04, per anno:", z.idxmax(axis=1).to_dict())
    g = pd.DatetimeIndex(sorted({x for x in t[t.dayofweek < 5].normalize()})); fm = dict(zip(g, fase(g + pd.Timedelta(minutes=50 - 0)))); v["fase"] = [fm[x] for x in t[t.dayofweek < 5].normalize()]
    z = v[(v.hm >= 945) & (v.hm < 1005)].groupby(["fase", "hm"]).a.mean().unstack(); z2 = v[(v.hm >= 840) & (v.hm < 860)].groupby(["fase", "hm"]).a.mean().unstack(); print("per stagione:", z.idxmax(axis=1).to_dict(), "| dati giapponesi delle 8:50:", z2.idxmax(axis=1).to_dict())
    ny = a.index.tz_localize("UTC").tz_convert("America/New_York"); hn = ny.hour * 100 + ny.minute; b = (hn >= 820) & (hn < 840) & (ny.dayofweek < 5); v = pd.DataFrame({"a": a[b].to_numpy(), "hm": hn[b], "anno": ny.year[b]}); print("dati americani delle 8:30, minuto più agitato fra 8:20 e 8:39:", v.groupby(["anno", "hm"]).a.mean().unstack().idxmax(axis=1).to_dict())
print("\nFXCM: qualità"); sp = (F.AskOpen / F.BidOpen - 1) * 1e4; print("minuti", len(F), "doppi", int(F.index.duplicated().sum()), "non pieni al minuto", int((F.index.second != 0).sum()), "differenza nulla", int((sp == 0).sum()), "rovesciata", int((sp < 0).sum()), "| ordine h<l", int((F.BidHigh < F.BidLow).sum()), "apertura fuori da min-max", int(((F.BidOpen > F.BidHigh) | (F.BidOpen < F.BidLow)).sum()))
print("per anno, differenza nulla o rovesciata:", (sp <= 0).groupby(F.index.year).sum().to_dict())
ferma = (F.BidHigh == F.BidLow) & (F.AskHigh == F.AskLow)
for o in ("08:00", "09:55", "11:00"):
    i = pd.DatetimeIndex([utc(g, o) for g in S]); w = sp.reindex(i); f = ferma.reindex(i); print(o, "presenti", int(w.notna().sum()), "| differenza pb: min", w.min().round(2), "mediana", w.median().round(2), "media", w.mean().round(2), "95°", w.quantile(.95).round(2), "max", w.max().round(2), str(w.idxmax().date()), "| nulla o rovesciata", int((w <= 0).sum()), "| minuto fermo", int((f == True).sum()), "| media per anno", w.groupby(w.index.year).mean().round(2).to_dict())
    vic = pd.concat([sp.reindex(i + n * MIN) for n in range(-5, 6)]); print("   nei 5 minuti prima e dopo: nulla o rovesciata", int((vic <= 0).sum()), "su", int(vic.notna().sum()), "mancanti", int(vic.isna().sum()))
