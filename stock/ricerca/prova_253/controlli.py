"""Controllo dei dati delle entranti: rendimenti estremi nella finestra, asta lontana dalla barra, chiusure mancanti, salti di un giorno. Uso: python3 -m stock.ricerca.prova_253.controlli"""
import warnings
import numpy as np, pandas as pd
from stock.ricerca.prova_253.finestre import sedute_spy
from stock.ricerca.prova_253.prova import carica_anno, prezzi
from stock.ricerca.prova_253.scarica import DATI, QUI, date

warnings.simplefilter("ignore")
G, T = date(), sedute_spy(); R = []
S = pd.read_parquet(DATI / "frazionamenti.parquet"); S["g"] = pd.to_datetime(S.g)
for anno in range(2017, 2025):
    D = carica_anno(anno, G, T); P = prezzi(D, "classifica+2"); f = D["f"]
    for s in f.sim[(f.stato == "entrante") & (f.dol20 >= 1e6)]:
        if not P["ok"][s]: R.append(dict(anno=anno, sim=s, senza_prezzo=True)); continue
        e, r = P["giorno"], D["r"]
        dal = D["C"].loc[e:r, s]
        d1 = dal.ffill().pct_change().abs().max()
        oe, cr = D["O"].at[e, s], D["C"].at[r, s]
        R.append(dict(anno=anno, sim=s, senza_prezzo=False, rend=P["p_r"][s] / P["p_e"][s] - 1, salto=d1, mancanti=int(dal.isna().sum()), uscita_assente=bool(pd.isna(cr)),
                      asta_e_lontana=abs(P["p_e"][s] / oe - 1) if oe > 0 else np.nan, asta_u_lontana=abs(P["p_r"][s] / cr - 1) if cr > 0 else np.nan,
                      grezzo=float(P["g_e"][s]), frazionato=int(((S.sim == s) & (S.g > e) & (S.g <= r)).sum())))
d = pd.DataFrame(R); d.to_csv(QUI / "controlli.csv", index=False)
print("entranti", len(d), "senza prezzo d'entrata", int(d.senza_prezzo.sum()), "senza barra all'uscita", int(d.uscita_assente.sum()), "con frazionamento nella finestra", int((d.frazionato > 0).sum()))
print("asta lontana dalla barra oltre 10%: entrata", int((d.asta_e_lontana > 0.1).sum()), "uscita", int((d.asta_u_lontana > 0.1).sum()))
print("salto di un giorno oltre 60%:", int((d.salto > 0.6).sum()))
print(d[(d.salto > 0.8) | (d.asta_e_lontana > 0.2) | (d.asta_u_lontana > 0.2)][["anno", "sim", "rend", "salto", "asta_e_lontana", "asta_u_lontana", "grezzo"]].round(3).head(14).to_string(index=False))
