# grandi entrate nei fondi sull'oro e yen nei giorni dopo: regge cambiando soglia, tenuta, fondo, valuta?
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from r61 import *
def riga4(nome,x,n): print(f"{nome:34s} eventi {n:4d} | 08-15 {sh(x,'2008','2015'):5.2f} 16-20 {sh(x,'2016','2020'):5.2f} 08-20 {sh(x,'2008','2020'):5.2f} |"," ".join(f"{v:4.1f}" for v in anni(x["2008":])))
Yc=dict(Yb); Yc["CHFJPY"]=vo(rr.CHF-rr.JPY).clip(-6,6).fillna(0); Yc["GBPJPY"]=vo(rr.GBP-rr.JPY).clip(-6,6).fillna(0)
oro=s.tipico(["GLD","IAU"])
if __name__=="__main__":
    for so in (1.0,1.5,2.0,2.5,3.0): riga4(f"oro JPY soglia {so} 3 giorni",*misura(oro,Yc["JPY"],so,3))
    for ti in (1,2,4,5,7,10): riga4(f"oro JPY soglia 2, {ti} giorni",*misura(oro,Yc["JPY"],2.0,ti))
    for n,l in (("GLD",["GLD"]),("IAU",["IAU"]),("SLV",["SLV"]),("TLT",["TLT"]),("TLT IEF SHY",["TLT","IEF","SHY"])): riga4(f"{n} JPY soglia 2 3 giorni",*misura(s.tipico(l),Yc["JPY"],2.0,3))
    for v in ("CHF","EUR","AUD","dollaro","AUDJPY","EURJPY","GBPJPY","CHFJPY"): riga4(f"oro {v} soglia 2 3 giorni",*misura(oro,Yc[v],2.0,3))
    k=b.noti(oro.dropna(),rr.index); riga4("solo entrate",*misura(oro.clip(lower=0),Yc["JPY"],2.0,3)); riga4("solo uscite",*misura(oro.clip(upper=0),Yc["JPY"],2.0,3))
    og=b.fondi()[0]["GLD"].pct_change(fill_method=None); z=og/og.rolling(500,min_periods=120).std(); riga4("prezzo dell'oro al posto del flusso",*misura(z,Yc["JPY"],2.0,3)); riga4("prezzo dell'oro, soglia 1,5",*misura(z,Yc["JPY"],1.5,3))
