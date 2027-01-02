# quanto spesso una ricetta con un certo valore vero supera le condizioni sui quattro anni di giudizio: blocchi di 40 giorni ripescati
import numpy as np, pandas as pd, math
from scipy import stats
from forex.ricerca import esame
from forex.ricerca.prova_087 import ricette as r
rng=np.random.default_rng(87)
for n in (1,2,3):
    y=pd.read_csv(r.CARTELLA/f"serie_ricetta_{n}.csv",index_col=0,parse_dates=True).netto.to_numpy(); s=y.std(); o=[]
    for v in (0.0,.4,.7,1.0,1.2):
        x=y-y.mean()+v*s/260**.5; ok=tutti=p95=0; M=1500
        for _ in range(M):
            i=rng.integers(0,len(x)-40,26); z=np.concatenate([x[k:k+40] for k in i]); a=z.reshape(4,260); su=bool((np.prod(1+a,axis=1)>1).all() and (a.sum(1)>0).all())
            h=z.mean()/z.std(ddof=1); e=esame.giorni_efficaci(z); d=math.sqrt(max(1e-12,1-stats.skew(z)*h+(stats.kurtosis(z)+2)/4*h*h)); q=stats.norm.cdf(h*math.sqrt(e-1)/d)>=.95; tutti+=su; p95+=q; ok+=su and q
        o.append(f"{v}: anni {tutti/M:.2f} prob {p95/M:.2f} insieme {ok/M:.2f}")
    print(n," | ".join(o))
