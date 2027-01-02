from lib import *
from r2 import z
from forex.ricerca.prova_087 import segnali as s
F,P=b.dollari_e_patrimonio(); nav,q=b.fondi(); f,p=s.per_valuta(); r,_=R(); rb,pb=RB()
def pnl(w,rr): x=(w*rr[w.columns]).sum(axis=1); return x
def mostra(nome,fn):
    a=fn(rb.loc["2003":"2015"]); c=fn(r.loc["2016":"2020"]); ann=pd.concat([anni(a),anni(c)]); print(f"{nome:26s} 03-15 {sh(a):5.2f} 16-20 {sh(c):5.2f} |"," ".join(f"{v:5.1f}" for v in ann),f"| vol {c.std()*260**.5*100:.1f}"); return c
n1=lambda c:(f[c]>0).astype(float)-(f[c]<0).astype(float)
def comp(c,kind):
    Z=lambda x:(x/x.rolling(750,min_periods=250).std()).clip(-3,3)
    if kind=="lento": return sum(Z(x) for x in (s.rapporto(f,p,126)[c],s.rapporto(f,p,250)[c],n1(c).rolling(126).sum(),n1(c).rolling(250).sum()))/4
    if kind=="veloce": return Z(s.rapporto(f,p,1)[c])
    if kind=="medio": return sum(Z(x) for x in (s.rapporto(f,p,42)[c],s.rapporto(f,p,63)[c],n1(c).rolling(63).sum()))/3
if __name__=="__main__":
    print(" "*50+"|"," ".join(f"{y%100:5d}" for y in range(2003,2021)))
    for nome,cols in (("G9",G9),("V16",V16),("G9+MXN ZAR PLN SGD",G9+["MXN","ZAR","PLN","SGD"])):
        cols=[c for c in cols if c in f]
        for k in ("lento","medio","veloce"):
            x=comp(cols,k); mostra(f"XS {nome[:8]} {k}",lambda rr:pnl(xs(b.noti(x,rr.index)),rr)); mostra(f"TS {nome[:8]} {k}",lambda rr:pnl((b.noti(x,rr.index).clip(-2,2).fillna(0)/len(cols)),rr))
            m=x.mean(axis=1); mostra(f"USD {nome[:8]} {k}",lambda rr:pnl(pd.DataFrame({c:b.noti(m,rr.index).clip(-2,2).fillna(0)/len(cols) for c in cols}),rr))
