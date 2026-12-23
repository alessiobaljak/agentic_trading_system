"""Stessi rimescolamenti della prova (seme 155) nel mio conto: coincidono uno per uno?"""
from base import *
z=zeta(netto()); ob=a_T0(quote_v1(z)); rng=np.random.default_rng(155); RIS=R/"prova_155/risultati"
for per,(a,b) in {"2016-2024":P1,"2019-2024":P2}.items():
    i0=CAL.searchsorted(pd.Timestamp(a))-1; T=[i for i in FM if i0<=i<len(CAL)-1]; v=np.array([ob[i] for i in T]); g=pd.read_csv(RIS/f"permutazioni_{per}.csv"); s=[]
    for k in range(1000):
        q=rng.permutation(v)
        if k<25: s.append(ann(conto(dict(zip(T,q)),a,b).x)-g.annuo[k])
    print(per,"decisioni",len(T),"scarto massimo sui primi 25",np.abs(s).max(),"mediana della prova",g.annuo.median(),"V1",ann(conto(ob,a,b).x), "percentile prova",(g.annuo<ann(conto(ob,a,b).x)).mean())
