"""Copertura dei dati e conto dei segnali (nessun rendimento)."""
import sys
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_013.motore import segnali

def uno(c):
    m = dati.minuti(c); s = segnali(m)
    righe = []
    for a, g in s.groupby(s.index.year):
        righe.append(dict(coppia=c, anno=a, minuti=int((m.index.year == a).sum()), giorni=len(g), candele_valide=int(g.corpo.notna().sum()),
                          A=int(g.A.sum()), B=int(g.B.sum()), C=int(g.C.sum()), con_entrata_A=int((g.A & g.t_in.notna()).sum())))
    return righe, str(m.index.max())

if __name__ == "__main__":
    with ProcessPoolExecutor(2) as p: out = list(p.map(uno, TUTTE))
    d = pd.DataFrame([r for o in out for r in o[0]]); d.to_csv("forex/ricerca/prova_013/copertura.csv", index=False)
    print("ultimo minuto:", max(o[1] for o in out), "coppie:", d.coppia.nunique())
    g = d[d.coppia.isin(PRINCIPALI + INCROCI)].groupby("anno")[["A", "B", "C"]].sum()
    print("segnali 28 per anno (A,B,C), media:", g.mean().round().to_dict())
    print("candele valide / giorni per anno:", (d.groupby("anno").candele_valide.sum() / d.groupby("anno").giorni.sum()).round(3).to_dict())
    print("minimo candele valide per coppia-anno:", d.nsmallest(6, "candele_valide")[["coppia", "anno", "candele_valide"]].values.tolist())
    t = pd.read_csv("forex/ricerca/differenze.csv"); x = t[t.ora.isin([11, 12, 13]) & (t.giorno < 5)]
    n = x.groupby(["coppia", "anno"]).size(); print("tabella differenze: coppie", t.coppia.nunique(), "celle 11-13 NY per coppia-anno min", n.min(), "anni", x.anno.nunique())
    print("segnali senza entrata (A):", int((d.A - d.con_entrata_A).sum()))
