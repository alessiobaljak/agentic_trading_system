"""Uso: python3 -m stock.ricerca.prova_159.verifica_ricerca (ripetere finche' arriva a 24).
Verifica della ricerca: per 24 non trovati a caso, TUTTI i documenti di TUTTI gli 8-K della finestra (elenco di data.sec.gov)."""
import json,re,warnings,time,sys,random,pandas as pd
warnings.filterwarnings('ignore')
from stock.ricerca.prova_159 import controllo_date as c, eventi as E
P=str(c.RIS/'verifica_ricerca.json')
cal=E.spy().index
d=c.campione(); K={(r.simbolo,str(r.P.date())):r for r in d.itertuples()}
rows=[json.loads(l) for l in open(c.GREZZI)]
nt=[x for x in rows if x['esito']=='non trovato']
random.Random(159).shuffle(nt)
try: fatti=json.load(open(P))
except Exception: fatti={}
c._fine[0]=time.time()+38
def sub(cik):
    j=c.prendi(f'https://data.sec.gov/submissions/CIK{cik:010d}.json').json()
    bl=[j['filings']['recent']]
    for f in j['filings']['files']:
        if f['filingTo']>='2019-12-01' and f['filingFrom']<='2024-12-31': bl.append(c.prendi('https://data.sec.gov/submissions/'+f['name']).json())
    return [(b['form'][i],b['filingDate'][i],b['accessionNumber'][i]) for b in bl for i in range(len(b['form']))]
try:
    for x in nt[:24]:
        k=x['simbolo']+x['P']
        if k in fatti: continue
        r=K[(x['simbolo'],x['P'])]; cik=int(x['cik'])
        da,a=str((r.P-pd.Timedelta(days=100)).date()),str(r.P_meno2.date())
        acc=[(f,g,n) for f,g,n in sub(cik) if f.startswith('8-K') and da<=g<=a]
        esiti=[];ndoc=0
        for f,g,n in acc:
            base=f'https://www.sec.gov/Archives/edgar/data/{cik}/{n.replace("-","")}/'
            idx=c.prendi(base+'index.json').json()['directory']['item']
            for it in idx:
                nome=it['name']
                if not nome.lower().endswith(('.htm','.txt')) or nome.startswith(n) or re.match(r'R\d+\.htm',nome) or 'index' in nome: continue
                t=c.testo({'cik':cik,'adsh':n,'file':nome}); ndoc+=1
                for dd,fr in c.date_di_pagamento(t,pd.Timestamp(g)):
                    if abs((dd-r.P).days)<=30: esiti.append((str(dd.date()),fr[60:260]))
        fatti[k]={'n8k':len(acc),'ndoc':ndoc,'date':esiti[:4],'cercati':x['documenti_cercati']}
        json.dump(fatti,open(P,'w'))
except c.Scaduto: pass
print(len(fatti),'di 24; con data',sum(bool(v['date']) for v in fatti.values()))
if len(fatti)>=24:
    for k,v in fatti.items():
        if v['date']: print(k,v['n8k'],v['ndoc'],v['date'][0][0],v['date'][0][1][:170])
