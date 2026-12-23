from base import *
import os
dec=dec56(); fin=pd.read_csv(Q+'dz4.csv',index_col=0,parse_dates=True).iloc[:,0]
def v(g): 
    e=pd.read_csv(Q+f'vint/{g.date()}.csv',index_col=0,parse_dates=True).iloc[:,0].astype(float).dropna(); return e.asfreq('D').interpolate()
def costr(ev,ini=dec[0]):
    p=pd.Series(np.nan,index=cal)
    for g,w in ev.items():
        i=cal.get_loc(g)+1
        if i<len(cal): p.iloc[i]=w
    return p.ffill().fillna(0.)
def st(n,p):
    x=serie_chiusura(p,1e-4)[p.index>=dec[0]]; m=mis(x,C,r); print('%-62s fuori %.2f annuo %.2f%% dd %.1f%% Sh %.3f (SPY stessi giorni %.3f) t %.2f 2020 %.1f 2022 %.1f'%(n,1-p[p.index>=dec[0]].mean(),m['annuo']*100,m['dd']*100,m['sh'],m['sh_spy'],m['t_tetto'],m['anni'][2020]*100,m['anni'][2022]*100)); return x
A=pd.read_csv(Q+'vero56.csv',index_col=0,parse_dates=True); a=A.dz_vero.astype(float)
b=st('prova (indice di oggi, dato di giovedi)',costr({d:0. if fin[d]>1 else 1. for d in dec}))
x1=st('indice pubblicato quel venerdi, ultimo dato noto',costr({d:0. if a[d]>1 else 1. for d in dec}))
# come il demo: aspetta il dato del giovedi
ev={};rit=[]
for d in dec:
    c=d-pd.Timedelta(days=1); i=cal.get_loc(d)
    for j in range(0,40):
        if i+j>=len(cal): break
        g=cal[i+j]
        if not os.path.exists(Q+f'vint/{g.date()}.csv'): 
            if j>8: break
            continue
        e=v(g)
        if e.index[-1]>=c: ev[g]=0. if dz(e,c)>1 else 1.; rit.append((g-d).days); break
print('decisioni prese',len(ev),'ritardi',pd.Series(rit).value_counts().sort_index().to_dict())
x2=st('come il demo: aspetta il dato di giovedi, valori di allora',costr(ev))
# un giorno di sicurezza: ordine alla chiusura del giorno di borsa dopo
x3=st('valori di allora, ordine un giorno di borsa dopo',costr({cal[min(cal.get_loc(d)+1,len(cal)-1)]:0. if a[d]>1 else 1. for d in dec}))
d_=(x1-b); print('differenza totale log %.3f'%(np.log1p(x1).sum()-np.log1p(b).sum())); w=d_.groupby(pd.Grouper(freq='W-FRI')).sum(); print('settimane che pesano:',w.reindex(w.abs().nlargest(8).index).round(3).to_dict())
xs=x1.copy(); 
for lab,(i,f) in {'senza la settimana 9-13 marzo 2020':('2020-03-07','2020-03-13')}.items():
    k=~((b.index>=i)&(b.index<=f)); m1=mis(x1[k],C,r);m0=mis(b[k],C,r); print(lab,'prova %.3f allora %.3f SPY %.3f'%(m0['sh'],m1['sh'],m0['sh_spy']))
# uscite dovute a valori strani
print('uscite nella prova dovute a valori poi/prima diversi:'); print(A[(a>1)!=(fin.reindex(A.index)>1)].shape[0],'su',int((fin>1).sum()),'uscite')
q=(a>1); print('valori 10.92 nella serie di oggi 2016-24:',int((epu['2016':]==10.92).sum()),'sopra 700:',epu['2016':][epu['2016':]>700].to_dict())
