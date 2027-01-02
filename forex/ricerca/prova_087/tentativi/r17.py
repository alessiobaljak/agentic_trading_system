from lab import *
print("finestra per A, B, A+B sull'euro (08-12 | 13-15 | 16-18 | 19-20)")
Bz=B.fillna(0)
for h in (1,2,3,5,8,13,21,34,42,55,63,90,126,190,250):
    o=[]
    for s_ in (A,Bz,std(A+Bz)):
        x=rel(S(s_,h),["EUR"]); o.append(" ".join(f"{sh(x,a,e):5.2f}" for a,e in (("2008","2012"),("2013","2015"),("2016","2018"),("2019","2020"),("2016","2020"))))
    print(f"{h:4d}  A {o[0]} | B {o[1]} | A+B {o[2]}")
# usa il segno soltanto, oppure soglia
x=MH(std(A+Bz))
for nome,f_ in (("lineare",lambda s:s),("segno",np.sign),("tanh 2",lambda s:np.tanh(2*s)*1.0),("solo forti >.5",lambda s:s.where(s.abs()>.5,0)),("deboli <.5",lambda s:s.where(s.abs()<=.5,0)),("quadratico",lambda s:s*s.abs())): riga(nome,rel(f_(x),["EUR"]))
# dipendenza dal regime: oscillazione e fine mese
k=rel(x,["EUR"]); g=k.index
for d in range(5): print("giorno",d,round(sh(k[g.dayofweek==d],"2008","2015"),2),round(sh(k[g.dayofweek==d],"2016","2020"),2),end=" | ")
print()
for nome,m in (("1-10",g.day<=10),("11-20",(g.day>10)&(g.day<=20)),("21-fine",g.day>20)): print(nome,round(sh(k[m],"2008","2015"),2),round(sh(k[m],"2016","2020"),2),end=" | ")
