"""Prova 081: controlli. `futuro` = i dati finiscono a metà 2019 e il passato deve restare identico; `mano` = tre operazioni rifatte dai minuti con un conto separato."""
import sys
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
if sys.argv[1] == "futuro":
    fine = pd.Timestamp("2019-06-27"); ar.FINE, ar.DOPO = fine, fine + pd.Timedelta(days=1); ar.ANNI, ar.STORIA = range(2016, 2020), range(2013, 2020)
    from forex.ricerca.prova_081 import ricette as rc
    for n in rc.RICETTE:
        s, d, G = rc.ricetta(n); v = pd.read_csv(rc.QUI / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True)["netto"]; a = v.reindex(s.index); k = s.index[:-1]
        print("ricetta", n, "giorni", len(s), "fino a", s.index[-1].date(), "differenza massima", float((s[k] - a[k]).abs().max()), "giorni diversi", int(((s[k] - a[k]).abs() > 1e-9).sum()))
else:
    from forex.ricerca import spese
    from forex.ricerca.prova_081 import ricette as rc
    from forex.ricerca.prova_081.conto import operazioni
    s, d, G = rc.ricetta(2); o = operazioni(d, G, rc.ORA); g = np.random.default_rng(5); o = o[~o.ancora_aperta]; scelte = pd.concat([o[o.lato == 1].sample(2, random_state=7), o[o.lato == -1].sample(2, random_state=7)])
    for _, x in scelte.iterrows():
        m = ar.minuti(x.coppia, [x.entrata.year, x.uscita.year] if x.entrata.year != x.uscita.year else [x.entrata.year]); q = x.coppia[3:]; giorni = rc.CAL[(rc.CAL >= x.entrata) & (rc.CAL <= x.uscita)]; tot = spe = notti = 0.0; un = 0.0; prec = None; conto = 1.0; e0 = (1 + s[:x.entrata - pd.Timedelta(days=1)]).prod()
        for gg in giorni:                                                       # un giorno alla volta: valore alle 16:10 di Londra, ordine, valore alle 17:00 di New York, notte
            t = (gg + pd.Timedelta(hours=16, minutes=10)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None); c = (gg + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); pe = m.o[m.index >= t].iloc[0]; pc = m.c[m.index < c].iloc[-1]; fx = (lambda p: 1.0 if q == "USD" else 1 / p)
            if prec is not None: tot += un * (pe - prec) * fx(pe)
            pos = G["posizione"].at[gg, x.coppia]; eq = (1 + s[:gg]).prod(); nuovo = pos * eq / (pc * fx(pc)) if gg < x.uscita else max(0, 0); nuovo = nuovo if gg < x.uscita or np.sign(pos) == x.lato else 0.0; mossa = (nuovo - un) * pe * fx(pe); spe += max(mossa, 0) * spese.differenza(x.coppia, [t])[0] + abs(mossa) * spese.scarto(x.coppia); un = nuovo
            tot += un * (pc - pe) * fx(pc); notti += abs(un * pc * fx(pc)) * spese.notte(x.coppia, [gg], int(x.lato))[0]; prec = pc
        print(x.coppia, "lato", x.lato, x.entrata.date(), "->", x.uscita.date(), "| a mano lordo", round(tot / e0, 6), "spese", round(-spe / e0, 6), "notti", round(notti / e0, 6), "| programma (somma dei giorni, in frazione del conto del giorno)", x.lordo_conto, x.spese_conto, x.notti_conto)
