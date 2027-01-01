"""Controllo a mano: rifà da zero, dai prezzi grezzi, operazioni scelte a caso (seme fisso) di coppie diverse e le confronta con il motore. Stampa solo a schermo."""
import numpy as np, pandas as pd
from forex.ricerca import spese
from forex.ricerca.prova_020 import motore as m

rng = np.random.default_rng(20)
for coppia, voglio in (("GBPUSD", "compra"), ("USDJPY", "vende"), ("EURNOK", "protezione"), ("USDZAR", "notte")):
    p = m.Coppia(coppia)
    ops = []
    for r in m.segnali(p):
        if r["manca"] or r["forza"] <= 0.5 or not r["c3"] or r["ie"] is None: continue
        t = m.operazione(p, r, "venerdi")
        ok = {"compra": t["lato"] > 0, "vende": t["lato"] < 0, "protezione": t["modo"] == "protezione", "notte": t["notti"] >= 4}[voglio]
        if ok: ops.append((r, t))
    r, t = ops[rng.integers(len(ops))]
    ny = lambda i: p.ny[i].strftime("%a %Y-%m-%d %H:%M")
    e, x = t["ie"], t["x"]
    print(f"== {coppia} {voglio}: lato {t['lato']:+d} uscita {t['modo']} salto {r['forza']:.2f}")
    print(" V", ny(r["iv"]), "D", ny(r["idom"]), "c3", ny(r["i3"]), "entra", ny(e), "(gmt", p.utc[e], ") esce", ny(x))
    print(" prezzi V %.5f D %.5f o_entr %.5f E %.5f L %.5f uscita %.5f atr %.5f" % (r["V"], p.o[r["idom"]], p.o[e], t["E"], t["livello_stop"], t["prezzo"], r["atr"]))
    print(" dif entr %.5f usc %.5f scarto %.5f/%.5f" % (p.d[e], p.d[x], p.s[e], p.s[x]), "tabella", spese.differenza(coppia, [p.utc[e], p.utc[x]]).round(5))
    # a mano: candele di ore e prezzi intorno
    g = pd.DataFrame({"h": p.h, "l": p.l}, index=p.ny)[p.ny[e]:p.ny[x]]
    if t["lato"] < 0: g = g * (1 + p.d[e:x + 1])[:, None]
    stop = (g["l"] <= t["livello_stop"]) if t["lato"] > 0 else (g["h"] >= t["livello_stop"])
    print(" primo tocco protezione:", stop.idxmax() if stop.any() else "mai", "| minimo/massimo del lato di chiusura %.5f %.5f" % (g["l"].min(), g["h"].max()))
    gg = [d for d in pd.bdate_range(p.ny[e].normalize(), p.ny[x].normalize()) if p.ny[e] < d + 17 * m.H <= p.ny[x]]
    tab = spese.tassi().reindex(pd.DatetimeIndex(gg), method="ffill")
    for d, (_, v) in zip(gg, tab.iterrows()):
        mg = max(spese.MARGINE.get(coppia[:3], 0.0075), spese.MARGINE.get(coppia[3:], 0.0075)); n = 3 if d.dayofweek == 2 else 1
        print("  notte", d.date(), d.day_name()[:3], "tassi %.4f %.4f" % (v[coppia[:3]], v[coppia[3:]]), "x%d = %.7f" % (n, (t["lato"] * (v[coppia[:3]] - v[coppia[3:]]) - mg) / 360 * n))
    netto = t["lato"] * (t["prezzo"] / t["E"] - 1) * p.usd(m.CAL[m.CAL.searchsorted((p.ny[x] + 7 * m.H).normalize())]) / p.usd((p.ny[e] + 7 * m.H).normalize()) + t["int_pagati"] + t["int_incassati"]
    print(" netto motore %.6f a mano %.6f lordo %.6f dif %.5f scarto %.5f int %.6f" % (t["netto"], netto, t["lordo"], t["differenza"], t["scarto"], t["int_pagati"] + t["int_incassati"]))
