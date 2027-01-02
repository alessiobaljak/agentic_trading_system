"""Controllo a mano: tre operazioni a caso (seme fisso), rifatte riga per riga dai minuti, senza usare il motore per i conti.
I prezzi si vedono solo a schermo, non si salvano."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
import random
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_047 import motore

LON, NYC, UTC = ZoneInfo("Europe/London"), ZoneInfo("America/New_York"), ZoneInfo("UTC")


def sfasato(g):
    t = pd.Timestamp(g).replace(hour=12)
    return (t.tz_localize(LON).utcoffset() - t.tz_localize(NYC).utcoffset()) != pd.Timedelta(hours=5)


caso = random.Random(20270102)
for coppia, cosa in zip(caso.sample(["EURUSD", "GBPUSD", "USDJPY", "EURGBP", "GBPJPY", "AUDUSD", "USDCHF"], 3), ["acquisto", "vendita", "protezione"]):
    cp = motore.Coppia(coppia)
    ops, _, _ = motore.tutto(cp, versioni=("B",))
    ops = ops[ops["giorno"].map(sfasato)]
    scelta = {"acquisto": (ops.lato == 1) & (ops.motivo != "protezione"), "vendita": (ops.lato == -1) & (ops.motivo != "protezione"),
              "protezione": ops.motivo == "protezione"}[cosa]
    op = ops[scelta].iloc[caso.randrange(int(scelta.sum()))]
    g = op.giorno
    d = dati.minuti(coppia, [g.year] if g.month > 3 else [g.year - 1, g.year])
    ora = lambda h, m=0: (g + pd.Timedelta(hours=h, minutes=m)).tz_localize(LON).tz_convert(UTC).tz_localize(None)
    notte = d[(d.index >= ora(0)) & (d.index < ora(8))]
    H, L = notte.h.max(), notte.l.min(); W = H - L; U, D = H + 0.05 * W, L - 0.05 * W
    ny = d.index.tz_localize(UTC).tz_convert(NYC).tz_localize(None) + pd.Timedelta(hours=7)
    gg = d.groupby(ny.normalize()).agg(h=("h", "max"), l=("l", "min"), n=("h", "size"))
    gg = gg[(gg.index.dayofweek < 5) & (gg.n >= 600) & (gg.index < g)].tail(20); A = (gg.h - gg.l).mean()
    precedenti = []
    for x in reversed(motore.CAL[motore.CAL < g]):
        a, b = ((x + pd.Timedelta(hours=h)).tz_localize(LON).tz_convert(UTC).tz_localize(None) for h in (0, 8))
        n = d[(d.index >= a) & (d.index < b)]
        if len(n) >= 300: precedenti.append(n.h.max() - n.l.min())
        if len(precedenti) == 20: break
    finestra = d[(d.index >= ora(8)) & (d.index < ora(11, 55))]
    tocco = finestra[(finestra.h >= U) | (finestra.l <= D)]
    t = tocco.index[0]; r = tocco.iloc[0]; lato = 1 if r.h >= U else -1
    forte = lambda x: bool(motore.notizie(pd.DatetimeIndex([x]).as_unit("ns"))[0])
    diff = lambda x: float(spese.differenza(coppia, [x], [forte(x)])[0])
    sc = lambda x: spese.scarto(coppia) * (3 if forte(x) else 1)
    E = max(U, r.o) * (1 + diff(t)) * (1 + sc(t)) if lato == 1 else min(D, r.o) * (1 - sc(t))
    liv = D if lato == 1 else U; T = E + lato * 1.5 * abs(E - liv)
    X = None
    for x, m in d[(d.index >= t) & (d.index < ora(16))].iterrows():
        f = 1 if lato == 1 else 1 + diff(x)
        stop = m.l <= D if lato == 1 else m.h * f >= U
        ob = x > t and (m.h >= T * (1 + sc(x)) if lato == 1 else m.l * f <= T * (1 - sc(x)))
        if stop:
            if lato == 1: X = (D if x == t else min(D, m.o)) * (1 - sc(x))
            else: X = (U if x == t else max(U, m.o * f)) * (1 + sc(x))
            motivo, tx = "protezione", x; break
        if ob: X, motivo, tx = T, "obiettivo", x; break
    if X is None:
        tx = d.index[d.index >= ora(16)][0]; m = d.loc[tx]; motivo = "tempo"
        X = m.o * (1 - sc(tx)) if lato == 1 else m.o * (1 + diff(tx)) * (1 + sc(tx))
    netto = lato * (X / E - 1); peso = min(0.0005 / (abs(E - liv) / E), 0.5)
    uguale = abs(netto - op.netto) < 1e-12 and np.datetime64(t, "m") == op.entrata and np.datetime64(tx, "m") == op.uscita and lato == op.lato and abs(peso - op.peso) < 1e-12
    loc = lambda x, z: x.tz_localize(UTC).tz_convert(z).strftime("%H:%M")
    print(f"{cosa}: {coppia} {g.date()} lato {lato} W/A {W / A:.3f} stretta {W < np.median(precedenti)} ({len(precedenti)}) notte {len(notte)} min; UGUALE AL MOTORE: {uguale}")
    print(f"  H {H:.5f} L {L:.5f} U {U:.5f} D {D:.5f} | minuto o {r.o:.5f} h {r.h:.5f} l {r.l:.5f} | E {E:.5f} X {X:.5f} T {T:.5f}")
    print(f"  entrata UTC {t.strftime('%H:%M')} Londra {loc(t, LON)} New York {loc(t, NYC)}; uscita UTC {tx.strftime('%H:%M')} Londra {loc(tx, LON)} ({motivo})")
    compra = t if lato == 1 else tx
    print(f"  differenza {diff(compra) * 100:.4f}% (forte {forte(compra)}) scarto entrata {sc(t) * 100:.4f}% netto {netto * 100:.4f}% peso {peso:.3f} sul conto {netto * peso * 100:.4f}%")
g = pd.Timestamp("2019-05-08")
for c in ("USDJPY", "EURUSD"):
    tas = spese.tassi().loc[g]
    for lato in (1, -1):
        atteso = (lato * (tas[c[:3]] - tas[c[3:]]) - 0.0075) / 360 * 3
        print(f"notte {c} mercoledì {g.date()} lato {lato}: {spese.notte(c, [g], lato)[0] * 1e4:.4f} a mano {atteso * 1e4:.4f} (punti base); tassi {tas[c[:3]] * 100:.2f} {tas[c[3:]] * 100:.2f}")
