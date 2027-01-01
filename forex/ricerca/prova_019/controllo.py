"""Controllo a mano: rifà alcune operazioni partendo dai minuti, con un calcolo separato, e stampa a schermo (niente file con prezzi)."""
import sys
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_019.motore import Coppia


def rifai(c, x, n):
    m = dati.minuti(c); ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
    T = x["segnale"].tz_localize("UTC").tz_convert("America/New_York")
    # candele di n ore contate dalle 17:00 di New York, rifatte con un ciclo sulle ultime 40
    s = ny.tz_localize(None) + pd.Timedelta(hours=7)
    chiave = s.normalize() + pd.to_timedelta(s.hour // n * n, unit="h")
    k = m.groupby(chiave).agg({"h": "max", "l": "min", "c": "last"})
    mia = T.tz_localize(None) + pd.Timedelta(hours=7 - n)
    u = k.loc[:mia].tail(21)
    med = u.c.tail(20).mean(); sd = u.c.tail(20).std(ddof=0); med1 = u.c.iloc[:20].mean(); sd1 = u.c.iloc[:20].std(ddof=0)
    pc = u.c.shift(); atr = np.maximum(u.h - u.l, np.maximum(abs(u.h - pc), abs(u.l - pc))).tail(20).mean()
    L = u.l.tail(2).min() - .25 * atr if x["lato"] > 0 else u.h.tail(2).max() + .25 * atr
    g = dati.giorni(c); g = g[g.index < x["giorno"]]
    mg = [g.c.iloc[-20:].mean(), g.c.iloc[-25:-5].mean()]
    tr = [max(g.h.iloc[i] - g.l.iloc[i], abs(g.h.iloc[i] - g.c.iloc[i - 1]), abs(g.l.iloc[i] - g.c.iloc[i - 1])) for i in range(-20, 0)]
    print(f"{c} n={n} lato={x['lato']} segnale NY {T:%a %Y-%m-%d %H:%M} UTC {x['segnale']:%H:%M}")
    print(f"  tendenza: spostamento/atr = {abs(mg[0]-mg[1])/np.mean(tr):.3f} (<0,5)")
    print(f"  prima: chiusa {u.c.iloc[-2]:.5f} bande {med1-2*sd1:.5f}/{med1+2*sd1:.5f}; segnale: chiusa {u.c.iloc[-1]:.5f} media {med:.5f} bande {med-2*sd:.5f}/{med+2*sd:.5f}")
    a = m.loc[x["entrata"]]; d = lambda t: float(spese.differenza(c, [t])[0]); sc = spese.scarto(c)
    print(f"  entrata {x['entrata']} apertura {a.o:.5f} differenza {d(x['entrata']):.6f} scarto {sc} notizia {x['notizia_entrata']}; protezione {L:.5f} obiettivo {med:.5f}")
    b = m.loc[x["uscita"]]
    print(f"  uscita {x['uscita']} (NY {x['uscita'].tz_localize('UTC').tz_convert('America/New_York'):%a %H:%M}) {x['come']}: o {b.o:.5f} h {b.h:.5f} l {b.l:.5f} differenza {d(x['uscita']):.6f}")
    prima = m.loc[x["entrata"]:x["uscita"]].iloc[:-1]
    if len(prima):
        q = 1 if x["lato"] > 0 else 1 + d(x["entrata"])
        print(f"  minuti prima dell'uscita: min {prima.l.min()*q:.5f} max {prima.h.max()*q:.5f}")
    k3 = lambda t: 3 if x["notizia_entrata"] and t == x["entrata"] else 1
    P = a.o * (1 + k3(x["entrata"]) * d(x["entrata"])) * (1 + k3(x["entrata"]) * sc) if x["lato"] > 0 else a.o * (1 - k3(x["entrata"]) * sc)
    u = x["uscita"].tz_localize("UTC")
    zone = (("America/New_York", ["08:30", "10:00", "14:00"]), ("Europe/London", ["07:00" if u.year >= 2020 else "09:30", "12:00"]),
            ("Europe/Berlin", ["13:45" if x["uscita"] < pd.Timestamp("2022-07-01") else "14:15"]))
    f = 3 if any(abs((u.tz_convert(z) - u.tz_convert(z).normalize()).total_seconds() / 60 - int(h[:2]) * 60 - int(h[3:])) <= 5 for z, hh in zone for h in hh) else 1
    print(f"  uscita nella finestra delle notizie: {f == 3}")
    du = d(x["uscita"]) * f
    if x["come"] == "obiettivo": X = med
    else:
        if x["come"] == "protezione":
            ap = b.o * (1 if x["lato"] > 0 else 1 + du); raw = ap if x["lato"] * (ap - L) <= 0 else L
        else: raw = b.o * (1 if x["lato"] > 0 else 1 + du)
        X = raw * (1 - x["lato"] * sc * f)
    netto = x["lato"] * (X / P - 1)
    print(f"  a mano netto (senza notte) {netto:.6f}; motore {x['netto']-x['notte']:.6f}; notte {x['notte']:.7f}")
    if x["notte"]:
        t = spese.tassi(); r = t.loc[x["giorno"]]
        print(f"  tassi {c[:3]} {r[c[:3]]:.4f} {c[3:]} {r[c[3:]]:.4f}; pezzi {[(str(g.date()), round(v,6)) for g,v in x['pezzi']]}")


if __name__ == "__main__":
    rng = np.random.default_rng(19)
    for c, n, vuole in (("EURUSD", 1, (1, "fine")), ("GBPJPY", 2, (-1, "protezione")), ("USDCAD", 4, (-1, "obiettivo")), ("AUDNZD", 1, (1, "protezione"))):
        ops = Coppia(c).operazioni(n)[0]
        buone = [o for o in ops if (o["lato"], o["come"]) == vuole and not o["notizia_entrata"]]
        rifai(c, buone[rng.integers(len(buone))], n)
    for c in ("EURHUF", "USDTRY", "GBPCAD", "USDZAR", "EURCZK"):
        notturne = [o for o in Coppia(c).operazioni(1)[0] if o["notte"]]
        if notturne: rifai(c, notturne[0], 1); break
    else: print("nessuna notte in queste coppie")
