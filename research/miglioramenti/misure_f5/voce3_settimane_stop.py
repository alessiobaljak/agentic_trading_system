"""Voce 3 del piano F5: le settimane degli stop di F5 al 300% (sviluppo 2021-2024) e cosa avrebbe fatto F5 neutra.
Fonti: risultati_centosettantaquattresima/settimane_A_senza_stop.csv.gz (F5 300%, a limite), settimane_F5_senza_stop (200%),
risultati_ventiquattresima/settimane_F5N.csv.gz e settimane_F5.csv.gz (prova 24/86, F5 neutra e F5 a 200%).
F5 neutra al 300% = 1,5 x la neutra a 200% (approssimazione: spese non riscalate). Solo chiusure di fine settimana, niente ore."""
import pandas as pd, numpy as np, datetime as dt
P='/home/user/agentic_trading_system/research/programma7/'
def ld(f): 
    s=pd.read_csv(P+f,index_col=0)['netto']; s.index=[dt.date(1970,1,1)+dt.timedelta(int(i)) for i in s.index]; return s
A=ld('risultati_centosettantaquattresima/settimane_A_senza_stop.csv.gz')
F=ld('risultati_centosettantaquattresima/settimane_F5_senza_stop.csv.gz')
N=ld('risultati_ventiquattresima/settimane_F5N.csv.gz'); F24=ld('risultati_ventiquattresima/settimane_F5.csv.gz')
fine=dt.date(2024,12,31)
idx=[d for d in A.index if dt.date(2021,1,4)<=d<=fine and d in N.index and d in F24.index]
A=A[idx];N=N[idx];F24=F24[idx];F=F[idx]
print('settimane',len(idx),'| F5 200% 174 contro F5 24: differenza massima',round(float((F-F24).abs().max()),4),'(se grande, le serie non sono la stessa)')
N3=1.5*N; F3=1.5*F24
def dd(s):
    e=(1+s).cumprod(); return e/e.cummax()-1
def stops(s,soglia=-0.35):
    e=1.0;pk=1.0;n=[];fuori=False;i=0
    for d,r in s.items():
        if fuori: fuori=False; e=pk*0+e; continue   # settimana fuori dopo lo stop
        e*=1+r;pk=max(pk,e)
        if e/pk-1<=soglia: n.append(d);fuori=True;pk=e   # dopo lo stop si riparte dal conto attuale
    return n
for nome,s in (('F5 300% (174)',A),('F5 a 1,5x di 24',F3),('F5N 300%',N3)):
    d=dd(s); print(f'{nome:16s} composto {100*((1+s).prod()-1):7.0f}%  discesa fine settimana {100*d.min():6.1f}%  settimana peggiore {100*s.min():6.1f}%  stop (chiusure, -35%) {len(stops(s))}')
peg=A.nsmallest(10).index
print('10 settimane peggiori di F5 300%: data, F5 300%, F5N 300%, Bitcoin non qui')
rows=[]
for d in sorted(peg): rows.append((d,A[d],N3[d])); print(d,f'{100*A[d]:7.1f}%',f'{100*N3[d]:7.1f}%')
print('peggiori 10: media F5 300%',round(100*A[peg].mean(),1),'F5N',round(100*N3[peg].mean(),1))
pd.DataFrame({'F5_300':A,'F5N_300_approx':N3,'F5_200_prova24':F24,'F5N_200_prova24':N}).to_csv(P.replace('programma7/','miglioramenti/misure_f5/')+'voce3_serie_sviluppo.csv')
