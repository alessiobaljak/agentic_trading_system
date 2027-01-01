"""Controllo a mano di tre operazioni a caso (seme fisso), rifatte dai minuti e dalla tabella delle differenze, senza usare motore.py."""
import numpy as np, pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_010 import motore

rng = np.random.default_rng(10)
tab = pd.read_csv("forex/ricerca/differenze.csv")


def diff(coppia, u):
    ny = u.tz_localize("UTC").tz_convert("America/New_York")
    g = tab[(tab.coppia == coppia) & (tab.giorno == ny.dayofweek) & (tab.ora == ny.hour)]
    return max(g[g.anno == ny.year].media.iloc[0], g.media.median()) + 0.0001


for coppia in rng.choice(TUTTE, 3, replace=False):
    ops, _ = motore.segnali(motore.prepara(coppia), 1.0, False)
    d = motore.conti(coppia, ops, motore.cambio(coppia))
    r = d.iloc[int(rng.integers(len(d)))]
    m = dati.minuti(coppia); e, u = r.entrata, r.uscita
    giorno = e.normalize()
    L = lambda g, h: pd.Timestamp(g).replace(hour=h, minute=0).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    N = lambda g: pd.Timestamp(g).replace(hour=16, minute=0).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    cal = dati.calendario(); k = cal.get_loc(giorno)
    ap = m[m.index >= L(giorno, 7)].o.iloc[0]; ieri = m[m.index < N(cal[k - 1])].c.iloc[-1]
    ora = e.floor("30min"); lon = ora.tz_localize("UTC").tz_convert("Europe/London")
    mosse = []
    for g in cal[k - 14:k]:
        q = pd.Timestamp(g).replace(hour=lon.hour, minute=lon.minute).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
        a = m.loc[L(g, 7):L(g, 7) + pd.Timedelta(minutes=15)]; v = m.loc[q - pd.Timedelta(minutes=5):q - pd.Timedelta(minutes=1)]
        if len(a) and len(v): mosse.append(abs(v.c.iloc[-1] / a.o.iloc[0] - 1))
    s = float(np.mean(mosse)); alta, bassa = max(ap, ieri) * (1 + s), min(ap, ieri) * (1 - s)
    ctrl = m[m.index < ora].c.iloc[-1]
    sc = 0.00002 if {coppia[:3], coppia[3:]} <= set("USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()) else 0.0001
    din, dout = diff(coppia, e), diff(coppia, u)
    pin, pout = m.o.loc[e], m.o.loc[u]
    mi, mo = r.cara_in, r.cara_out
    if r.lato > 0: netto = (pout * (1 - sc * mo - dout * (mo - 1))) / (pin * (1 + (din + sc) * mi)) - 1
    else: netto = 1 - (pout * (1 + (dout + sc) * mo)) / (pin * (1 - sc * mi - din * (mi - 1)))
    print(f"{coppia} lato {r.lato:+d} entrata {e} uscita {u} (ora di Greenwich) protezione {r.protezione}")
    print(f"  apertura {ap:.5f} ieri {ieri:.5f} sigma {s:.6f} giorni {len(mosse)} bande {bassa:.5f}/{alta:.5f} controllo {ctrl:.5f}")
    print(f"  entrata {pin:.5f} uscita {pout:.5f} differenza {din:.6f}/{dout:.6f} scarto {sc} per {mi:.0f}/{mo:.0f}")
    print(f"  lordo {r.lato*(pout/pin-1):+.6f}  netto a mano {netto:+.6f}  netto programma {r.netto:+.6f}  interessi {r.interessi}")
    if r.protezione:
        T = u.floor("30min"); q = m[m.index < T].c.iloc[-1]; med = m.loc[L(giorno, 7):T - pd.Timedelta(minutes=1)].c.mean()
        lt = T.tz_localize("UTC").tz_convert("Europe/London"); mv = []
        for g in cal[k - 14:k]:
            h = pd.Timestamp(g).replace(hour=lt.hour, minute=lt.minute).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
            a = m.loc[L(g, 7):L(g, 7) + pd.Timedelta(minutes=15)]; v = m.loc[h - pd.Timedelta(minutes=5):h - pd.Timedelta(minutes=1)]
            if len(a) and len(v): mv.append(abs(v.c.iloc[-1] / a.o.iloc[0] - 1))
        s2 = float(np.mean(mv)); a2, b2 = max(ap, ieri) * (1 + s2), min(ap, ieri) * (1 - s2)
        print(f"  uscita al controllo {T}: controllo {q:.5f} media {med:.5f} bande {b2:.5f}/{a2:.5f} differenza al controllo {diff(coppia, T):.6f}")
