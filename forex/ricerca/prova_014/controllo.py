"""Prova 014: tre operazioni a caso rifatte minuto per minuto, senza usare la logica di motore.py."""
import random
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_014 import motore

random.seed(14)
for coppia in random.sample(["EURUSD", "GBPJPY", "AUDNZD", "USDCHF", "EURGBP", "NZDCAD"], 3):
    ops, _ = motore.operazioni(coppia, ("A",))
    ops = motore.valuta_in_giorni(coppia, ops)
    r = random.choice(ops)
    e, u = pd.Timestamp(r["entrata"]), pd.Timestamp(r["uscita"])
    oggi = e.tz_localize("UTC").tz_convert("America/New_York").date()
    m, g = dati.minuti(coppia), dati.giorni(coppia)
    prima = g[g.index < pd.Timestamp(oggi)].tail(7)
    amp = (prima.h - prima.l)
    H, L = prima.h.iloc[-1], prima.l.iloc[-1]
    lon = pd.Timestamp(f"{oggi} 07:00").tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    ny16 = pd.Timestamp(f"{oggi} 16:00").tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    d = lambda t: float(spese.differenza(coppia, [t])[0])
    primo = m[m.index >= lon].iloc[:1]
    d0 = d(primo.index[0]); alto = H * (1 + d0)
    tocco = None
    for t, x in m[(m.index >= lon) & (m.index < lon + pd.Timedelta(hours=12))].iterrows():
        if x.h * (1 + d(t)) >= alto or x.l <= L: tocco = (t, x); break
    print(f"== {coppia} {oggi} lato {r['lato']:+d} motivo {r['motivo']}")
    print(" ampiezze dei 7 giorni:", [round(float(a), 5) for a in amp], "| ieri il più stretto:", bool(amp.iloc[-1] < amp.iloc[:-1].min()))
    print(f" ieri H {H:.5f} L {L:.5f} | 7:00 Londra = {lon} apertura {primo.o.iloc[0]:.5f} | differenza {d0:.6f} | bordo alto acquisto {alto:.5f}")
    t, x = tocco
    print(f" primo tocco {t} o {x.o:.5f} h {x.h:.5f} l {x.l:.5f} | entrata motore {e} a {r['px_in']:.5f} | scarto {spese.scarto(coppia)}")
    stop = L if r["lato"] == 1 else alto
    st = None
    for t2, y in m[(m.index >= t) & (m.index < ny16)].iterrows():
        if (y.l <= stop) if r["lato"] == 1 else (y.h * (1 + d(t2)) >= stop): st = (t2, y); break
    t2, y = st if st else next(iter(m[m.index >= ny16].iloc[:1].iterrows()))
    print(f" uscita a mano {t2} o {y.o:.5f} h {y.h:.5f} l {y.l:.5f} ({'protezione' if st else 'orario'}) | motore {u} a {r['px_out']:.5f} | 16:00 NY = {ny16}")
    lordo_netto = r["lato"] * (r["px_out"] / r["px_in"] - 1)
    print(f" lordo {r['lordo']:+.6f} differenza {r['differenza']:.6f} scarto {r['scarto']:.6f} notizie {r['notizie']:.6f} notti {r['notti']} interessi {r['interessi_pagati']:.6f}/{r['interessi_incassati']:.6f}")
    print(f" netto motore {r['netto']:+.6f} | a mano da prezzi meno notizie {lordo_netto - r['notizie']:+.6f} | lordo-differenza-scarto-notizie {r['lordo']-r['differenza']-r['scarto']-r['notizie']:+.6f}")
