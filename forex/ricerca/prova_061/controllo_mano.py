"""Prova 61: tre operazioni della versione A estratte a caso (seme 61), rifatte dai prezzi al minuto senza usare il conto."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_061")
import calcolo as K
from forex.ricerca import dati, spese

prezzi, segnali = K.prepara()
r = K.conto(K.GRUPPO, K.bersagli_gruppo(segnali["A"]), 0.5, prezzi)
op = r["operazioni"]
rng = np.random.default_rng(61)
comprate = op[op.lato > 0]; vendute = op[op.lato < 0]; giu = vendute[vendute.coppia.str.startswith("USD")]
scelte = [comprate.iloc[rng.integers(len(comprate))], vendute[~vendute.coppia.str.startswith("USD")].iloc[rng.integers(len(vendute[~vendute.coppia.str.startswith("USD")]))], giu.iloc[rng.integers(len(giu))]]
tassi = spese.tassi()
for x in scelte:
    c = x.coppia; m = dati.minuti(c)
    pin = float(m.o.loc[x.entrata]); pout = float(m.o.loc[x.uscita]) if x.uscita.hour < 12 else float(m.c.loc[x.uscita])
    lon = (x.entrata.tz_localize("UTC").tz_convert("Europe/London").strftime("%a %d/%m/%Y %H:%M"), x.uscita.tz_localize("UTC").tz_convert("Europe/London").strftime("%a %d/%m/%Y %H:%M"))
    compra = x.entrata if x.lato > 0 else x.uscita
    d = float(spese.differenza(c, [compra])[0]); s = spese.scarto(c)
    forte = bool(K.forti([x.entrata])[0] or K.forti([x.uscita])[0])
    if x.lato > 0: pe, pu = pin * (1 + d) * (1 + s), pout * (1 - s)
    else: pe, pu = pin * (1 - s), pout * (1 + d) * (1 + s)
    unita = 0.5 * x.E / (pin * (1 / pin if c.startswith("USD") else 1))
    cv = 1 / pout if c.startswith("USD") else 1.0
    prezzo = x.lato * unita * (pu - pe) * cv
    notti, inter = 0, 0.0
    for g in K.CAL[(K.FINE_G > np.datetime64(x.entrata)) & (K.FINE_G <= np.datetime64(x.uscita))]:
        fine = np.datetime64((g + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None))
        ms = float(m.c.iloc[m.index.searchsorted(fine) - 1])
        valore = unita * ms * (1 / ms if c.startswith("USD") else 1)
        n = 3 if g.dayofweek == (3 if c == "USDCAD" else 2) else 1
        t = tassi.loc[g]
        inter += valore * (x.lato * (t[c[:3]] - t[c[3:]]) - 0.0075) / 360 * n
        notti += n
    print(f"{c} {'comprata' if x.lato > 0 else 'venduta'} | Londra {lon[0]} -> {lon[1]} | prezzo {pin:.5f} -> {pout:.5f} | differenza {d*1e4:.2f} e scarto {s*1e4:.2f} centesimi di punto per cento | forti {forte}")
    print(f"   a mano: prezzo e spese {prezzo / x.E:+.6f}, interessi {inter / x.E:+.6f} ({notti} notti), totale {(prezzo + inter) / x.E:+.6f} | programma {x.netto / x.E:+.6f} ({x.notti} sere)")
