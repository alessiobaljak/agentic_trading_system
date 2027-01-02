from r29 import *
uk=lambda l:["uk_"+k for k in l.split()]
B16=s.AMERICA+uk("251832 251833 251803"); z16=s.tipico(B16).fillna(0); cop=s.tipico(uk("251903 251904")).fillna(0); copm=s.tipico(uk("251903 251904 251891 251892")).fillna(0)
solo500=s.tipico(uk("251900 253743")).fillna(0)
T,Rr=ramo_T(),ramo_R()
for n,c in (("B13",zB),("B16",z16),("B13 - coperti",s._scala(zB-cop).fillna(0)),("B13 - coperti e mondo cop",s._scala(zB-copm).fillna(0)),("S&P - coperti",s._scala(solo500-cop).fillna(0)),("S&P",solo500)):
    t=ramo_T(c=c); riga2(f"solo {n}",gamba(s.somma(-c),rr["EUR"])); riga2(f"T con {n}",t); riga2(f"   T+R",t+Rr)
# l'Europa comprata dagli americani: pesi per patrimonio, solo fondi grandi, solo fondi di un paese
P_={"solo paesi":[x for x in s.EUROPA if x not in("EZU","FEZ","IEV","IEUR","IEUS","EUFN")],"solo regionali":["EZU","FEZ","IEV","IEUR","IEUS","EUFN"],"solo euro":"EZU EWG EWQ EWI EWP EWN EWO EWK FEZ EFNL EIRL".split(),"non euro":"EWU EWUS EWL EWD EDEN ENOR".split(),"con HEZU":s.EUROPA+["HEZU"],"con EFA IEFA":s.EUROPA+["EFA","IEFA"]}
for n,l in P_.items(): a=s.tipico(l); riga2(f"Europa {n}: T+R",ramo_T(a=a)+ramo_R(a=a))
