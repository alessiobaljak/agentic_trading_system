import pandas as pd, pickle
from stock.ricerca.prova_149 import segnali as G, lega as L
cal,serie=pickle.load(open(L.DATI/'serie.pkl','rb'))
b=G.bilanci(1622229); ft=G.fattore(serie[1622229])
print(b[(b.filed>='2020-03-01')&(b.filed<='2021-06-01')][['filed','fine','azioni','copertina','cso','cassa_netta']].to_string())
d=serie[1622229]; f=(d.c/d.c_s).round(3); print(f[f.diff().abs()>0.01]); 
s=pd.read_csv(L.DATI/'segnali.csv.gz',parse_dates=['T','filed','fine'])
s=s[(s.prezzo>=1)&(s.volume_dollari>=200000)&s.motivo.fillna('').eq('')&(s.rapporto<0.75)&(s.fattore!=1)]
out=[]
B={}
for r in s.itertuples():
    b=B.setdefault(r.cik,G.bilanci(r.cik))
    n=b[(b.filed>r.T)&b.azioni.notna()]
    if not len(n): continue
    n=n.iloc[0]; ft=G.fattore(serie[r.cik])
    nx=n.azioni*ft(n.copertina)/ft(r.T)
    out.append((r.cik,r.simbolo,r.T.date(),r.fattore,r.azioni,nx,nx/r.azioni,n.filed.date()))
o=pd.DataFrame(out,columns=['cik','s','T','f','adj','succ','x','filed_succ'])
print(len(o), o.x.describe().round(2).to_dict())
print(o[(o.x>2.5)|(o.x<0.6)].sort_values('x',ascending=False).drop_duplicates('cik').to_string())
