"""Famiglia 54: chi sceglie le quote crede a spese piu alte di quelle vere (prudenza): meno ordini, solo quando l'attesa è grande. Con spese vere e con spesa tripla alle 16:01."""
from forex.ricerca.prova_080.prove import *
if __name__ == "__main__":
    d = dati(); g = giorni_di_scambio(); t = istanti(g, DECISIONE); f0 = forti(t)
    def piu16(s, op):
        o = pd.DataFrame(op, columns="g ora c dv pos costo sl".split()); o = o[o.ora == "16:01"]; o["g"] = pd.to_datetime(o.g); piu = np.zeros(len(g))
        for c, x in o.groupby("c"): i = g.get_indexer(x.g); k = spese.differenza(c, t[i], np.ones(len(i), bool)) - spese.differenza(c, t[i], f0[i]); dv = x.dv.to_numpy(); np.add.at(piu, i, np.maximum(dv, 0) * k + np.abs(dv) * spese.scarto(c) * np.where(f0[i], 0, 2))
        s = s.copy(); s["netto"] = s.netto - piu[g.get_indexer(s.index)]; return s
    for N in (1, 2):
        for k in (1., 1.25, 1.5, 2., 3.):
            for av in (10., 7.): s, op, pe, W, pc = prova(f"ricetta {N} prudenza {k} avv {av}", {**RICETTE[N], "prudenza": k, "avversione": av}, d); v = voto(piu16(s, op)); print("        con spesa per 3 alle 16:01:", v["anno"], v["sharpe"], v["dd"], v["anni"])
