from lab import *
own=lambda l: std(ZF[l].mean(axis=1))
SC={"EUR":std(A+B.fillna(0)),"GBP":std(own(["EWU"])+.5*std(A+B.fillna(0))),"CHF":std(own(["EWL"])+.5*std(A+B.fillna(0))),"SEK":std(own(["EWD"])+.5*std(A+B.fillna(0))),"AUD":own(["EWA"]),"CAD":own(["EWC"]),"JPY":own(["EWJ","SCJ"]),"USD":A*0}
V=list(SC); M=pd.DataFrame(index=V,columns=V,dtype=object); tutti={}
for i,a in enumerate(V):
    for c in V[i+1:]:
        s_=std(SC[a]-SC[c]); x=rel(MH(s_),[a] if a!="USD" else [],[c]) if a!="USD" and c!="USD" else rel(MH(s_),[a]) ; tutti[a+c]=x; M.loc[a,c]=f"{sh(x,'2003','2015'):.2f}/{sh(x,'2016','2020'):.2f}"
print(M.to_string()); riga("tutte le 28",som(tutti)); riga("senza USD",som({k:v for k,v in tutti.items() if "USD" not in k})); riga("solo USD",som({k:v for k,v in tutti.items() if "USD" in k}))
for v in V: riga(f"coppie con {v}",som({k:x for k,x in tutti.items() if v in k}))
