# Demo meno paper per moneta, giorni 7-11 dic, con i pesi della sezione «G1 oggi, moneta per moneta» (04:20 del giorno) e i rendimenti del pannello (tenuta 00:00-24:00).
# Uso (radice del repo): python3 gate2/exports/attribuzione_pannello_14dic.py
import sys,re; sys.path.insert(0,'.')
from research.programma6 import seconda as sc
from research.programma7.revisione_g1n import nucleo as n
pan=sc.pannello(); t0=pan["t0"]; sim=pan["simboli"]; R=n.ritorni_tenuta(pan["open"],pan["close"])
fl={'2026-12-07':'0814-7dic-stato-ribilancio','2026-12-08':'0818-8dic-stato-ribilancio-trecento','2026-12-10':'0820-10dic-stato-dopo-la-pausa','2026-12-11':'0822-11dic-stato-ribilancio'}
for g,f in fl.items():
    t=open(f'ops/results/{f}.md').read(); s=t[t.index('## G1 oggi, moneta per moneta'):]; s=s[:s.index('\n## ',5)]
    p={};d={}
    for m in re.finditer(r'([A-Z0-9一-鿿]+USDT) ([+-][\d.]+)/([+-][\d.]+)',s): p[m.group(1)]=float(m.group(2))/100;d[m.group(1)]=float(m.group(3))/100
    k=int(sc.giorno(*map(int,g.split('-')))-t0)
    c={x:(d.get(x,0)-p.get(x,0))*float(R[k,sim.index(x)]) for x in set(p)|set(d) if x in sim}
    mancanti=sum(v for x,v in c.items() if d.get(x,0)==0)
    tot=sum(c.values()); lp=sum(p[x]*float(R[k,sim.index(x)]) for x in p if x in sim); ld=sum(d[x]*float(R[k,sim.index(x)]) for x in d if x in sim)
    top=sorted(c.items(),key=lambda a:-abs(a[1]))[:4]
    print(g,'paper %.2f demo %.2f diff %.2f | di cui monete mancanti %.2f, altre %.2f'%(lp*100,ld*100,tot*100,mancanti*100,(tot-mancanti)*100),[(x,round(v*100,2)) for x,v in top])
