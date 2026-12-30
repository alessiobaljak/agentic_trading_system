import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/agentic_trading_system/stock/revisioni/repro_prova224']
from mio import *
cal,P=prezzi(); H,_=posizioni(cal,P); C=Conto(cal,P); idx=cal[C.i0:]; c=pd.Series(C.c,index=cal)[idx]; spy=P['SPY'].AC.pct_change()[idx]
f=lambda x:{a:round(float(v),3) for a,v in mis(x,c).items()}
for fondo in (['60','61','96','153','VIX'],['50','60','61','96','153','VIX']):
    A={**{k:1/len(fondo) for k in fondo},**{k:1/3 for k in ('20','35','88')}}; n=len(fondo)+3; U={k:1/n for k in fondo+['20','35','88']}
    for nome,q in (('A ridotta',A),('U ridotta',U)): N,G=quote(q)(H); print(len(fondo),nome,f(C.gira(N,G,C.molt(N,G))[0]))
# A portata alla discesa della VIX
N,G=quote(QA)(H); m=C.molt(N,G); v=mis(C.gira(*H['VIX'],tetto=None)[0])['discesa']; lo,hi=.3,1.2
for _ in range(25): me=(lo+hi)/2; d=mis(C.gira(N,G,m*me)[0])['discesa']; lo,hi=(me,hi) if d>=v else (lo,me)
print('A per %.3f'%lo,f(C.gira(N,G,m*lo)[0]))
# sessanta: scalette del rapporto conto/margine anche a fine seduta
x,r=C.gira(N,G,m); print(r['min_marg'])
# solo aggiunta: fondo da solo (senza turni) e turni da soli
F={k:1/8 for k in UNDICI if k not in ('20','35','88')}; N2,G2=quote(F)(H); print('solo fondo',f(C.gira(N2,G2,C.molt(N2,G2))[0]),'m=1',f(C.gira(N2,G2)[0]))
T={k:1/3 for k in ('20','35','88')}; N3,G3=quote(T)(H); print('solo turni m=1',f(C.gira(N3,G3)[0]))
# 2020 fuori del tutto
k=idx.year!=2020
X=C.gira(N,G,m)[0]; Nu,Gu=quote(QU)(H); U=C.gira(Nu,Gu,C.molt(Nu,Gu))[0]; V=C.gira(*H['VIX'],tetto=None)[0]
g=lambda x:{a:round(float(v),3) for a,v in mis(x[k],c[k]).items()}
print('senza il 2020 A',g(X),'U',g(U),'VIX',g(V),'SPY',g(spy))
e=(abs(N*m[:,None]).sum(1)>1.9)[C.i0:], (abs(G*m[:,None]).sum(1)>1.9)[C.i0:]; print('giorni con il tetto attivo: notte',int(e[0].sum()),'seduta',int(e[1].sum()),'su',len(idx)); L=np.maximum(N*m[:,None],0).sum(1)[C.i0:]; print('notti a debito',round(float((L>1).mean()),2),'lorda notte oltre 1,5',round(float((abs(N*m[:,None]).sum(1)[C.i0:]>1.5).mean()),2))
