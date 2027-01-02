"""Famiglia 46: la fine del mese da sola: quote, anni, segni a caso, e il rovescio dei giorni vicini."""
from forex.ricerca.prova_080 import motore_prove as MP
from forex.ricerca.prova_080.prove import *
from forex.ricerca.prova_080.f41_insieme import mese
if __name__ == "__main__":
    d = dati(); zero = {a: 0.0 for a in range(2016, 2021)}; B = BASE
    def p2(n, r, **k): s, op, pe, W, pc = MP.calcola(r, d, pend_fisse=zero, **k); print(f"{n:40s}", voto(s), flush=True); return s
    s = p2("solo fine mese", {**B, "mese": mese()}); x = s.netto[s.netto != 0]; print("giorni con risultato", len(x), "vinti", round(float((x > 0).mean()), 2)); m = (1 + s.netto).groupby([s.index.year, s.index.month]).prod() - 1; print("mesi in guadagno", round(float((m > 0).mean()), 2))
    for q in (2, 1, 0): p2(f"solo T-{q}", {**B, "mese": mese(att={q: (.0009 if q else -.0012)}, resto={q - 1: (.0004 if q else -.0005)})})
    for t in (1., 2., 3.): p2(f"tetto {t}", {**B, "mese": mese(), "tetto": t})
    vero = ricette_borsa = R.borsa_del_mese; sh = []
    for seme in range(30):
        q = np.random.default_rng(seme); g = d[0]; b, fm = vero(g); mm = (g.year * 12 + g.month); segno = pd.Series({u: q.choice([-1., 1.]) for u in np.unique(mm)}).reindex(mm).to_numpy(); MP.borsa_del_mese = lambda g_, b=b, fm=fm, s=segno: (np.abs(b) * s, fm); sh.append(round(es.sharpe(MP.calcola({**B, "mese": mese()}, d, pend_fisse=zero)[0].netto.to_numpy()), 2))
    print("segno della borsa tirato a sorte, mese per mese: Sharpe", sorted(sh)); MP.borsa_del_mese = vero
