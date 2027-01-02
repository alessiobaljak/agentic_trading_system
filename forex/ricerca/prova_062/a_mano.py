"""Prova 62: tre operazioni scelte a caso, rifatte a mano dai minuti e confrontate col motore. Stampa ore, prezzi e spese (a schermo, non nel repository)."""
import numpy as np
import pandas as pd
import calcola as K
import eventi as E
from forex.ricerca import dati, spese

P = K.prezzi()
s = E.sorprese()
ev = E.gruppo(s)
gen = np.random.default_rng(62)
while True:
    scelti = [ev[i] for i in gen.choice(len(ev), 3, replace=False)]
    if len({e['lato'] for e in scelti}) == 2:
        break
for e in scelti:
    r = K.simula(P, [e], 5)
    o = r['op'].iloc[0]
    cp, lato = e['coppia'], e['lato']
    m = dati.minuti(cp)
    sorpresa = s.iloc[e['k']]
    g_in, g_out = K.CAL[e['d']], K.CAL[min(e['d'] + 4, K.N - 1)]
    t_in = (g_in + pd.Timedelta('08:05:00')).tz_localize('Europe/London').tz_convert('UTC').tz_localize(None)
    t_out = (g_out + pd.Timedelta('15:55:00')).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)
    riga_in, riga_out = m[m.index >= t_in].iloc[0], m[m.index >= t_out].iloc[0]
    pin, pout = riga_in['o'], riga_out['o']
    ti, to = riga_in.name, riga_out.name
    forte = K.forti([ti, to])
    sl = spese.scarto(cp) * np.where(forte, 3, 1)
    d = spese.differenza(cp, [ti if lato > 0 else to], [forte[0 if lato > 0 else 1]])[0]
    compra = (pin if lato > 0 else pout) * (1 + d) * (1 + sl[0 if lato > 0 else 1])
    vende = (pout if lato > 0 else pin) * (1 - sl[1 if lato > 0 else 0])
    if cp[3:] == 'USD':
        conv = 1.0
    else:
        u = dati.minuti('USD' + cp[3:])['o']
        conv = (1 / u[u.index >= t_out].iloc[0]) / (1 / u[u.index >= t_in].iloc[0])
    prezzo = (vende / compra - 1 if lato > 0 else -(compra / vende - 1)) * conv * e['quota']
    notti = [g for g in K.CAL[(K.CAL >= g_in) & (K.CAL < g_out)]]
    n = sum(spese.notte(cp, [g], lato)[0] for g in notti) * e['quota']
    print(f"{cp} lato {lato:+d} {sorpresa.valuta} sorpresa del {sorpresa.giorno.date()} verso {sorpresa.verso:+d}; entrata {ti} a {pin}, uscita {to} a {pout}")
    print(f"  differenza {d:.6f} scarto {sl[0]:.6f}/{sl[1]:.6f} conv {conv:.6f} notti {len(notti)} ({', '.join(x.day_name()[:3] for x in notti)}) interessi+margine {n:.7f}")
    print(f"  netto a mano {prezzo + n:.8f} motore {o.netto:.8f} (interessi motore {o.interessi + o.margine:.7f})")
