import pandas as pd, numpy as np
exec(open('/home/user/agentic_trading_system/stock/ricerca/prova_320/passo1_conta.py').read().split("out=[];no=[]")[0])
X=pd.read_parquet(D+'p320/buchi.parquet')
o=pd.read_parquet(D+'p320/tmp/cand.parquet')
add=[]
for (cik,g),h in X.groupby(['cik','giorno']):
    h=h[h.dollari>0].set_index('data').sort_index(); i=cal.searchsorted(g,side='right'); vig,ent=cal[i+1],cal[i+2]
    r=f[(f.cik==cik)&(f.giorno==g)].iloc[0]; p=h.loc[:vig]
    if len(p)==0: continue
    add.append((cik,g,r.acc,r.documento,r.utc,h.col.iloc[0],float(p.c_r.iloc[-1]),float(p.dollari.tail(20).median()),p.index[-1]==vig,vig,ent,len(p.tail(20))))
o=pd.concat([o,pd.DataFrame(add,columns=o.columns)],ignore_index=True)
o.to_parquet(D+'p320/tmp/cand2.parquet')
# largo: puo' entrare in una delle sedute 3-8 se il 201 rimanda
S=pd.read_parquet(D+'p320/societa.parquet').set_index('cik').nome
ok=o[(o.prezzo>=3)&(o.dol>=1e6)&(o.n20==20)].sort_values('giorno')
print(len(o),'con serie;',len(ok),'passano alla vigilia della terza seduta')
for r in ok.itertuples(): print(r.giorno.date(),r.col,str(S.get(r.cik))[:30],r.cik,round(r.prezzo,2),round(r.dol/1e6,1),r.alla_vigilia)
print('chk',o[o.cik==895126][['col','prezzo']].values.tolist())
