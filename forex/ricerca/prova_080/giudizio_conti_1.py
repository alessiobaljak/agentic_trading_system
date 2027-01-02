import os, sys, json, pickle
os.environ["FOREX_GIUDIZIO"] = "80"
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame, spese
from forex.ricerca.prova_080 import ricette as R

Q = R.QUI; S = "forex/ricerca/dati/p080/"; PRIMA = S + "prima/"
leggi = lambda f, **k: pd.read_csv(f, **k)
serie = {n: leggi(Q / f"serie_ricetta_{n}.csv", index_col=0, parse_dates=True).netto for n in (1, 2, 3)}
det = {n: leggi(Q / f"dettaglio_ricetta_{n}.csv.gz", index_col=0, parse_dates=True) for n in (1, 2, 3)}
ops = {n: leggi(Q / f"operazioni_ricetta_{n}.csv.gz", parse_dates=["giorno"]) for n in (1, 2, 3)}
print("== identita 2016-2020")
for n in (1, 2, 3):
    for nome, nuovo, col in (("serie", serie[n], "serie_ricetta_%d.csv"), ("dettaglio", det[n], "dettaglio_ricetta_%d.csv.gz"), ("operazioni", ops[n], "operazioni_ricetta_%d.csv.gz")):
        v = leggi(PRIMA + col % n, **({"parse_dates": ["giorno"]} if nome == "operazioni" else {"index_col": 0, "parse_dates": True}))
        if nome == "serie": v = v.netto
        a = nuovo[nuovo.giorno <= "2020-12-31"].reset_index(drop=True) if nome == "operazioni" else nuovo[:"2020-12-31"]
        uguale = a.shape == v.shape and a.equals(v)
        extra = ""
        if not uguale:
            if nome == "operazioni":
                m = a.merge(v, how="outer", indicator=True); d = m[m._merge != "both"]; extra = f"righe diverse {len(d)} giorni {sorted({str(x.date()) for x in d.giorno})[:6]} righe nuove {len(a)} vecchie {len(v)}"
            else:
                c = (a.to_frame() if nome == "serie" else a); w = (v.to_frame() if nome == "serie" else v); diff = (c - w).abs(); gg = diff[(diff > 1e-12).any(axis=1)]
                extra = f"giorni diversi {len(gg)} {[str(x.date()) for x in gg.index[:6]]} massimo {diff.max().max():.2e}"
        print(n, nome, "identico" if uguale else extra)

sh = [esame.sharpe(serie[n]) for n in (1, 2, 3)]
print("== esami"); es, gi = {}, {}
for n in (1, 2, 3):
    es[n] = esame.esame(serie[n], sh); gi[n] = esame.giudizio(serie[n])
    e, g = es[n], gi[n]
    print(n, "ESAME:", e["scritta"], e["motivi"]); print(n, f"  sharpe {e['sharpe']:.2f} t {e['t_robusto']:.2f} p {e['probabilita']:.3f} efficaci {e['giorni_efficaci']} rend {e['rendimento_annuo']:.1%} discesa {e['discesa_max']:.1%} mesi {e['mesi_in_guadagno']:.1f}")
    print(n, "GIUDIZIO:", g["passa"], g["motivi"], f"p {g['probabilita']:.3f} sharpe {g['sharpe']:.2f} t {g['t_robusto']:.2f} rend {g['rendimento_annuo']:.1%}")

dati = R.leggi(R.ORE, [R.SEGNALE[0], R.SEGNALE[1]]); g, E, T, Z, CH = dati
g0 = g.where(g >= "2016-01-01", pd.Timestamp("2016-01-04")); NC, NV = (np.stack([spese.notte(c, g0, s) for c in R.COPPIE], 1) for s in (1, -1)); gg = g[g.year >= 2016]; sel = g.year >= 2016
fuori = {}
for n in (1, 2, 3):
    s1, op1, pend, W, perc = R.calcola(R.RICETTE[n], dati=dati)
    s2, op2, *_ = R.calcola(R.RICETTE[n], dati=dati, mult=2.0)
    ug = np.allclose(s1.netto.to_numpy(), serie[n].to_numpy(), rtol=0, atol=1e-12)
    print(n, "ricalcolo identico al lancio:", ug)
    inc = pd.Series(np.where(W > 0, W * np.maximum(NC[sel], 0), np.where(W < 0, -W * np.maximum(NV[sel], 0), 0)).sum(1), index=gg)
    pag = pd.Series(np.where(W > 0, W * np.minimum(NC[sel], 0), np.where(W < 0, -W * np.minimum(NV[sel], 0), 0)).sum(1), index=gg)
    fuori[n] = dict(s2=s2.netto, perc=pd.DataFrame(perc, index=gg, columns=R.COPPIE), W=pd.DataFrame(W, index=gg, columns=R.COPPIE), inc=inc, pag=pag, pend=pend)
pickle.dump(dict(serie=serie, det=det, ops=ops, es=es, gi=gi, sh=sh, fuori=fuori, g=g, E={m: E[m] for m in E}, T={m: T[m] for m in T}), open(S + "stato.pkl", "wb"))
