"""Quote del file ProShares contro i bilanci SEC depositati nel 2024 (31/5/2024 e 30/11/2023)."""
from base import *
import re
from lxml import html as L
num=lambda s:[float(x.replace(",","")) for x in re.findall(r"\d{1,3}(?:,\d{3})+",s)]
for f,gg in (("ncsr2024.htm",("2024-05-31","2023-05-31")),("ncsrs2023.htm",("2023-11-30","2023-05-31"))):
    t=re.sub(r"\s+"," ",L.parse("/tmp/claude-0/s/783908924507/scratchpad/rev155/sec/"+f).getroot().text_content().replace("\xa0"," "))
    coppie=[]
    for m in re.finditer(r"End of period(.{0,300}?)SHARE TRANSACTIONS:.{0,1200}?Shares outstanding, end of period(.{0,140}?)(?:\(a\)|[A-Za-z]{4})",t):
        a,q=num(m[1]),num(m[2])
        if len(a)==len(q): coppie+=list(zip(a,q))
    print(f,"coppie patrimonio-quote",len(coppie))
    for g in gg:
        for s in PS:
            r=PS[s].loc[g]; au,qf=r["Assets Under Management"],r["Shares Outstanding (000)"]*1000
            v=min(coppie,key=lambda c:abs(c[0]/au-1)); ok=abs(v[0]/au-1)<2e-3
            print(" ",s,g,"patrimonio bilancio/file",round(v[0]/au,5),"quote file/bilancio",round(qf/v[1],5) if ok else "non trovato")
