"""Passo 7: le operazioni di A piu' estreme (guadagni e perdite) controllate sulle serie di casa: salti, buchi, prezzo grezzo contro corretto. Scrive un file, non cambia niente."""
import numpy as np, pandas as pd
from comune import *
import motore as Mo

M = Mo.Mercato()
t = pd.read_csv(P / "tratte_A.csv", parse_dates=["segnale", "entrata", "uscita"])
sel = pd.concat([t.nsmallest(8, "netto"), t.nlargest(5, "netto")])
righe = []
for x in sel.itertuples():
    i = M.cols.index(x.col)
    a, b = M.giorni.get_loc(x.entrata) - 1, M.giorni.get_loc(x.uscita) if pd.notna(x.uscita) else len(M.giorni) - 1
    c, g = M.c[a:b + 1, i], M.grezzo[a:b + 1, i]
    r, rg = c[1:] / c[:-1] - 1, g[1:] / g[:-1] - 1
    j = int(np.argmax(np.abs(r)))
    righe.append(f"{x.simbolo} entrata {x.entrata.date()} uscita {x.uscita.date() if pd.notna(x.uscita) else 'aperta'} netto {x.netto:+.2f} pagato {x.pagato:.2f} grezzo fine {g[-1]:.2f} "
                 f"giorni senza barra {int((~M.barra[a:b + 1, i]).sum())} | giorno piu' grande {M.giorni[a + 1 + j].date()} corretto {r[j]:+.2f} grezzo {rg[j]:+.2f} | giorni con corretto e grezzo diversi di oltre 20 punti {int((np.abs(r - rg) > 0.2).sum())}")
(T / "estremi.txt").write_text("\n".join(righe))
n = t[t.uscita.notna()].sort_values("netto")
print("somma netti peggiori 5 e migliori 5:", round(float(n.netto.head(5).sum()), 2), round(float(n.netto.tail(5).sum()), 2), "| sotto -50%:", int((n.netto < -0.5).sum()), "sopra +50%:", int((n.netto > 0.5).sum()))
o = pd.read_csv(P / "minuti_controllo.csv")
print("aperture con primo minuto lontano oltre 1% dal pagato:", o[o.apertura_sotto & (abs(o.primo_apertura / o.pagato - 1) > 0.01)][["simbolo", "entrata", "pagato", "primo_apertura"]].values.tolist())
