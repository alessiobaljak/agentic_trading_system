import warnings; warnings.filterwarnings("ignore")
import sys, time, subprocess, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T0=time.time(); OUT=Path('/tmp/claude-0/s/783908924507/scratchpad/vint')
w=pd.read_csv('/home/user/agentic_trading_system/stock/ricerca/prova_056/risultati/pesi_per_ordine.csv',index_col=0)
days=[d for d in w.index if d<='2024-12-31']; todo=[d for d in days if not (OUT/f'{d}.csv').exists()]
def f(d):
    if time.time()-T0>float(sys.argv[1]): return None
    c0=(pd.Timestamp(d)-pd.Timedelta(days=1190)).date()
    u=f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=USEPUINDXD&cosd={c0}&coed={d}&vintage_date={d}'
    r=subprocess.run(['curl','-s','-m','40',u],capture_output=True,text=True).stdout
    if r.startswith('observation_date'): (OUT/f'{d}.csv').write_text(r); return True
    return False
with ThreadPoolExecutor(12) as ex: res=list(ex.map(f,todo))
print('totale',len(days),'fatti',res.count(True),'falliti',res.count(False),'restano',len(todo)-res.count(True),round(time.time()-T0))
