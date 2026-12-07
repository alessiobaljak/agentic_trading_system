# Confronta i pesi del paper G1 (sezione «G1 oggi, moneta per moneta» di ogni risposta del mattino) con quelli della ricerca.
# Uso (radice del repo): python3 gate2/exports/pesi_paper_contro_ricerca_7dic.py
import sys,json,re; sys.path.insert(0,'.')
d=json.load(open('gate2/exports/ricalcolo_g1_ricerca_2026-12-07.json'))
files={'2026-11-30':'0793-30nov-stato-ribilancio-1000','2026-12-01':'0795-1dic-stato-ribilancio-1000','2026-12-02':'0797-2dic-stato-ribilancio-1000',
'2026-12-03':'0799-3dic-stato-ribilancio-1000','2026-12-04':'0807-4dic-stato-ribilancio','2026-12-05':'0811-5dic-stato-ribilancio'}
for g,f in files.items():
    t=open(f'ops/results/{f}.md').read()
    s=t[t.index('## G1 oggi, moneta per moneta'):]
    s=s[:s.index('\n## ',5)]
    pp={};dd={}
    for m in re.finditer(r'([A-Z0-9一-鿿]+USDT) ([+-][\d.]+)/([+-][\d.]+)',s):
        pp[m.group(1)]=float(m.group(2));dd[m.group(1)]=float(m.group(3))
    r={k:v*100 for k,v in d[g]['pesi'].items()}
    diff=sum(abs(pp.get(k,0)-r.get(k,0)) for k in set(pp)|set(r))
    solo_p=sorted([(k,v) for k,v in pp.items() if k not in r],key=lambda x:-abs(x[1]))
    solo_r=sorted([(k,round(v,2)) for k,v in r.items() if k not in pp],key=lambda x:-abs(x[1]))
    gr=lambda x:sum(abs(v) for v in x.values())
    print(g,'monete paper',len(pp),'ricerca',len(r),'lordo paper %.1f ric %.1f'%(gr(pp),gr(r)),'somma|diff| %.1f'%diff)
    print('  solo paper',solo_p[:6]);print('  solo ricerca',solo_r[:6])
    big=sorted(((abs(pp.get(k,0)-r.get(k,0)),k,pp.get(k,0),round(r.get(k,0),2)) for k in set(pp)|set(r)),reverse=True)[:4]
    print('  maggiori scarti',big)
