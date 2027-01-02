"""Tre operazioni scelte a caso (seme 76), rifatte a mano dai minuti e confrontate col motore. A schermo anche i prezzi, nei file no."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_076 import calcolo as k
from forex.ricerca.prova_076.comune import depositi, segnali, QUI

rng = np.random.default_rng(76); acc = set(segnali(2).index); tg = depositi()
righe = []
for coppia in ("EURCHF", "USDCHF", "CHFJPY"):
    ops = k.calendario_operazioni(coppia, acc); j = int(rng.integers(len(ops))); te, _, tu, _ = ops[j]
    d = dati.minuti(coppia); conv = dati.minuti("USD" + coppia[3:]); lato = k.LATO[coppia]
    londra = lambda t: t.tz_localize("UTC").tz_convert("Europe/London")
    v = (londra(te).tz_localize(None).normalize() - pd.Timedelta(days=4))
    be = float(d.at[te, "o"]); bu = float(d.at[tu, "o"])
    ce = 1 / float(conv["o"].asof(te)) if te not in conv.index else 1 / float(conv.at[te, "o"])
    cu = 1 / float(conv.at[tu, "o"]) if tu in conv.index else 1 / float(conv["c"].asof(tu))
    compra = te if lato > 0 else tu
    diff = float(spese.differenza(coppia, [compra])[0]); s = spese.scarto(coppia)
    if lato > 0: pe, pu = be * (1 + diff) * (1 + s), bu * (1 - s)
    else: pe, pu = be * (1 - s), bu * (1 + diff) * (1 + s)
    netto_p = lato * (pu / pe - 1) * cu / ce
    # notti contate una per una: tassi noti il giorno prima, margine 0,75%, mercoledì per tre
    tassi = spese.tassi(); notti = []; g = (te.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)).normalize()
    while True:
        chiusura = (g + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
        if chiusura > tu: break
        if chiusura > te and g.dayofweek < 5 and (g.month, g.day) not in ((12, 25), (1, 1)):
            r = tassi.loc[g]; x = (lato * (r[coppia[:3]] - r[coppia[3:]]) - 0.0075) / 360 * (3 if g.dayofweek == 2 else 1); notti.append(x)
        g += pd.Timedelta(days=1)
    mano = netto_p + sum(notti)
    motore = k.giro(coppia, te, be, tu, bu)
    r0 = tassi.loc[londra(te).tz_localize(None).normalize()]
    print(f"{coppia} lato {lato:+d} v {v.date()} TG {tg[v]:.3f} prima {tg[v - pd.Timedelta(days=7)]:.3f} D {tg[v] - tg[v - pd.Timedelta(days=7)]:.3f}")
    print(f"  entrata {londra(te):%Y-%m-%d %H:%M} Londra prezzo {be:.5f}; uscita {londra(tu):%Y-%m-%d %H:%M} prezzo {bu:.5f}")
    print(f"  diff {diff:.6f} scarto {s} tassi {coppia[:3]} {r0[coppia[:3]]:.4f} {coppia[3:]} {r0[coppia[3:]]:.4f} notti {len(notti)} interessi {sum(notti):.6f}")
    print(f"  netto a mano {mano:.6f} motore {motore['netto']:.6f} scarto fra i due {abs(mano - motore['netto']):.2e}")
    righe.append({"coppia": coppia, "lato": lato, "venerdi": str(v.date()), "D_miliardi": round(float(tg[v] - tg[v - pd.Timedelta(days=7)]), 3),
                  "entrata_londra": f"{londra(te):%Y-%m-%d %H:%M}", "uscita_londra": f"{londra(tu):%Y-%m-%d %H:%M}", "differenza": round(diff, 6), "scarto_a_ordine": s,
                  "notti": len(notti), "interessi": round(float(sum(notti)), 6), "netto_mano": round(float(mano), 6), "netto_motore": round(float(motore["netto"]), 6)})
    del d, conv
pd.DataFrame(righe).to_csv(QUI / "controllo_mano.csv", index=False)
