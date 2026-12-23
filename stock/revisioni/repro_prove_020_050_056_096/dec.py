import pandas as pd
s=pd.read_csv('/home/user/agentic_trading_system/stock/ricerca/dati/SPY.csv',index_col=0,parse_dates=True); s=s[s.index<='2024-12-31']
b=s.index; out=[]
for f in pd.date_range('2016-01-04','2024-12-31',freq='W-FRI'):
    d=b[b.searchsorted(f,side='right')-1]
    if d>=pd.Timestamp('2016-01-04') and (not out or d!=out[-1]): out.append(d)
open('/tmp/claude-0/s/783908924507/scratchpad/rev4/ven.txt','w').write('\n'.join(str(d.date()) for d in out)); print(len(out),out[0],out[-1])
