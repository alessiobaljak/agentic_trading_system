# incroci d'orario: a che ora rende il flusso transatlantico sull'euro (finestre corte e lunghe)
from lab import *
from r18 import x,G,paniere
g,Pz=PO(); e=Pz["EUR"]
rh={h:(e[h+1]/e[h]-1 if h<23 else e[0].shift(-1)/e[23]-1) for h in range(24)}
for nome,s_ in (("corte 5-10",MH(G,(5,10))),("lunghe 42-126",MH(G,(42,63,126)))):
    k=b.noti(s_.dropna(),g).clip(-2,2); m=[]
    for h in [*range(8,24),*range(0,8)]:
        y=(k if h>=8 else k.shift(1))*rh[h]; m.append((h,sh(y,"2013","2015"),sh(y,"2016","2018"),sh(y,"2019","2020"),y["2016":].mean()*1e4))
    print(nome); print(pd.DataFrame(m,columns="ora 13-15 16-18 19-20 pb".split()).set_index("ora").T.round(2).to_string())
# correlazione fra flussi futuri e presenti: quanto sono prevedibili i flussi
A_=A.dropna(); print("persistenza A", [round(A_.autocorr(k),3) for k in (1,2,3,5,10,20)]); 
d=b.noti(x.dropna(),A.index).clip(-2,2); print("legame segnale noto / flusso A dello stesso giorno",round(d.corr(A),3)," e dei 5 giorni dopo",round(d.corr(A.rolling(5).sum().shift(-5)),3))
y=rb["EUR"]; yy=y.reindex(A.index); print("legame A del giorno con EUR dello stesso giorno (BCE d-1->d, d->d+1, d-2->d-1)",[round(A.corr(yy.shift(k)),3) for k in (1,0,2,3,-1)])
