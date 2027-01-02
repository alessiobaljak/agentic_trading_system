"""Famiglia 43: tenuta della ricetta insieme: spese doppie e triple, minuto della decisione, mattina d'uscita, senza una valuta alla volta, giorni migliori tolti, segnali mescolati."""
import sys
from forex.ricerca.prova_080.prove import *
from forex.ricerca.prova_080.f41_insieme import mese
def togli(s, n): x = s.netto.copy(); x[x.sort_values().index[-n:]] = 0; return x
if __name__ == "__main__":
    d = dati(); r1 = {**BASE, "mese": mese()}; s, op, pe, W, pc = prova("insieme", r1, d); s0, op0, pe0, W0, pc0 = prova("solo cambio", BASE, d)
    for m in (1.5, 2.0, 3.0): prova(f"spese per {m}, insieme", r1, d, mult=m); prova(f"spese per {m}, solo cambio", BASE, d, mult=m)
    for n in (5, 10, 20): x = togli(s, n); y = togli(s0, n); print("senza i migliori", n, "giorni: insieme Sharpe", round(es.sharpe(x.to_numpy()), 2), [round(float(v) * 100, 1) for v in x.groupby(x.index.year).sum()], "solo cambio", round(es.sharpe(y.to_numpy()), 2), [round(float(v) * 100, 1) for v in y.groupby(y.index.year).sum()])
    print("giorni peggiori", (s.netto.nsmallest(6) * 100).round(1).to_dict()); print("giorni migliori", (s.netto.nlargest(6) * 100).round(1).to_dict())
    c = pd.DataFrame({"coppia": COPPIE, "netto": pc.sum(0) * 100, "solo cambio": pc0.sum(0) * 100, "uso": np.abs(W).mean(0)}).sort_values("netto"); print(c.head(6).round(2).to_string(index=False)); print(c.tail(12).round(2).to_string(index=False))
    o = pd.DataFrame(op, columns="g ora c dv pos costo sl".split()); print("ordini", len(o), "slittate", o.sl.sum(), "giri l'anno", round(s.mosso.sum() / 2 / 5, 0), "lordo per giro (punti base)", round(s.lordo.sum() / (s.mosso.sum() / 2) * 1e4, 2), "netto", round(s.netto.sum() / (s.mosso.sum() / 2) * 1e4, 2))
    o = pd.DataFrame(op0, columns="g ora c dv pos costo sl".split()); print("solo cambio: ordini", len(o), "lordo per giro", round(s0.lordo.sum() / (s0.mosso.sum() / 2) * 1e4, 2), "netto", round(s0.netto.sum() / (s0.mosso.sum() / 2) * 1e4, 2))
    g, E, T, Z, CH = d; A = np.asarray(g.year); sh = []
    for seme in range(12):
        q = np.random.default_rng(seme); i = np.arange(len(g))
        for a in np.unique(A): k = np.where(A == a)[0]; i[k] = q.permutation(k)
        sm = calcola(BASE, d, mescola=i)[0]; sh.append(round(es.sharpe(sm.netto.to_numpy()), 2))
    print("solo cambio, segnale mescolato fra i giorni: Sharpe", sh)
