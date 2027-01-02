from r29 import *
import r31
import r29; r29.rr=pd.concat([rb.loc["2005":"2015"],r.loc["2016":"2020"]])
CINA=["FXI","MCHI","GXC"]; T,Rr=ramo_T(),ramo_R(); 
C2=r31.C(CINA,["AUD","CAD"]); C3=r31.C(CINA,["AUD","NZD","CAD"]); C5=r31.C(CINA,["AUD","CAD","NZD","SGD","NOK"]); C9=r31.C(CINA,G9)
if __name__=="__main__":
    print(pd.DataFrame({"T":T,"R":Rr,"C3":C3})["2008":].corr().round(2).to_string())
    u=lambda x:x/x["2008":].std()
    for n,x in (("T",T),("R",Rr),("C2",C2),("C3",C3),("C9",C9),("T+R",u(T)+u(Rr)),("T+R+C2",u(T)+u(Rr)+u(C2)),("T+R+C3",u(T)+u(Rr)+u(C3)),("T+R+C9",u(T)+u(Rr)+u(C9)),("T+R+.5C3",u(T)+u(Rr)+.5*u(C3)),("T+R+1.5C3",u(T)+u(Rr)+1.5*u(C3)),("T+C3",u(T)+u(C3)),("R+C3",u(Rr)+u(C3))): riga2(n,x)
    # altre contrarie simili
    for l in (["FXI","MCHI","GXC","EWH"],["FXI","MCHI","GXC","EWH","EWT","EWY","THD","EIDO"],["EEM","IEMG","SPEM"],["IVV","IWM"]): x=r31.C(l,["AUD","NZD","CAD"]); riga2("contro "+" ".join(l)[:26],x); riga2("   T+R+",u(T)+u(Rr)+u(x))
