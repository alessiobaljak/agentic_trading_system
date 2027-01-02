"""Prova 83, controlli sulle ricette: (1) niente futuro: tagliando tutti i dati alla sera prima il peso del giorno non cambia; (2) tre operazioni rifatte a mano dai minuti; (3) somma delle operazioni = conto."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import dati
C = rc.RICETTE[max(rc.RICETTE)]; D = dati(C["ora"], C["coppie"]); g = rc.lavorativi(); W, seg = rc.pesi(C, D, g); veri = (ar.calendario_economico(), ar.posizioni(), spese.tassi(), ar.indici()); rng = np.random.default_rng(83)
giorni = sorted(rng.choice(g[(g >= "2016-02-01") & (g <= ar.FINE)]  , 40, replace=False)); peggio = contro = 0.0
for d in map(pd.Timestamp, giorni):
    cal, pos, tas, ind = veri; rc.ar.indici = lambda: ind[ind.index < d].copy(); rc.ar.calendario_economico = lambda: cal[cal.giorno < d].copy(); rc.ar.posizioni = lambda: pos[pos.martedi <= d - pd.Timedelta(days=7)].copy(); rc.spese.tassi = lambda: tas[tas.index <= d]
    w2, _ = rc.pesi(C, {p: x[x.index < d] for p, x in D.items()}, g); peggio = max(peggio, float((w2.loc[d] - W.loc[d]).abs().max())); w3, _ = rc.pesi(C, {p: x[x.index < d - pd.Timedelta(days=5)] for p, x in D.items()}, g); contro = max(contro, float((w3.loc[d] - W.loc[d]).abs().max()))
rc.ar.calendario_economico, rc.ar.posizioni, rc.spese.tassi = (lambda: veri[0].copy()), (lambda: veri[1].copy()), (lambda: veri[2]); rc.ar.indici = lambda: veri[3].copy(); print("1. differenza massima dei pesi su 40 giorni:", peggio, "| controprova: peso medio", round(float(W.loc[giorni].abs().mean().mean()), 3), "e, tolti cinque giorni in piu', differenza", round(contro, 4))
s, ops, tot, perc, lev, seg = rc.conto(C, D, dettaglio=True); sc = {p: spese.scarto(p) for p in C["coppie"]}
semplici = ops[(ops.ordini == 1) & ops.fuori.notna()]; scelte = pd.concat([semplici[semplici.lato == 1].sample(2, random_state=3), semplici[semplici.lato == -1].sample(2, random_state=5), semplici[(semplici.coppia == "USDZAR")].sample(1, random_state=1)])
for _, o in scelte.iterrows():
    m = ar.minuti(o.coppia, sorted({o.dentro.year, o.fuori.year})); p1, p2 = m.o[o.dentro], m.o[o.fuori]; ny = lambda t: t.tz_localize("UTC").tz_convert(rc.NY); f = lambda t: o.coppia == "USDZAR" and ny(t).dayofweek == 3
    compra, vende = (o.dentro, o.fuori) if o.lato > 0 else (o.fuori, o.dentro); k = lambda t: sc[o.coppia] * (3 if f(t) else 1); df = spese.differenza(o.coppia, [compra], np.array([f(compra)]))[0]; pc, pv = m.o[compra] * (1 + df) * (1 + k(compra)), m.o[vende] * (1 - k(vende)); U = abs(o.peso) * o.conto
    utile = U * (pv - pc) / p2; G = s.index[(s.index >= ny(o.dentro).normalize().tz_localize(None)) & (s.index < ny(o.fuori).normalize().tz_localize(None))]; inte = U * spese.notte(o.coppia, G, int(o.lato)).sum()
    print("2.", o.coppia, "compra" if o.lato > 0 else "vende", ny(o.dentro).strftime("%a %d/%m/%Y %H:%M"), "->", ny(o.fuori).strftime("%a %d/%m/%Y %H:%M"), f"valore {U:.0f} $; a mano: prezzo e spese {utile:.2f}, interessi {inte:.2f}; programma {o.usd + o.spese:.2f}, {o.interessi:.2f}")
print("3. somma operazioni", round(float((ops.usd + ops.spese + ops.interessi).sum()), 2), "conto finale meno iniziale", round(float(rc.CONTO * ((1 + s).prod() - 1)), 2), "| leva massima", round(lev.max(), 2), "| giorni", len(s))
e = ops.copy(); e["ora"] = pd.DatetimeIndex(e.dentro).tz_localize("UTC").tz_convert(rc.NY).strftime("%H:%M"); print("ore di entrata", e.ora.value_counts().head(5).to_dict())
t = e[e.fuori.notna()]; dur = np.array([len(s.index[(s.index >= a) & (s.index < b)]) for a, b in zip(pd.DatetimeIndex(t.dentro).tz_localize("UTC").tz_convert(rc.NY).tz_localize(None).normalize(), pd.DatetimeIndex(t.fuori).tz_localize("UTC").tz_convert(rc.NY).tz_localize(None).normalize())]); print("tenuta in giorni di scambio: minimo", dur.min(), "mediana", np.median(dur), "massimo", dur.max(), "| sotto 3:", int((dur < 3).sum()), "| oltre 126:", int((dur > 126).sum()))
