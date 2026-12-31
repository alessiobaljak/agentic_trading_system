"""Tutte le scelte prudenti insieme: indice della sera prima (le 7 decisioni diverse trovate da varie.py), spese doppie, azioni intere anche comprate, contanti senza interessi, interessi dal regolamento."""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import pandas as pd, conto_mio as M
D = M.dati(); c = D["c"]; dz = M.dt_56(D["epu"], D["cal"])
for g, v in {"2024-12-27": 1.08, "2025-01-03": 0.44, "2025-01-10": 0.59, "2025-01-17": 1.07, "2025-08-29": 1.01, "2026-11-13": 0.63, "2026-11-20": 0.04}.items(): dz[pd.Timestamp(g)] = v
P, _ = M.posizioni(D, dz4=dz); S = M.mis(M.spy_tenuto(D), c)
for nome, kw in (("indice della sera prima", {}), ("+ spese doppie", dict(spese=2.0)), ("+ azioni intere", dict(spese=2.0, intere_lunghe=True)),
                 ("+ contanti fermi e interessi dal regolamento", dict(spese=2.0, intere_lunghe=True, contanti=0.0, regolamento=True))):
    r = []
    for q in (M.Q_A, M.Q_U):
        W = M.unisci(P, q); r.append(M.mis(M.conto(D, W, M.moltiplicatore(D, W), **kw)[0], c))
    a, u = r
    print(f"{nome:<48} A {a['annuo']*100:.2f}% {a['discesa']*100:.2f}% {a['sharpe']:.2f} | U {u['annuo']*100:.2f}% {u['discesa']*100:.2f}% | SPY {S['annuo']*100:.2f}% {S['discesa']*100:.2f}% | condizioni",
          "si" if a["annuo"] > S["annuo"] and a["discesa"] >= S["discesa"] else "NO", "si" if a["annuo"] > u["annuo"] else "NO", "si" if a["sharpe"] >= 0.5516 else "NO")
