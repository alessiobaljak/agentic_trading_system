"""Audit della 362, i dati di Coinbase (1° gennaio 2027). Solo 2021-2024, tranne `latenza`, che guarda orari e volumi di adesso e non calcola rendimenti.

    python3 -I audits/repro/prova362_coinbase_2027-01-01.py scarica <cartella>      # vuole <cartella>/nomi.json (simboli del pannello) e web/products.json; scrive <cartella>/cb
    python3 -I audits/repro/prova362_coinbase_2027-01-01.py ore <cartella>          # candela del giorno contro somma delle 24 ore, 240 giorni-moneta
    python3 -I audits/repro/prova362_coinbase_2027-01-01.py latenza <cartella> <fine in secondi>   # dopo quanti secondi una candela chiusa è definitiva
    python3 -I audits/repro/prova362_coinbase_2027-01-01.py altri <cartella>        # CGLD (CELO) e WLUNA (LUNA)
"""
import sys

SCARICA = r'''"""Candele giornaliere di Coinbase riscaricate da zero (solo 2020-07-01..2024-12-31) e sigle che non sono nell'elenco."""
import sys, json, re, time, csv, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
D=sys.argv[1]; nomi=json.load(open(D+'/nomi.json'))
U='https://api.exchange.coinbase.com/products'
lock=threading.Lock(); ultimo=[0.0]
def get(url):
    for k in range(8):
        with lock:
            w=ultimo[0]+0.13-time.time()
            if w>0: time.sleep(w)
            ultimo[0]=time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ricerca'}),timeout=30) as r: return 200,json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (404,400): return e.code,None
            time.sleep(1+k)
        except Exception: time.sleep(1+k)
    return 0,None
def sig(n):
    s=n.split('_prima_del_')[0]; s=s[:-4] if s.endswith('USDT') else s
    for p in ('1000000','1000','1M'):
        if s.startswith(p) and s[len(p):len(p)+1].isalpha(): return s[len(p):]
    return s
sigle=sorted({sig(n) for n in nomi if '(' not in n})
usd={p['base_currency']:p['status'] for p in json.load(open(D+'/web/products.json')) if p['quote_currency']=='USD'}
def una(x):
    dal,al=date(2020,7,1),date(2024,12,31); righe={}; stati=[]
    d=dal
    while d<=al:
        f=min(al,d+timedelta(days=249))
        c,o=get(f'{U}/{x}-USD/candles?granularity=86400&start={d}T00:00:00Z&end={f}T00:00:00Z'); stati.append(c)
        if c in (404,400) and x not in usd: break
        for r in o or []:
            if str(d)<=str(date(1970,1,1)+timedelta(days=r[0]//86400))<=str(f) : righe[r[0]]=r
        d=f+timedelta(days=1)
    with open(f'{D}/cb/{x}.csv','w') as h:
        w=csv.writer(h); w.writerow(['t','low','high','open','close','volume']); w.writerows(righe[k] for k in sorted(righe))
    return x,x in usd,usd.get(x),len(righe),sorted(set(stati))
with ThreadPoolExecutor(6) as ex: r=list(ex.map(una,sigle))
json.dump(r,open(D+'/cb_esito.json','w'))
print(len(r),'nell elenco',sum(a[1] for a in r),'con dati',sum(a[3]>0 for a in r),'fuori elenco con dati',[a for a in r if not a[1] and a[3]>0])
print('tolte con dati',[a[0] for a in r if a[2]=='delisted' and a[3]>0])
print('stati strani',[a for a in r if 0 in a[4]])
'''

