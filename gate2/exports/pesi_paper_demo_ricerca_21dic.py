# Pesi del paper G1 e del demo (sezione "moneta per moneta" delle risposte stato del mattino) contro i pesi della ricerca (300%).
# Uso: python3 gate2/exports/pesi_paper_demo_ricerca_21dic.py  (radice del repo; legge ricalcolo_g1_ricerca_2026-12-21.json)
import re, json, glob
ric=json.load(open('gate2/exports/ricalcolo_g1_ricerca_2026-12-21.json'))
files={'2026-12-14':'0830','2026-12-15':'0832','2026-12-16':'0835','2026-12-17':'0837','2026-12-18':'0839','2026-12-19':'0845','2026-12-20':'0852','2026-12-21':'0864'}
for d,pre in files.items():
    f=glob.glob(f'ops/results/{pre}-*.md')[0]; t=open(f).read()
    sec=t.split('moneta per moneta')[1].split('\n## ')[0]
    pp={};dd={}
    for m in re.finditer(r'([A-Z0-9\u4e00-\u9fff]+USDT) ([+-][0-9.]+)/([+-][0-9.]+)',sec):
        pp[m.group(1)]=float(m.group(2))/100; dd[m.group(1)]=float(m.group(3))/100
    r=ric['G1'].get(d,{}).get('pesi')
    s=f'{d} paper {len(pp)} monete lordo {sum(map(abs,pp.values()))*100:.1f} demo {len([v for v in dd.values() if v])} lordo {sum(map(abs,dd.values()))*100:.1f}'
    s+=f' | demo-paper somma|diff| {sum(abs(dd[k]-pp[k]) for k in pp)*100:.1f}'
    if r:
        ks=set(pp)|set(r)
        diff=sorted(((abs(pp.get(k,0)-r.get(k,0)),k,pp.get(k,0),r.get(k,0)) for k in ks),reverse=True)
        s+=f' | paper-ricerca somma|diff| {sum(x[0] for x in diff)*100:.1f} max {[(k,round(a*100,2),round(b*100,2)) for _,k,a,b in diff[:3]]} solo_paper {len(set(pp)-set(r))} solo_ricerca {len(set(r)-set(pp))}'
    print(s)
