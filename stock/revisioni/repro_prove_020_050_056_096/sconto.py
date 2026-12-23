from base import *
import json,sys
sys.path.insert(0,'/home/user/agentic_trading_system')
from stock.ricerca.prova_018 import conto as K
P=pd.read_csv(Q+'ser.csv',index_col=0,parse_dates=True)
v=pd.read_csv(R+'prova_020/varianti.csv'); v=v[v.esito.astype(str).str.contains('calcolata|promett|candid',case=False)|v.sharpe.notna()]; print('20 righe',len(v),'dispersione',pd.to_numeric(v.sharpe,errors='coerce').std())
sh20=pd.to_numeric(v.sharpe,errors='coerce').dropna().tolist()
import inspect; print(inspect.signature(K.sharpe_corretto),inspect.signature(K.soglia_sharpe),inspect.signature(K.v_simmetrica))
def riga(n,x,prove,N,note=''):
    m=mis(x,C,r); mz=mis(x,None,r); ne=min(m['neff'],m['n']); nz=min(mz['neff'],mz['n'])
    a=K.sharpe_corretto(mz['sh'],int(round(mz['neff'])),mz['sk'],mz['ku'],prove,N); b=K.sharpe_corretto(m['sh'],int(round(m['neff'])),m['sk'],m['ku'],prove,N); c=K.sharpe_corretto(m['sh'],int(round(ne)),m['sk'],m['ku'],prove,N)
    print(f'  {n} N={N} soglia {K.soglia_sharpe(prove,N):.2f} | senza togliere i contanti Sh {mz["sh"]:.2f} p {a:.2f} | oltre i contanti Sh {m["sh"]:.2f} p {b:.2f} (con tetto {c:.2f}) {note}')
for N in (556,320,64,10): riga('20',P['20'],sh20,N)
prec=[]
for p in ('034','036','040','041','042'): prec+=[m['sharpe'] for m in json.load(open(R+f'prova_{p}/risultati/risultati.json'))['varianti'].values()]
m50=[m['sharpe'] for m in json.load(open(R+'prova_050/risultati/risultati.json'))['varianti'].values()]
for N in (44,11): riga('50',P['50'],prec+m50,N)
m56=[x['sharpe'] for x in json.load(open(R+'prova_056/risultati/varianti.json'))]
for N in (8,): riga('56',P['56'].dropna(),[s for i,s in enumerate(m56) if i!=3],N,'V senza la 4 (come la prova)'); riga('56',P['56'].dropna(),m56,N,'V con tutte')
for N in (44+8,): riga('56 nella famiglia VIX',P['56'].dropna(),prec+m50+m56,N)
m96=[x['sharpe'] for x in json.load(open(R+'prova_096/risultati/risultati.json'))['risultati'].values()]; print(m96)
for N in (10,6,95): riga('96',P['96'],m96,N)
# tutte: quante versioni in tutto
