"""Prova 216: dai documenti filtrati (documenti.jsonl.gz) ai candidati. Uso, dalla radice: python3 stock/ricerca/prova_216/filtra.py"""
import gzip,json,re,collections,pandas as pd
D='stock/ricerca/dati/p216'
R=pd.read_csv(D+'/ricerca.csv')
docs={}
for l in gzip.open(D+'/documenti.jsonl.gz','rt'):
    y=json.loads(l)
    if y['id'] not in docs or y['stato']!='non scaricato': docs[y['id']]=y
print(len(R),len(docs),collections.Counter(d['stato'] for d in docs.values()))
ok=R[R.id.isin([k for k,v in docs.items() if v['stato']=='ok'])].copy()
ok['pezzi']=[docs[i]['pezzi'] for i in ok.id]; ok['inizio']=[docs[i]['inizio'] for i in ok.id]; ok['borse']=[docs[i]['borse'] for i in ok.id]; ok['vicini']=[docs[i]['vicini'] for i in ok.id]; ok['soglie']=[docs[i]['soglie'] for i in ok.id]
print('ok',len(ok),'società',ok.cik.nunique(),'vicini>0',ok[ok.vicini>0].cik.nunique())
P=re.compile(r"\$ ?(\d[\d,]*(?:\.\d+)?)(?: ?\(?[a-z ]{0,20}\)?)? (?:in cash,? )?(?:without interest,? )?(?:per|for each)(?:[ a-z\-\(\)]{0,45}?)share",re.I)
CASH=re.compile(r"(?:fewer|less) than [^.]{0,60}shares",re.I)
def prezzi(t):
    out=[]
    for m in P.finditer(t):
        pre=t[max(m.start()-60,0):m.start()].lower()
        if re.search(r"par value|exercise price|dividend|offering price|conversion price|stated value|liquidation|\bpar\b",pre): continue
        v=float(m.group(1).replace(',',''))
        if v<0.02: continue
        att=t[max(m.start()-500,0):m.end()+300]
        if not re.search(r"cash",att,re.I) or not CASH.search(t[max(m.start()-1500,0):m.end()+1500]): continue
        out.append((v,t[max(m.start()-230,0):m.end()+120]))
    return out
ok['pr']=ok.pezzi.map(prezzi)
c=ok[ok.pr.map(len)>0]
print('documenti',len(c),'società',c.cik.nunique())
def listed(x): return bool(re.search(r"NYSE|New York Stock Exchange|Nasdaq|NASDAQ",x))
L=c.groupby('cik').apply(lambda g: any(listed(b+i+p) for b,i,p in zip(g.borse,g.inizio,g.pezzi)))
print('con borsa nominata',L.sum())
c[c.cik.isin(L[L].index)].to_pickle(D+'/cand.pkl')
c[~c.cik.isin(L[L].index)].to_pickle(D+'/cand_no.pkl')
