# Funding atteso con i tassi veri del pannello (pesi del demo e del paper letti al mattino) contro il funding incassato, 14-18 dic.
# Uso: python3 gate2/exports/funding_demo_21dic.py
import sys,re,glob; sys.path.insert(0,'.')
import numpy as np
from research.programma6 import seconda as sc
from research.programma7.revisione_g1n import nucleo as n
pan=sc.pannello(); t0=pan["t0"]; sim=pan["simboli"]; F=pan["funding"]; R=n.ritorni_tenuta(pan["open"],pan["close"])
files={'2026-12-14':'0830','2026-12-15':'0832','2026-12-16':'0835','2026-12-17':'0837','2026-12-18':'0839'}
inc_demo={'2026-12-14':.267,'2026-12-15':.295,'2026-12-16':.397,'2026-12-17':.365,'2026-12-18':.301}
inc_paper={'2026-12-14':.200,'2026-12-15':.213,'2026-12-16':.535,'2026-12-17':.203,'2026-12-18':.142}
T=[0,0,0,0]
for d,pre in files.items():
    t=open(glob.glob(f'ops/results/{pre}-*.md')[0]).read().split('moneta per moneta')[1].split('\n## ')[0]
    pp={};dd={}
    for m in re.finditer(r'([A-Z0-9\u4e00-\u9fff]+USDT) ([+-][0-9.]+)/([+-][0-9.]+)',t): pp[m.group(1)]=float(m.group(2))/100; dd[m.group(1)]=float(m.group(3))/100
    k=int(sc.giorno(int(d[:4]),int(d[5:7]),int(d[8:]))-t0)
    f=lambda w:-sum(v*F[k][sim.index(s)] for s,v in w.items() if s in sim)*100   # + incassato
    att_p=f(pp); att_d=f(dd); mis=f({s:v for s,v in pp.items() if dd.get(s,0)==0})
    fuori=[s for s in pp if s not in sim]
    print(d,'atteso paper %.3f incassato paper %.3f | atteso demo %.3f incassato demo %.3f | funding delle monete mancanti sul demo (peso paper) %.3f | fuori pannello %s'%(att_p,inc_paper[d],att_d,inc_demo[d],mis,fuori))
    for i,v in enumerate((att_p,inc_paper[d],att_d,inc_demo[d])): T[i]+=v
print('somma 5 giorni: atteso paper %.3f incassato paper %.3f atteso demo %.3f incassato demo %.3f'%tuple(T))
