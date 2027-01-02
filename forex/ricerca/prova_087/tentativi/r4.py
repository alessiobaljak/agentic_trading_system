# a che ora del giorno rende il segnale dei flussi (2013-2020, prezzi a un minuto)
from lib import *
from r2 import z, coppia
from forex.ricerca.prova_087 import segnali as s
f,p=s.per_valuta(); g,P=PO()
rh={h:pd.DataFrame({v:(P[v][h+1]/P[v][h]-1 if h<23 else P[v][0].shift(-1)/P[v][23]-1) for v in P}) for h in range(24)}
def profilo(nome,w):
    w=w.reindex(g).fillna(0); m=[]; 
    for h in [*range(8,24),*range(0,8)]:
        ww=w if h>=8 else w.shift(1); x=(ww*rh[h][w.columns]).sum(axis=1); m.append((h,sh(x,"2013","2015"),sh(x,"2016","2018"),sh(x,"2019","2020"),x["2016":].mean()*1e4))
    print(nome); t=pd.DataFrame(m,columns="ora 13-15 16-18 19-20 pb16-20".split()).set_index("ora").T; print(t.round(2).to_string())
for h in (1,5,21):
    sg=z(s.rapporto(f,p,h)); profilo(f"XS V16 h{h}",xs(b.noti(sg[[c for c in V16 if c in sg]],g))); q=b.noti(sg[[c for c in G9 if c in sg]],g).clip(-2,2); profilo(f"TS G9 h{h}",q/9)
y=z(coppia(["TLT","IEF","SHY","AGG"],[],1)); profilo("titoli h1",b.noti(pd.DataFrame({v:y for v in G9}),g).clip(-2,2)/9)
uk=lambda x:["uk_"+y for y in x]
y=-z(coppia(uk(["251900","253743","251882"]),uk(["251903","251904","251891","251892"]),21)); profilo("europei euro h21",b.noti(y.to_frame("EUR"),g).clip(-2,2))
