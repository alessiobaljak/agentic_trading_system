# il programma lineare: freno, orizzonte, gruppi di segnali, memoria, coppie; addestrato solo sul passato
from r51 import X,Y,Yp,rr,cols,fl_,T_,target,inv,anni,sh,np,pd
from sklearn.linear_model import Ridge
def corri(al,n,cc,primo=2011,memoria=None,coppie=None,ogni=12):
    y=target(n); p=pd.Series(0.0,index=X.index); co=X.index.get_level_values(0); cp=np.ones(len(X),bool) if coppie is None else co.isin(coppie); W={}
    for a in range(primo,2021):
        te=(T_.year==a)&cp; lim=rr.index[rr.index.year==a][0]-pd.Timedelta(days=int(n*1.6)+5); tr=(T_<lim)&y.notna().to_numpy()&cp
        if memoria: tr&=T_>=lim-pd.Timedelta(days=365*memoria)
        m=Ridge(alpha=al,fit_intercept=False).fit(X.loc[tr,cc],y[tr]); W[a]=m.coef_; p[te]=m.predict(X.loc[te,cc])
    return p.unstack(0)[list(Yp.columns)],pd.DataFrame(W,index=cc)
def mostra(nome,P_,primo=2011,ta=None):
    s_=P_.stack(); P_=P_/s_[s_!=0].std(); P_=P_.clip(-ta,ta) if ta else P_; x=(P_*Y).sum(axis=1)[f"{primo}":]; print(f"{nome:44s} 11-15 {sh(x,'2011','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} | min {anni(x).min():4.1f} |"," ".join(f"{v:4.1f}" for v in anni(x)),flush=True); return x
if __name__=="__main__":
    for n in (5,10,21,42):
        for al in (1e4,3e4,1e5,3e5,1e6): mostra(f"{n} giorni, freno {al:.0e}",corri(al,n,fl_)[0])
    P0,W=corri(1e5,21,fl_); print((W[[2011,2014,2016,2018,2020]]*1e3).round(2).T.to_string())
    gr={"solo A B":[c for c in fl_ if c[0] in "AB"],"A B P":[c for c in fl_ if c[0] in "ABP"],"A B C":[c for c in fl_ if c[0] in "ABC"],"solo A":[c for c in fl_ if c[0]=="A"],"con prezzi":cols,"finestre corte":[c for c in fl_ if c[1:] in("5","10","21")],"finestre lunghe":[c for c in fl_ if c[1:] in("42","63","126")]}
    for k,cc in gr.items(): mostra(k,corri(1e5,21,cc)[0])
    for m in (4,6,8): mostra(f"memoria {m} anni",corri(1e5,21,fl_,memoria=m)[0])
    for ta in (1,2,3): mostra(f"taglio {ta}",P0,ta=ta)
    mostra("addestrato dal 2006, prova dal 2008",corri(1e5,21,fl_,primo=2008)[0],2008); mostra("solo euro-dollaro",P0[["EURUSD"]].reindex(columns=Yp.columns).fillna(0)); mostra("senza marzo 2020",P0.where(~((P0.index>="2020-02-20")&(P0.index<="2020-04-10")),0))
    for c in Yp.columns: mostra(f"senza {c}",P0.assign(**{c:0.0}))
