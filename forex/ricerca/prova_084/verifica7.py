"""Passare per gli incroci o solo per le coppie col dollaro deve dare lo stesso guadagno prima delle spese, se la leva non conta: serve a escludere guadagni finti nati dai prezzi degli incroci."""
import numpy as np, pandas as pd
from forex.ricerca.prova_084.ricette import *

if __name__ == "__main__":
    for n in (1, 2):
        x, v = voluti(n)
        for leva in (50.0, 5.0):
            for sd in (False, True):
                r = conto(x, v, ORA, leva, solo_dollaro=sd); g = r["giorni"]; a = lambda c: [round(100 * float(q), 1) for q in g[c].groupby(g.index.year).sum()]; s = 100 * (g.differenza + g.scarto - g.interessi).sum() / 5; print(f"ricetta {n}, leva massima {leva:.0f}, {'solo dollaro' if sd else 'incroci     '}: lordo {a('lordo')}, l'anno {100 * g.lordo.sum() / 5:.1f}, spese l'anno {s:.1f}, leva media {g.leva.mean():.2f}, giorni con leva oltre 4,8: {int((g.leva > 4.8).sum())}, esposizione media per valuta {r['quote_valute'].abs().mean().mean():.3f}", flush=True)
