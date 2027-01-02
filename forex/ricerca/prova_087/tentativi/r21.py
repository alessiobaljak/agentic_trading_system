# ricerca larga: gruppi di fondi x valute, segno costante in quattro pezzi; confronto con segnali spostati nel tempo
from lab import *
import itertools
uk=lambda l:["uk_"+k for k in l.split()]
GR={"EWA":["EWA"],"AUS eu":uk("251851"),"EPP":["EPP"],"EWC":["EWC"],"EWJ SCJ":["EWJ","SCJ"],"JP eu":uk("251866 251867 253742"),"HEWJ":["HEWJ"],"EWU":["EWU"],"UK eu":uk("253716 253739"),"EWL":["EWL"],"EWD":["EWD"],"EWW":["EWW"],"EZA":["EZA"],"EPOL":["EPOL"],"TUR":["TUR"],"EWS":["EWS"],"EWH":["EWH"],"EWY EWT":["EWY","EWT"],"Cina":["FXI","MCHI","GXC"],"EM":["EEM","IEMG","SPEM"],"EM eu":uk("251857 251858"),"Brasile":["EWZ","ILF"],"India ecc":["INDA","EIDO","THD","EWM"],"EFA":["EFA","IEFA","SPDW","CWI","ACWX","SCZ"],"HEFA":["HEFA","HAWX","HSCZ"],"TLT":["TLT","IEF"],"SHY":["SHY"],"AGG TIP LQD":["AGG","TIP","LQD"],"HYG":["HYG"],"EMB":["EMB","LEMB"],"IGOV":["IGOV","BWX","ISHG"],"oro":["GLD","IAU"],"SLV GSG":["SLV","GSG"],"IVV":["IVV","IWM"],"A":EU,"B":USA,"Mondo eu":uk("251881 251882"),"EUO-ULE":["EUO"],"YCS":["YCS"],"Europa eu":uk("251860 251861 251863 253712 253729")}
T={v:[(v,1)] for v in V16}; T.update({"EURJPY":[("EUR",1),("JPY",-1)],"AUDJPY":[("AUD",1),("JPY",-1)],"AUDCAD":[("AUD",1),("CAD",-1)],"AUDNZD":[("AUD",1),("NZD",-1)],"EURGBP":[("EUR",1),("GBP",-1)],"EURCHF":[("EUR",1),("CHF",-1)],"NOKSEK":[("NOK",1),("SEK",-1)],"EURAUD":[("EUR",1),("AUD",-1)],"GBPJPY":[("GBP",1),("JPY",-1)],"CHFJPY":[("CHF",1),("JPY",-1)],"rischio":[("AUD",.5),("NZD",.5),("JPY",-.5),("CHF",-.5)],"dollaro":[(v,1/9) for v in G9]})
rr=pd.concat([rb.loc["2008":"2015"],r.loc["2016":"2020"]]); Y=pd.DataFrame({t:sum(w*rr[c] for c,w in l) for t,l in T.items()}); Y=(Y/Y.rolling(120,min_periods=40).std().shift(2).bfill()).replace([np.inf,-np.inf],0).fillna(0)
pz=[("2008","2012"),("2013","2015"),("2016","2018"),("2019","2020")]
SG={}
for g_,l in GR.items():
    s_=std(ZF[[c for c in l if c in ZF]].mean(axis=1))
    for nh,hh in (("corto",(3,5,10)),("medio",(21,42,63)),("lungo",(90,126,250))): SG[g_,nh]=b.noti(MH(s_,hh).dropna(),rr.index).clip(-2,2)
SG=pd.DataFrame(SG).fillna(0)
def tabella(SG,Y):
    o=[]
    for a,e in pz:
        s_,y=SG.loc[a:e].to_numpy(),Y.loc[a:e].to_numpy(); n=len(y); m=s_.T@y/n; q=(s_**2).T@(y**2)/n; o.append(m/np.sqrt(np.maximum(q-m*m,1e-12))*260**.5)
    return np.array(o)
def minimo(t): s=np.sign(np.nansum(t,axis=0)); return np.where(np.abs(t).min(axis=0)>1e-6,(t*s).min(axis=0),0),s
if __name__=="__main__":
    t=tabella(SG,Y); m,s=minimo(t); d=pd.DataFrame(m,index=[" ".join(c) for c in SG.columns],columns=Y.columns).stack(); se=pd.DataFrame(s,index=d.unstack().index,columns=Y.columns).stack()
    top=d.sort_values(ascending=False).head(45); ix={k:i for i,k in enumerate(pd.DataFrame(m,index=[" ".join(c) for c in SG.columns],columns=Y.columns).stack().index)}
    tt=t.reshape(4,-1); print("casi",len(d),"| con minimo >0.3:",(d>.3).sum(),">0.5:",(d>.5).sum())
    for k,v in top.items(): print(f"{k[0]:22s} {k[1]:8s} segno {int(se[k]):+d} min {v:.2f} |"," ".join(f"{x:5.2f}" for x in tt[:,ix[k]]))
    rng=np.random.default_rng(87); c3,c5,mx=[],[],[]
    for _ in range(200):
        z=np.roll(SG.to_numpy(),rng.integers(260,len(SG)-260),axis=0); mm,_s=minimo(tabella(pd.DataFrame(z,index=SG.index),Y)); c3.append((mm>.3).sum()); c5.append((mm>.5).sum()); mx.append(mm.max())
    print("mescolati: minimo>0.3 in media",np.mean(c3),"95%",np.percentile(c3,95),"| >0.5",np.mean(c5),np.percentile(c5,95),"| massimo",np.mean(mx),np.percentile(mx,95))
