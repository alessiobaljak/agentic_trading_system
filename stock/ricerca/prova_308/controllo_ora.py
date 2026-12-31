import re, pandas as pd
from stock.ricerca.prova_308.comune import chiedi
from stock.ricerca.prova_308.dati import depositi
c=pd.read_csv('/home/user/agentic_trading_system/stock/ricerca/dati/p308/candidati.csv').sample(12,random_state=1)
for x in c.itertuples():
    D={d[0]:d for d in depositi(x.cik)}
    a=D.get(x.adsh)
    r=chiedi(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.adsh.replace('-','')}/{x.adsh}-index.htm")
    m=re.search(r'Accepted</div>\s*<div class="info">([^<]+)',r.text)
    ny=pd.Timestamp(a[3]).tz_convert('America/New_York') if a else None
    print(x.cik,x.g,'json',a[3] if a else None,'NY',str(ny)[:19],'indice',m.group(1) if m else None)
