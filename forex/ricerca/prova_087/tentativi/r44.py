# di che cosa e' fatto il guadagno; giorni da ricordare; giri; perdita dentro il giorno
from conti import *
from forex.ricerca.prova_087 import ricette as ri
from forex.ricerca.coppie import TUTTE
pd.set_option("display.width",200)
for n in (1,2,3):
    x=ri.calcola(n); y=x["serie"]; G=x["lordo"]; net=G-x["spese"]+x["interessi_pagati"]+x["interessi_incassati"]; op=x["operazioni"]
    t=pd.DataFrame({"lordo":G.sum()*20,"spese":x["spese"].sum()*20,"int_pagati":x["interessi_pagati"].sum()*20,"int_incassati":x["interessi_incassati"].sum()*20,"netto":net.sum()*20}); t["ordini"]=op.groupby("coppia").size(); t["mosso"]=op.groupby("coppia").cambio_quota.apply(lambda v:v.abs().sum()/2/5)
    print(f"--- ricetta {n}: punti l'anno per coppia"); print(t.round(2).to_string()); tot=t.sum(); print("totale",tot.round(2).to_dict()); giri=op.cambio_quota.abs().sum()/2; print("giri interi del conto l'anno",round(giri/5,1),"| guadagno medio per giro prima delle spese (punti base)",round(G.sum().sum()/giri*1e4,1),"dopo spese e interessi",round(net.sum().sum()/giri*1e4,1))
    # operazioni intere: da quando una coppia apre (o cambia lato) a quando chiude o cambia lato
    ne=[]; 
    for c,e in op.groupby("coppia"):
        seg=(np.sign(e.quota_dopo.where(e.quota_dopo.abs()>1e-9,0))); idx=e.giorno[(seg!=seg.shift())]; s_=seg[(seg!=seg.shift())]; fine=[*idx.iloc[1:],g[-1]]
        for a,z,l in zip(idx,fine,s_):
            if l!=0: k=slice(a,z); ne.append((c,a,z,l,G.loc[k,c].sum(),net.loc[k,c].sum()))
    ne=pd.DataFrame(ne,columns="coppia inizio fine lato lordo netto".split()); print("operazioni intere",len(ne),"in guadagno su 100",round(100*(ne.netto>0).mean()),"durata mediana giorni",(ne.fine-ne.inizio).dt.days.median(),"media lordo/netto in punti del conto",(100*ne.lordo.mean()).round(3),(100*ne.netto.mean()).round(3))
    # per valuta: esposizione netta
    E={}; 
    for c in G.columns:
        q=op[op.coppia==c].set_index("giorno").quota_dopo; q=q[~q.index.duplicated(keep="last")].reindex(g).ffill().fillna(0)
        for v,sg in ((c[:3],1),(c[3:],-1)): E[v]=E.get(v,0)+sg*q
    P=b.rendimenti_valute().reindex(g).ffill(); R_=P.shift(-1)/P-1; con={v:(E[v]*R_[v]).sum()*20 for v in E if v!="USD"}; s_=sum(con.values()); print("punti l'anno per valuta contro dollaro",{k:round(v,1) for k,v in sorted(con.items(),key=lambda z:-z[1])},"quota della prima",round(max(con.values())/s_,2))
    for d_ in ("2016-06-24","2016-10-07","2019-01-03","2016-11-09","2020-03-19"): print(d_,round(100*y[d_],2),end=" | ")
    print("\npeggiori giorni",[(str(i.date()),round(100*v,2)) for i,v in y.nsmallest(5).items()]); m=(1+y).groupby([y.index.year,y.index.month]).prod()-1; print("mese peggiore",round(100*m.min(),1),"migliore",round(100*m.max(),1)); print("legame con ricetta 1",round(y.corr(ri.calcola(1)["serie"]),2))
    from forex.ricerca import esame as es; print("t robusto",round(es.sharpe(y)*(es.giorni_efficaci(y.to_numpy())/260)**.5,2))
    # perdita dentro il giorno: posizioni dopo le 8:05, minuto per minuto, nei 25 giorni peggiori
    pegg=[]
    Q={c:op[op.coppia==c].set_index("giorno").quota_dopo.pipe(lambda q:q[~q.index.duplicated(keep="last")]).reindex(g).ffill().fillna(0) for c in G.columns}; M={c:ar.minuti(c)["c"] for c in G.columns}
    for d_ in y.nsmallest(25).index:
        i=g.get_loc(d_); a=(g[i-1]+pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); o8=mo.istante([d_])[0].tz_localize(None); z=(d_+pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); tot=0
        ix=pd.date_range(a,z,freq="min")
        for c in G.columns:
            p=M[c][a-pd.Timedelta(hours=72):z].reindex(ix.union(M[c][a-pd.Timedelta(hours=72):z].index)).ffill().reindex(ix); rr_=p/p.iloc[0]-1; q0,q1=Q[c].iloc[i-1],Q[c].iloc[i]; r8=rr_.asof(o8); tot=tot+np.where(ix<o8,q0*rr_,q0*r8+q1*(rr_-r8))
        pegg.append((d_,np.nanmin(tot)))
    p_=min(pegg,key=lambda v:v[1]); print("peggior momento dentro un giorno",p_[0].date(),round(100*p_[1],2))
