"""Domande 3 e 4: come nasce l'apertura del minuto, differenza nulla o rovesciata, riunioni giapponesi, dati cinesi delle 11:00 di Tokyo.  python3 -m forex.revisioni.repro.p001_notizie"""
from forex.revisioni.repro.p001_base import *
from forex.revisioni.repro.p001_conti import calcola, giornata
F, H = fxcm(), hist(); S = scadenze(); SI = pd.DatetimeIndex(list(S))
for n, d, o, c in (("FXCM vendita", F, "BidOpen", "BidClose"), ("HistData", H, "o", "c")):
    s = (d.index.to_series().diff() == MIN).to_numpy(); u = (np.isclose(d[o].to_numpy(), d[c].shift().to_numpy(), atol=1e-4))[s]; print(n, "apertura uguale alla chiusura del minuto prima: %.1f%%" % (100 * u.mean()), pd.Series(u).groupby(d.index.year[s]).mean().round(2).to_dict())
    i = d.index.get_indexer([utc(g, "09:55") for g in S]); i = i[i > 0]; print("   alle 9:55:", "%.1f%%" % (100 * np.isclose(d[o].to_numpy()[i], d[c].to_numpy()[i - 1], atol=1e-4).mean()))
b = pd.read_csv(R / "banche_centrali.csv", dtype=str); j = b[b.banca == "BOJ"]; j = j[j.data <= "2024-12-31"]; d = pd.to_datetime(j.data); print("\nriunioni giapponesi", len(j), "in giorni di scadenza", sum(x in S for x in d), "| ora scritta: min", min(j.ora_locale), "max", max(j.ora_locale), "| entro 5 minuti dalle 11:00:", sum(abs(int(q[:2]) * 60 + int(q[3:]) - 660) <= 5 for q in j.ora_locale))
amp = (H.h / H.l - 1) * 1e4; oggi = [x for x in d if x in S]; r = []
for g in d:
    w = amp[utc(g, "10:40"):utc(g, "13:30")]; 
    if len(w): r.append((str(g.date()), (w.idxmax() + pd.Timedelta(hours=9)).strftime("%H:%M"), round(w.max(), 1), round(amp[utc(g, "10:55"):utc(g, "11:05")].max(), 1), g in S))
r = pd.DataFrame(r, columns=["giorno", "picco", "ampiezza", "max_10:55_11:05", "scadenza"]); print("ora del minuto più ampio fra 10:40 e 13:30:", r.picco.str[:4].value_counts().sort_index().to_dict()); print(r[(r.picco < "11:25")].to_string(index=False))
m = calcola(list(S), "fxcm"); base = voto(serie(m.conto)); print("\nbase", breve(base))
# la regola vecchia del file comune (riunioni alle 11:00) avrebbe triplicato lo scarto dell'uscita: quanto?
extra = pd.Series(0.0, index=m.index); extra[[g for g in oggi if g in m.index]] = 2 * .2e-4; x = (1 + 5 * m.uno) * (1 + 5 * (m.due - extra)) - 1; print("riunioni alle 11:00, scarto per 3 all'uscita:", int((extra > 0).sum()), "giorni |", breve(voto(serie(x))))
