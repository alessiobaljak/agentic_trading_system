from conti import *
S=s.somma; T_=S(s._scala((zA-zB).fillna(zA))); 
def R_(v): return S(s._scala(PR[v].fillna(0)-zA))
NEU={"AUD":"EURAUD","CAD":"EURCAD","JPY":"EURJPY","NZD":"EURNZD","CHF":"EURCHF"}
def pesi(T=1.0,R=1.0,l=("AUD","CAD","JPY","NZD"),tetto=2.0,sc=.0040):
    w={"EURUSD":quote(T_,"EURUSD",tetto)*T*sc*10/.01*.1}
    for v in l: w[NEU[v]]=-quote(R_(v),NEU[v],tetto)*R/len(l)**.5*sc*10/.01*.1
    return pd.DataFrame(w)
if __name__=="__main__":
    val("T solo",pesi(1,0),soglia=.1); val("R solo",pesi(0,1),soglia=.05); val("T+R",pesi(.7,.7),soglia=.1); val("T+R piu T",pesi(.9,.5),soglia=.1)
    val("R con CHF",pesi(0,1,("AUD","CAD","JPY","NZD","CHF")),soglia=.05)
