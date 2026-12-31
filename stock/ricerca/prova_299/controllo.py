import pandas as pd,numpy as np
from stock.ricerca.prova_299 import motore as Mo, casi as Z
M=Mo.Mercato(); s=pd.read_csv(Z.D/'segnali.csv',parse_dates=['data'])
end=np.array([M.serie[c][0][-1] for c in s.col]); t=s.data.map(M.pos).to_numpy()
dead=end<M.fine_viva
for k in (5,25,65): print('serie morte entro',k,int((dead&(end-t<=k)).sum()))
for v in 'V1','V2','V3':
    T=pd.read_csv(Z.D/f'operazioni_{v}.csv',parse_dates=['entrata','uscita'])
    bad=[];tardi=0;h={'V1':20,'V2':20,'V3':60}[v]
    for r in T.itertuples():
        x=M.serie[r.col]; a=M.barra(r.col,M.pos[r.entrata]); b=np.searchsorted(x[0],M.pos[r.uscita],'right')-1
        tardi+=M.pos[r.uscita]-M.pos[r.entrata]>h
        ra=x[2][b]/x[2][a]-1; rr=x[3][b]/x[3][a]-1
        if abs(np.log((1+ra)/(1+rr)))>0.2: bad.append((r.col,str(r.entrata.date()),round(ra,2),round(rr,2)))
    print(v,'uscite in ritardo',tardi,'prezzo corretto e grezzo diversi',len(bad),bad[:14])
    g=T.resa; print('  senza i 5 migliori media',round(g.sort_values().iloc[:-5].mean(),4))
