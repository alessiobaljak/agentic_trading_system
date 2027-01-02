"""Prova 081, tredicesimo giro: misti fra valute (contro i fondi, ritorno alla media, valore, dati economici), pesi uguali, lentezze diverse, con e senza i giorni di fine mese."""
import numpy as np, pandas as pd
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella, quote, z, sh, prova
p = prezzi(11); g7 = [c for c in G10 if c not in ("SEK", "NOK")]
def zt(n, k): return sg.fondi_giorno(n, lambda t: -(t - t.rolling(k, min_periods=26).mean()) / t.rolling(k, min_periods=26).std())[g7]
M = {"gestori": zt("gestori", 26), "gestori52": zt("gestori", 52), "veloci": zt("veloci", 26), "veloci52": zt("veloci", 52), "media60": -(p - p.rolling(60).mean())[G10] / lab.vol()[G10], "media130": -(p - p.rolling(130).mean())[G10] / lab.vol()[G10],
     "valore3": -sg.valore(3)[G10], "valore5": -sg.valore(5)[G10], "sorprese63": sg.indice_sorprese(63)[g7], "dueanni21": (sg.due_anni() - sg.due_anni().shift(21))[["AUD", "EUR", "GBP", "JPY", "SEK"]], "dueanni10": (sg.due_anni() - sg.due_anni().shift(10))[["AUD", "EUR", "GBP", "JPY", "SEK"]],
     "borsa_rev": -(sg.borse() - sg.borse().shift(63))[[c for c in G10 if c in sg.borse()]], "interessi": sg.interessi()[G10]}
Z = {k: z(v).clip(-2.5, 2.5) for k, v in M.items()}
def misto(nomi, col=G10, pesi=None): return sum((Z[n].reindex(columns=col).fillna(0.0) * (pesi[n] if pesi else 1)) for n in nomi)
R = []; lordi = {}
for k in Z: lordi[k] = prova(quote(misto([k]), lisciato=3, neutro=False, col=None))
C = pd.DataFrame(lordi); print("legami"); print(C.corr().round(1).to_string()); print("sharpe netti", {k: round(sh(C[k]), 2) for k in C})
for n, l in (("fondi", ["gestori", "veloci"]), ("fondi4", ["gestori", "gestori52", "veloci", "veloci52"]), ("ritorno", ["media60", "media130"]), ("ritorno+valore", ["media60", "media130", "valore3"]), ("fondi+ritorno", ["gestori", "veloci", "media60", "media130"]), ("fondi+ritorno+valore", ["gestori", "veloci", "media130", "valore3"]), ("tutti buoni", ["gestori", "veloci", "media60", "media130", "valore3", "sorprese63", "dueanni10"])):
    for liscio in (0, 3, 8): 
        for c, cn in ((G10, "g10"), (g7, "g7")): R.append(riga(f"{n} liscio{liscio} {cn}", quote(misto(l, c), lisciato=liscio)))
print(tabella(R))
