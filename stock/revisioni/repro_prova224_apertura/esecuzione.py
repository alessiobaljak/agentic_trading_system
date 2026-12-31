"""Domande 5 e 6: spese, debito, margine, azioni intere e modi di eseguire con 10.000 $ nel 2025-2026; e quanto sposta ogni differenza fra il calcolo e una riga del paper.
    python3 -W ignore esecuzione.py"""
import sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np
import pandas as pd
import conto_mio as M

D = M.dati(); P, info = M.posizioni(D); cal = D["cal"]; c = D["c"]
per = (cal >= M.INI) & (cal <= M.FIN)
WW = {k: M.unisci(P, q) for k, q in (("A", M.Q_A), ("U", M.Q_U))}
mm = {k: M.moltiplicatore(D, W) for k, W in WW.items()}
spy = M.mis(M.spy_tenuto(D), c)


def prova(nome, **kw):
    r = {}
    for k in ("A", "U"):
        x, det = M.conto(D, WW[k], mm[k], **kw)
        r[k] = M.mis(x, c); r[k + "d"] = det
    a, u = r["A"], r["U"]
    ok = (a["annuo"] > spy["annuo"] and a["discesa"] >= spy["discesa"], a["annuo"] > u["annuo"], a["sharpe"] >= 0.5516)
    print(f"{nome:<58} A {a['annuo']*100:5.2f}% {a['discesa']*100:6.2f}% {a['sharpe']:.2f} | U {u['annuo']*100:5.2f}% {u['discesa']*100:6.2f}% {u['sharpe']:.2f} | A-U {(a['annuo']-u['annuo'])*100:+.2f} | condizioni {' '.join('si' if z else 'NO' for z in ok)}")
    return r


print(f"SPY {spy['annuo']*100:.2f}% {spy['discesa']*100:.2f}% {spy['sharpe']:.2f}")
b = prova("come la prova")
g = []
M.conto(D, WW["A"], mm["A"], giornale=g)
g = pd.DataFrame(g, columns=["giorno", "quando", "fondo", "dollari", "obiettivo", "conto"])
print("  ordini di A:", len(g), "in 479 giorni; al giorno", round(len(g) / 479, 1), "; mediana", round(g.dollari.abs().median(), 2), "$; sotto 1 $:", round((g.dollari.abs() < 1).mean() * 100), "%; sotto 5 $:",
      round((g.dollari.abs() < 5).mean() * 100), "%")
v = g.dollari.abs()
print("  scambiato in tutto", round(v.sum()), "$; negli ordini sopra 100 $:", round(v[v > 100].sum() / v.sum() * 100), "%; per fondo:", {s: round(x) for s, x in v.groupby(g.fondo).sum().items()})
# quota di ordini veri (posizione che cambia) e di correzioni
W = WW["A"] * mm["A"][None, :, None]
f = np.where(np.abs(W).sum(2, keepdims=True) > 1.9, 1.9 / np.abs(W).sum(2, keepdims=True), 1.0)
print("  giorni in cui il tetto 1,9 taglia: notte", int((f[0][per] < 1).sum()), ", giorno", int((f[1][per] < 1).sum()), " di cui con notte oltre 1,5:", int((np.abs(W[0]).sum(1)[per] > 1.5).sum()))
print("  notti a debito", int(((np.maximum(W * f, 0)[0].sum(1) > 1)[per]).sum()), " di 479; quota massima di SPY", round(float((W * f)[0][per][:, 0].max()), 2))
prova("spese doppie", spese=2.0)
prova("spese triple", spese=3.0)
prova("nessuna spesa ne' debito", spese=0.0, debito=0.0, prestito=0.0)
prova("debito 8,25% (listino peggiore di 1,5 punti)", debito=0.0825)
prova("interessi dal giorno del regolamento", regolamento=True)
prova("ricavato dei corti... prestito zero", prestito=0.0)
prova("contanti fermi senza interessi (come il demo)", contanti=0.0)
prova("azioni intere anche comprate", intere_lunghe=True)
prova("azioni intere, conto da 30.000 $", intere_lunghe=True, capitale=30_000.0)
prova("ordini sotto 1 $ saltati", minimo=1.0)
prova("ordini sotto 25 $ saltati", minimo=25.0)
prova("ordini sotto 100 $ saltati", minimo=100.0)
prova("ordini sotto 100 $ saltati e azioni intere", minimo=100.0, intere_lunghe=True)
prova("tetto 1,5", tetto=1.5)
prova("senza moltiplicatore non si puo' qui: vedi sensibilita.py")
# margine: quanto manca
x, det = M.conto(D, WW["A"], mm["A"])
print("margine di A: posizioni massime di notte", round(det["notte_max"], 2), "volte il conto; momenti sotto il minimo al 25%:", int(det["margine25"]), ", al 30% (fondi quotati):", int(det["margine30"]))
nm = det["notte_max"]
print("  calo di tutte le posizioni in una notte che porterebbe sotto il minimo del 30% con", round(nm, 2), "volte:", f"{(1 - nm * 0.3) / (nm * 0.7) * 100:.0f}%", "; che azzera il conto:", f"{1 / nm * 100:.0f}%")
# margine iniziale 50%: quota massima alla chiusura
print("  momenti con posizioni di fine giornata oltre 2 volte il conto:", int((np.abs(W * f)[0].sum(1)[per] > 2).sum()))
# corti
s = g[g.obiettivo < 0]
print("corti di A: per fondo", s.groupby("fondo").obiettivo.agg(["min", "max", "count"]).round(0).to_dict("index"))
print("contributo dei corti e dei lunghi della 61 dentro A (punti l'anno, prima delle spese):")
rn, ri = M.rend(D)
for j, n in enumerate(M.ST[3:], 3):
    a_ = ((W * f)[0][:, j] * rn[:, j] + (W * f)[1][:, j] * ri[:, j])[per]
    print(f"   {n}: {a_.sum() / 479 * 252 * 100:+.2f}  quota media {(W * f)[1][per][:, j].mean():+.3f}  minima {(W * f)[1][per][:, j].min():+.3f}")
