"""Voce 1 del piano F5: il paper F5 del bot contro F5 della ricerca (200%, a limite), settimana per settimana.
Fonti: ops/results/*stato*.md (sezione 'Paper F5': equity, costi, funding pagato) e
research/programma7/risultati_centosettantaquattresima/avanti_settimane.csv (m=1 e' F5 al 200%, m=1,5 al 300%).
Scrive il dettaglio in research/miglioramenti/misure_f5/f5_paper_contro_ricerca.csv e stampa poche righe."""
import re, glob, csv, datetime as dt
R='/home/user/agentic_trading_system/'
righe=[]
for f in sorted(glob.glob(R+'ops/results/*stato*.md')):
    t=open(f,errors='ignore').read()
    g=re.search(r'_?Generato: (\d{4}-\d\d-\d\d \d\d:\d\d)',t)
    s=t.find('## Paper F5')
    if not g or s<0: continue
    sez=t[s:s+1500]
    m=re.search(r'equity: \*\*\$([\d,\.]+)\*\* su \$10,000.*?costi \$([\d,\.]+) · funding pagato \$(-?[\d,\.]+)',sez)
    if not m: continue
    e,c,fu=[float(x.replace(',','')) for x in m.groups()]
    righe.append((dt.datetime.strptime(g.group(1),'%Y-%m-%d %H:%M'),e,c,fu,f.split('/')[-1]))
righe.sort()
# un'istantanea per ogni lunedi: quella piu' vicina dopo il lunedi 00:00 (entro 12 ore) o l'ultima prima
def vicina(d):
    best=min(righe,key=lambda r:abs((r[0]-d).total_seconds()))
    return best if abs((best[0]-d).total_seconds())<=36*3600 else None
ric={}
for r in csv.DictReader(open(R+'research/programma7/risultati_centosettantaquattresima/avanti_settimane.csv')):
    ric.setdefault(float(r['m']),{})[r['lunedi']]=r
lun=sorted(ric[1.0])
out=[]
prev=None
for l in lun+[ (dt.date.fromisoformat(lun[-1])+dt.timedelta(7)).isoformat() ]:
    d=dt.datetime.fromisoformat(l)
    p=vicina(d)
    out.append((l,p))
tab=[];ce_p=ce_r=0
for (l0,p0),(l1,p1) in zip(out,out[1:]):
    if not p0 or not p1: tab.append((l0,None)); continue
    rp=p1[1]/p0[1]-1
    r=ric[1.0][l0]; rr=float(r['netto_limite'])
    tab.append((l0,rp,rr,(p1[2]-p0[2])/p0[1],float(r['spese_limite']),(p1[3]-p0[3])/p0[1],float(r['funding'])))
with open(R+'research/miglioramenti/misure_f5/f5_paper_contro_ricerca.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['lunedi','paper_netto','ricerca_netto_200','paper_spese','ricerca_spese_limite','paper_funding_pagato','ricerca_funding'])
    for t in tab:
        if len(t)>2: w.writerow([t[0]]+[round(x,5) for x in t[1:]])
print('istantanee F5 trovate:',len(righe),'dal',righe[0][0],'al',righe[-1][0])
print('lunedi        paper    ricerca200  | spese paper / ricerca | funding paper / ricerca (punti %)')
sp=sr=fp=fr=0;n=0
for t in tab:
    if len(t)>2:
        print(t[0],*(f'{100*x:8.2f}' for x in t[1:3]),' |',f'{100*t[3]:6.3f} {100*t[4]:6.3f}',' |',f'{100*t[5]:7.3f} {100*t[6]:7.3f}')
        sp+=t[3];sr+=t[4];fp+=t[5];fr+=t[6];n+=1
if n: print(f'somma {n} settimane: spese paper {100*sp:.3f} ricerca {100*sr:.3f}; funding pagato paper {100*fp:.2f} ricerca {100*fr:.2f}')
