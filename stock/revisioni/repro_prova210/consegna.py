"""Revisione della prova 210: a che seduta dopo la scadenza arrivano i risultati finali (data del modulo) e, dove scritta, la consegna."""
import glob, pandas as pd, rifai as R
D = "/home/user/agentic_trading_system/stock/ricerca/dati/p210_revisione/sec/"; C = {"MCD06": "2006-10-12", "GE15": "2015-11-23", "CMI24": "2024-03-20"}
for n, o in R.OFF.items():
    s = pd.Timestamp(o[3][-1][1]); d = [pd.Timestamp(f.split(n + "_")[1][:10]) for f in glob.glob(D + n + "_*SCTO-IA*")]; d = min([x for x in d if x == max(d)])
    k = lambda g: int(((R.CAL > s) & (R.CAL <= g)).sum()); p = R.prepara(n); print(f"{n}: risultati finali {d.date()} (seduta {k(d)})" + (f", consegna {C[n]} (seduta {k(pd.Timestamp(C[n]))})" if n in C else ""), end="; ")
