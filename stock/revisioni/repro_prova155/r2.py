from base import *
from fractions import Fraction as F
# 1. discesa in aritmetica esatta, V1 contro SPY: rendimenti del conto nei giorni del crollo
e=quote_v1(zeta(netto())); d=conto(a_T0(e),*P1)
cr=d.loc["2020-02-19":"2020-03-23"]
print("quote decise fra 12/2019 e 4/2020:",{str(k.date()):float(v) for k,v in e["2019-12":"2020-04"].items()})
print("crollo: scarto massimo V1-SPY giorno per giorno",abs(cr.x-cr.spy).max(),"costi",cr.costo.sum(),"| punto alto V1",(1+d.x).cumprod()[:"2020-03-23"].idxmax().date(),"SPY",(1+d.spy).cumprod()[:"2020-03-23"].idxmax().date())
tr=[F(P["SPY"][i])+F(DV["SPY"][i]) for i in range(len(CAL))]
i1,i2=CAL.get_loc("2020-02-19"),CAL.get_loc("2020-03-23")
sp=F(1)
for i in range(i1+1,i2+1): sp*=tr[i]/F(P["SPY"][i-1])
print("discesa esatta dello SPY",float(sp-1)," (V1 = stesso prodotto, quota 1 e nessun ordine)")
# 2. frazionamenti: variazione delle quote e del NAV contro l'indice nel giorno del frazionamento, e tutti i giorni con NAV fuori linea
lev={"SSO":2,"QLD":2,"DDM":2,"SDS":-2,"QID":-2,"DXD":-2}
for s in PS:
    y=leggi(D/f"yahoo_{s}.csv"); p=PS[s]; q=p["Shares Outstanding (000)"]; nav=p["NAV"]
    sp_=leggi(D/f"split_{s}.csv"); com=nav.index.intersection(y.index)
    r=(nav.pct_change()-y["AdjClose"].pct_change()).loc[com]; base=TR["SPY"]
    rn=nav.pct_change(); fuori=rn[(rn.abs()>0.35)]
    a=p["Assets Under Management"]/(q*1000*nav)-1
    print(s,"split",[(str(g.date()),round(float(q.get(g,np.nan)/q.shift(1).get(g,np.nan)),3)) for g in sp_.index],"NAV oltre 35%:",len(fuori),"| patrimonio fuori>0,2% dal 2010:",int((a["2010":].abs()>0.002).sum()))
# 3. le quote sono in blocchi di creazione? variazioni giornaliere: multipli (50.000 dopo rettifica)
# 4. a che giorno si riferisce la variazione delle quote: correlazione della variazione aggregata con il rendimento SPY di oggi, ieri, ieri l'altro
r=pd.Series(TR["SPY"],index=CAL)
for s in PS:
    dq=PS[s]["Shares Outstanding (000)"].pct_change()["2010":]
    print(s,"corr variazione quote(t) con SPY(t),(t-1),(t-2):",[round(dq.corr(r.shift(k).reindex(dq.index)),3) for k in (0,1,2,3)])
# 5. SSO: NAV + dividendi contro Yahoo, rendimento annuo
y=Y["SSO"]; nav=PS["SSO"]["NAV"];
rn=(nav+pd.Series(DV["SSO"],index=CAL).reindex(nav.index).fillna(0))/nav.shift(1)-1
print("SSO annuo 2016-24: Yahoo",ann(y["AdjClose"].pct_change()["2016":]),"NAV",ann(rn["2016":]),"max scarto giorno",abs(rn-y["AdjClose"].pct_change())["2016":].max())
# 6. quanto pesano i singoli fondi nel netto
n=netto();
for s in PS:
    pm=CAL[FM-1]; pm=pm[pm>="2006-09-01"]; q=PS[s]["Shares Outstanding (000)"].reindex(pm).pct_change().iloc[1:]
    print(s,"dev mensile 2016-24",round(q["2016":].std(),3),"corr con netto",round(q["2016":].corr(n["2016":]),2))
