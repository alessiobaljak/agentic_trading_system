from base import *
import json
sav={20:pd.read_csv(R+'prova_020/risultati/serie_nette.csv.gz',index_col=0,parse_dates=True)['CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo'],
 50:leggi(R+'prova_050/risultati/serie_nette.csv.gz')['B3_VIX9D_sopra_VIX_fuori'],56:leggi(R+'prova_056/risultati/rendimenti_giornalieri.csv')['4'],96:leggi(R+'prova_096/risultati/rendimenti_giornalieri.csv')['V4']}
p20=pos20(cal); f,s=finestre20(cal); print('20: finestre',len(f),'saltate',[str(cal[i].date()) for i in s],'giorni',int(p20.sum()))
x20=serie_chiusura(p20,0.0002)
p50=pos50(); x50=serie_chiusura(p50,0.00015)
dec=dec56(); sg={d:dz(epu,d-pd.Timedelta(days=1)) for d in dec}; pd.Series(sg).to_csv(Q+'dz4.csv')
def pos_da_dec(sg,k=1.0,rit=0):
    p=pd.Series(np.nan,index=cal)
    for d,v in sg.items():
        i=cal.get_loc(d)+1+rit
        if i<len(cal): p.iloc[i]=0. if v>k else 1.
    return p.ffill()
p56=pos_da_dec(sg); i0=cal.get_loc(dec[0]); 
x56=serie_chiusura(p56.fillna(0.),0.0001).iloc[i0:]
p96,_=pos96(); x96=serie96(p96)
X={20:x20,50:x50,56:x56,96:x96}; P={20:p20,50:p50,56:p56.fillna(0.),96:p96}
pd.DataFrame(P).to_csv(Q+'pos.csv'); pd.DataFrame(X).to_csv(Q+'ser.csv')
print('SPY 2016-24',{k:round(v,4) for k,v in mis(r.loc[cal],C).items() if not isinstance(v,dict)})
for k in X:
    y=sav[k].dropna(); y=y[y.index>='2016-01-01']; j=y.index.intersection(X[k].dropna().index); dif=(y[j]-X[k][j]).abs()
    m=mis(X[k],C,r); m0=mis(y,C,r)
    print(k,'giorni',len(j),len(y),'scarto max %.1e media %.1e corr %.6f'%(dif.max(),dif.mean(),np.corrcoef(y[j],X[k][j])[0,1]),dif.nlargest(3).round(5).to_dict() if dif.max()>1e-5 else '')
    for n,mm in (('mia',m),('salvata',m0)): print('   ',n,{a:round(b,3) for a,b in mm.items() if not isinstance(b,dict)}); 
    print('    anni',{a:round(b*100,1) for a,b in m['anni'].items()}); print('    oltre',{a:round(b*100,1) for a,b in m['anni_oltre'].items()})
    print('    dentro %.3f cambi %d'%(P[k].mean(),(P[k].diff().abs()>0).sum()))
