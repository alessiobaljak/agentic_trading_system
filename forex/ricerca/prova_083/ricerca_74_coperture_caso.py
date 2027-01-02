"""Ricerca 74: coperture di fine mese: la borsa giornaliera e' allineata al giorno giusto? e quanto farebbe lo stesso motivo con i mesi scambiati a caso."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame
from forex.ricerca.prova_083 import ricette as rc
from forex.ricerca.prova_083.ricerca_49_vicine import dati
u = np.log(ar.indici().USD.dropna()); m = ar.altri_minuti("SPXUSD"); t = m.index.tz_localize("UTC").tz_convert(rc.NY).tz_localize(None); k = (t.hour * 60 + t.minute >= 570) & (t.hour < 16); c = np.log(m.c[k].groupby(t[k].normalize()).last()); a, b = u.diff(), c.diff()
print("borsa giornaliera contro i minuti, legame per ritardo:", {r: round(a.corr(b.shift(r).reindex(a.index)), 3) for r in (-1, 0, 1)}); print("giorni", u["2016":].groupby(u["2016":].index.year).size().to_dict())
C = {**rc.BASE, "fed": 0.0, "sorprese": 0.0, "fuori": 0.0, "coperture": 1.5, "coppie": rc.EUROPA, "paniere": rc.EUROPA}; D = dati(9, C["coppie"]); vera = rc.coperture; g = rc.lavorativi(); S = vera(g, C["finestra"], C["unita"]); blocchi = (S != 0).to_numpy(); vero = esame.sharpe(rc.conto(C, D)); rng = np.random.default_rng(83); ini = [i for i in range(1, len(g)) if blocchi[i] and not blocchi[i - 1]]; val = np.array([S.iloc[i] for i in ini]); fin = []
for _ in range(200):
    v = rng.permutation(val); x = np.zeros(len(g)); 
    for i, q in zip(ini, v): x[i:i + 3] = q
    rc.coperture = lambda *z: pd.Series(x, g); fin.append(esame.sharpe(rc.conto(C, D)))
rc.coperture = vera; fin = np.array(fin); print(f"solo coperture: Sharpe vero {vero:.2f}; mesi scambiati media {fin.mean():.2f}, deviazione {fin.std():.2f}, 95 su cento sotto {np.quantile(fin, .95):.2f}, massimo {fin.max():.2f}, sopra il vero {(fin >= vero).mean():.3f}; mesi {len(ini)}, borsa in su {(val > 0).mean():.2f}")
rc.coperture = lambda g_, f, un: (vera(g_, f, un) != 0) * 1.0; print("sempre comprare le valute a fine mese, senza guardare la borsa:", round(esame.sharpe(rc.conto(C, D)), 2)); rc.coperture = vera
