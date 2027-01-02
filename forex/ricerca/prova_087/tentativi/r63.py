# chi compra i fondi lo fa dopo una salita? leva quando si apre
from forex.ricerca.prova_087 import ricette as r, segnali as s, flussi as fl
import pandas as pd
def nav(l): return pd.DataFrame({n:fl.fondo(n)["nav"].ffill().pct_change(fill_method=None).clip(-.3,.3) for n in l}).reindex(s.giorni_di_borsa()).mean(axis=1)
for nome,l in (("Europa",s.EUROPA),("America",s.AMERICA),("Cina",r.CINA)):
    z=s.tipico(l)["2008":"2020"]; v=nav(l); print(nome,"legame del flusso di 5 giorni col rendimento del fondo nei giorni prima:",{k:round(z.rolling(5).sum().corr(v.rolling(k).sum().shift(5)[z.index]),2) for k in (5,21,63)},"| col rendimento degli stessi 5 giorni",round(z.rolling(5).sum().corr(v.rolling(5).sum()[z.index]),2),"| persistenza",[round(z.autocorr(k),2) for k in (1,5,20)])
for n in (1,2,3): x=r.calcola(n); print(n,"leva quando apre",round(x["leva_massima_quando_apre"],3),"massima",round(x["leva_massima"],2))
