# Settimana 21-27 dic: tabella G1 (demo, paper, ricerca), pesi paper/demo/ricerca, contributo delle monete mancanti sul secondo demo (pesi F5TB ricerca del 21).
# Uso (radice del repo): python3 gate2/exports/settimana_28dic.py  (dopo confronto_28dic.py)
import re, json, glob, sys; sys.path.insert(0,'.')
import numpy as np
from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag
from research.programma7.revisione_g1n import nucleo as n
ric=json.load(open('gate2/exports/ricalcolo_2026-12-28.json'))
t=open(glob.glob('ops/results/0893*')[0]).read()
gg={m[0]:[float(x)/100 for x in m[1:]] for m in re.findall(r'\| (2026-12-\d\d) \| ([+-][\d.]+)% \| ([+-][\d.]+)% \| ([+-][\d.]+)% \| [+-][\d.]+% \| ([+-][\d.]+)% \|',t)}
tot=np.zeros(6); nr=0
for d in [f"2026-12-{i}" for i in range(21,28)]:
    de,pa,dmp,senza=gg[d]; r=ric["G1"].get(d)
    rn=(r["lordo"]-r["sp_limite"]-r["funding"]) if r else None
    print(d,"demo",round(de*100,2),"paper",round(pa*100,2),"ric",None if rn is None else round(rn*100,3),"d-p",round((de-pa)*100,2),"senza",round(senza*100,2),"p-r",None if rn is None else round((pa-rn)*100,2),"d-r",None if rn is None else round((de-rn)*100,2))
    tot[:3]+=[de,pa,senza]
    if rn is not None: tot[3:]+=[rn,pa,de]; nr+=1
print("somme demo %.2f paper %.2f senza %.2f | %d gg con ricerca: ric %.2f paper %.2f demo %.2f"%(*(tot[:3]*100),nr,*(tot[3:]*100)))
for d,pre in zip(range(21,29),["0864","0866","0868","0873","0875","0883","0885","0893"]):
    x=open(glob.glob(f'ops/results/{pre}-*.md')[0]).read()
    sec=x.split('moneta per moneta')[1].split('\n## ')[0]
    pp={};dd={}
    for m in re.finditer(r'([A-Z0-9\u4e00-\u9fff]+USDT) ([+-][0-9.]+)/([+-][0-9.]+)',sec):
        pp[m.group(1)]=float(m.group(2))/100; dd[m.group(1)]=float(m.group(3))/100
    r=ric["G1"].get(f"2026-12-{d}",{}).get("pesi")
    s=f"{d} paper {len(pp)} lordo {sum(map(abs,pp.values()))*100:.0f} demo {sum(1 for v in dd.values() if v)} lordo {sum(map(abs,dd.values()))*100:.0f} mancanti {sum(abs(pp[k]) for k in pp if dd[k]==0)*100:.1f} ({sum(1 for k in pp if dd[k]==0)})"
    if r:
        ks=set(pp)|set(r); df={k:abs(pp.get(k,0)-r.get(k,0)) for k in ks}
        s+=f" | paper-ric somma {sum(df.values())*100:.1f} max {max(df.values())*100:.2f} solo_p {len(set(pp)-set(r))} solo_r {len(set(r)-set(pp))}"
    print(s)
# secondo demo: monete che non ha, pesi F5TB del lunedi 21 lasciati correre
pan=sc.pannello(); ag.applica_stima(pan); t0=pan["t0"]; sim=pan["simboli"]; R=n.ritorni_tenuta(pan["open"],pan["close"]); F=pan["funding"]
x=np.zeros(len(sim))
for s,v in ric["F5TB"]["2026-12-21"]["pesi"].items(): x[sim.index(s)]=v
manc=["EVAAUSDT","FFUSDT","MMTUSDT","PIEVERSEUSDT"]; J=[sim.index(s) for s in manc]
print("pesi mancanti il 21:",{s:round(x[j]*100,1) for s,j in zip(manc,J)})
eq=1.0; senza=1.0
for g in range(int(sc.giorno(2026,12,21)-t0),pan["close"].shape[0]):
    c=x*(R[g]-F[g]); net=float(c.sum()); cm=float(c[J].sum())
    print(sc.data(int(t0+g)),"F5TB ricerca netto",round(net*100,2),"dalle mancanti",round(cm*100,2))
    eq*=1+net; senza*=1+net-cm
    x=x*(1+R[g])/(1+net)
print("21-25 composto: ricerca %.2f%%, senza le 4 mancanti %.2f%%"%((eq-1)*100,(senza-1)*100))
# primo demo (G1): contributo delle monete mancanti coi pesi giornalieri della ricerca (uguali al paper), prezzo e funding
man=["ELSAUSDT","EVAAUSDT","FFUSDT","LITUSDT","MMTUSDT","PIEVERSEUSDT","BTWUSDT"]
T_=0; P_=0
for d in range(21,26):
    g=int(sc.giorno(2026,12,d)-t0); w=ric["G1"][f"2026-12-{d}"]["pesi"]
    lr=sum(w.get(s,0)*R[g,sim.index(s)] for s in man); fm=sum(w.get(s,0)*F[g,sim.index(s)] for s in man)
    print("G1 mancanti",d,"prezzo",round(lr*100,2),"funding incassato",round(-fm*100,3)); T_+=lr; P_+=-fm
print("G1 mancanti 21-25: prezzo %.2f funding %.3f"%(T_*100,P_*100))
