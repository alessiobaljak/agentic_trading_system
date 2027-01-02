# risposta cumulata della valuta a un flusso di un giorno (punti base per una deviazione tipica), fino a 400 giorni
from lib import *
from r2 import z
from forex.ricerca.prova_087 import segnali as s
F,P=b.dollari_e_patrimonio(); f,p=s.per_valuta(); r,_=R(); rb,pb=RB()
def risposta(sig,rr,dem):
    k=b.noti(sig,rr.index); y=rr[sig.columns]; v=y.rolling(120,min_periods=60).std().bfill()
    if dem: y=y.sub(y.mean(axis=1),axis=0); k=k.sub(k.mean(axis=1),axis=0)
    y=y/v; k=k.fillna(0).to_numpy(); y=y.fillna(0).to_numpy(); n=len(y); m=[]; 
    for l in range(0,400): a=(k[:n-l]*y[l:]); m.append((a.sum()/max((k[:n-l]**2).sum(),1e-9)))
    c=np.cumsum(m); return [round(100*c[i],1) for i in (0,1,4,9,20,41,62,93,125,187,249,311,399)]
if __name__=="__main__":
    Z=(s.rapporto(f,p,1)/s.rapporto(f,p,1).rolling(500,min_periods=120).std()).clip(-4,4)
    print("giorni 1 2 5 10 21 42 63 94 126 188 250 312 400 | cento = una oscillazione giornaliera tipica")
    for nome,cols in (("G9",G9),("V16",V16),("EMG",["MXN","ZAR","PLN","TRY"])):
        for dem in (True,False):
            for a,e,rr in (("2003","2009",rb),("2010","2015",rb),("2016","2020",r)): print(nome,"XS" if dem else "TS",a,e,risposta(Z[[c for c in cols if c in Z]],rr.loc[a:e],dem))
    for c in G9+["MXN","ZAR","PLN","TRY","SGD"]: print(c,risposta(Z[[c]],rb.loc["2003":"2015"],False),"|",risposta(Z[[c]],r.loc["2016":"2020"],False))