ORE = r'''"""La candela del giorno di Coinbase contro la somma delle 24 ore (e, per pochi casi, dei 1.440 minuti): 2021-2024, monete e giorni a sorte fra quelli usati."""
import sys,json,time,random,urllib.request,threading
from concurrent.futures import ThreadPoolExecutor
from datetime import date,timedelta
D=sys.argv[1]; r=random.Random(3620); import csv,os
sig=[f[:-4] for f in sorted(os.listdir(D+'/cb')) if sum(1 for _ in open(D+'/cb/'+f))>200]
L=threading.Lock(); u=[0.0]
def get(url):
    for k in range(8):
        with L:
            w=u[0]+0.15-time.time()
            if w>0: time.sleep(w)
            u[0]=time.time()
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ricerca'}),timeout=30))
        except Exception as e: time.sleep(1+k)
    return None
def g(x): return {int(a[0]):[float(z) for z in a[1:]] for a in csv.reader(open(D+f'/cb/{x}.csv')) if a[0].isdigit()}
casi=[]
for x in r.sample(sig,60):
    d=g(x); casi+= [(x,t,d[t]) for t in r.sample(sorted(d),min(4,len(d)))]
def uno(c):
    x,t,v=c; gg=date(1970,1,1)+timedelta(seconds=t)
    o=get(f'https://api.exchange.coinbase.com/products/{x}-USD/candles?granularity=3600&start={gg}T00:00:00Z&end={gg}T23:00:00Z') or []
    o={a[0]:a for a in o if t<=a[0]<t+86400}
    s=sum(a[5] for a in o.values()); ult=o[max(o)][4] if o else None
    return x,str(gg),v[4],s,v[3],ult,len(o)
with ThreadPoolExecutor(4) as ex: ris=list(ex.map(uno,casi))
json.dump(ris,open(D+'/cb_ore.json','w'))
e=[abs(s/v-1) for x,gg,v,s,c,u_,n in ris if v>0]; c=[abs(u_/c-1) for x,gg,v,s,c,u_,n in ris if u_]
print(len(ris),'giorni-moneta; differenza del volume: massima',max(e),'sopra 0,1%:',sum(a>1e-3 for a in e),'| chiusura: massima',max(c),'sopra 0,1%',sum(a>1e-3 for a in c))
print([a for a in ris if a[2]>0 and abs(a[3]/a[2]-1)>1e-3][:10])
'''

LATENZA = r'''"""Quanto ci mette Coinbase a pubblicare una candela chiusa, e se poi la corregge: candele da 1 minuto, 5 minuti e 1 ora in tempo reale (solo orari e volumi)."""
import sys,json,time,urllib.request
D=sys.argv[1]; fine=float(sys.argv[2])
P=['BTC-USD','ETH-USD','LINK-USD','SUSHI-USD','SNX-USD','BAT-USD','ZRX-USD','IOTX-USD']
def get(p,g):
    r=urllib.request.Request(f'https://api.exchange.coinbase.com/products/{p}/candles?granularity={g}',headers={'User-Agent':'ricerca'})
    try:
        with urllib.request.urlopen(r,timeout=10) as h: return {x[0]:x[5] for x in json.load(h)[:20]}
    except Exception as e: return {'err':str(e)}
out=open(D+'/latenza.jsonl','a')
while time.time()<fine:
    now=time.time(); pr=int(now//300*300+300)
    time.sleep(max(0,pr-now+0.5))
    gr=[60,300]+([3600] if pr%3600==0 else [])
    for giro in range(12):
        for p in P:
            for g in gr:
                t=time.time(); c=get(p,g); out.write(json.dumps([p,g,pr,round(t-pr,1),c.get(pr-g),c.get('err')])+'\n'); time.sleep(0.11)
        out.flush()
        if giro>=6: time.sleep(25)
'''

ALTRI = r'''import sys,json,csv,time,urllib.request
from datetime import date,timedelta
D=sys.argv[1]
for x in ('CGLD','WLUNA'):
    r={}; d=date(2020,7,1); al=date(2024,12,31)
    while d<=al:
        f=min(al,d+timedelta(days=249))
        o=json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.exchange.coinbase.com/products/{x}-USD/candles?granularity=86400&start={d}T00:00:00Z&end={f}T00:00:00Z',headers={'User-Agent':'ricerca'}),timeout=30))
        for a in o:
            if a[0]//86400<=(f-date(1970,1,1)).days: r[a[0]]=a
        d=f+timedelta(days=1); time.sleep(.3)
    w=csv.writer(open(f'{D}/altri/{x}.csv','w')); w.writerow(['t','low','high','open','close','volume']); w.writerows(r[k] for k in sorted(r)); print(x,len(r))
'''

if __name__ == "__main__":
    comando = sys.argv.pop(1)
    exec(compile({"scarica": SCARICA, "ore": ORE, "latenza": LATENZA, "altri": ALTRI}[comando], comando, "exec"), {"__name__": "__main__"})
