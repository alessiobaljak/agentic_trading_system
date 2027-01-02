# la terza gamba senza scegliere i gruppi: tutti i fondi non europei sulle valute delle materie prime, pesi imparati
from r56 import *
base_={"A":"EUR-USD EUR-X","B":"EUR-USD"}
altri=[g for g in G if g not in ("A","B")]
for al in (1e5,3e5,1e6): gira(f"tutti gli altri su X-USD, freno {al:.0e}",al=al,gruppi={**base_,**{g:"X-USD" for g in altri}})
az=["C","casa","JPeu","mondo","EM","HK","AUS","CAN","JP","EAFE","Asia","Lat"]
for al in (1e5,3e5,1e6): gira(f"tutti gli azionari su X-USD, freno {al:.0e}",al=al,gruppi={**base_,**{g:"X-USD" for g in az}})
gira("A B soltanto",gruppi=base_)
# solo la terza gamba da sola
def sola(nome,gr,al=1e5):
    ix,X,Y,prime=prepara(gruppi=gr); cp=["AUDUSD","NZDUSD","CADUSD"]; Yn={c:(Y[c].rolling(21).sum().shift(-20)/21**.5).to_numpy() for c in cp}; x=pd.Series(0.0,index=ix)
    for a in range(2011,2021):
        tr=np.asarray(ix<pd.Timestamp(f"{a}-01-01")-pd.Timedelta(days=38)); te=np.asarray(ix.year==a); A=np.vstack([X[c][tr] for c in cp]); B_=np.concatenate([Yn[c][tr] for c in cp]); w=np.linalg.solve(A.T@A+al*np.eye(A.shape[1]),A.T@B_); s_=(A@w).std()
        for c in cp: x[te]+=(X[c][te]@w/s_)*Y[c].to_numpy()[te]
    x=x["2011":]; print(f"{nome:44s} 11-15 {sh(x,'2011','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} |"," ".join(f"{v:4.1f}" for v in anni(x)))
sola("terza gamba: Cina",{"C":"X-USD"}); sola("terza gamba: Cina JPeu",{"C":"X-USD","JPeu":"X-USD"}); sola("terza gamba: Cina casa JPeu mondo",{"C":"X-USD","casa":"X-USD","JPeu":"X-USD","mondo":"X-USD"}); sola("terza gamba: azionari tutti",{g:"X-USD" for g in az}); sola("terza gamba: azionari senza Cina",{g:"X-USD" for g in az if g!="C"}); sola("terza gamba: tutti",{g:"X-USD" for g in altri},3e5)
