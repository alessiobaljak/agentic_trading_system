"""Passo 4: solo conteggi di ordini e operazioni per anno (nessun rendimento stampato), dieci casi da leggere a mano (diversi da quelli delle regole)."""
import numpy as np, pandas as pd
from comune import *
import motore as Mo

M = Mo.Mercato()
usi = {k: Mo.conto(M, z) for k, z in Mo.VERSIONI.items()}
for k, o in usi.items():
    t = o["tratte"].drop(columns=["netto", "valore_costo"])
    t.to_csv(P / f"tratte_{k}.csv", index=False)
    per = t.entrata.dt.year.value_counts().sort_index()
    print(k, "operazioni", o["operazioni"], "per anno", {int(a): int(v) for a, v in per.items()}, "ordini", o["ordini"], o["salti"], "forzate", int(t.forzata.sum()), "aperte", o["aperte"])
    g = t.groupby("entrata").size()
    print("  massimo in un giorno", int(g.max()), "prezzo grezzo sopra 1000", int((t.pagato > 1000).sum()), "sedute tenute in media %.1f" %
          np.mean([M.giorni.get_loc(u) - M.giorni.get_loc(e) for e, u in zip(t.entrata, t.uscita) if pd.notna(u)]))
gia = {"WATT", "RAD", "VHC", "TWST", "PRMW", "DXCM", "URGN", "CYRX", "EXTN", "AMR", "MRTX", "CFLT"}
t = usi["A"]["tratte"]
dieci = t[~t.simbolo.isin(gia)].sample(10, random_state=363).sort_values("segnale")
righe = []
for x in dieci.itertuples():
    i = M.cols.index(x.col)
    k = M.giorni.get_loc(x.segnale)
    r = lambda a: [round(float(v), 2) for v in a]
    righe.append(f"{x.simbolo} ({x.col}) segnale {x.segnale.date()} chiusure grezze da -6 a t {r(M.grezzo[max(0, k-6):k+1, i])} | t+1 limite {x.limite:.2f} apertura {x.apertura:.2f} minimo {x.minimo:.2f} pagato {x.pagato:.2f} chiusura {M.grezzo[k+1, i]:.2f} "
                 f"| corrette {r(M.c[max(0, k-2):k+2, i])} crsi {M.crsi[k, i]:.1f} | uscita {x.uscita.date() if pd.notna(x.uscita) else 'aperta'}")
(T / "dieci_ricercatore.txt").write_text("\n".join(righe))
