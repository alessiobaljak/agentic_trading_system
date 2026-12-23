import sys, time, subprocess, pandas as pd
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T0=time.time(); LIM=58; Q=Path('/tmp/claude-0/s/783908924507/scratchpad/rev4'); OUT=Q/'vint'
days=[l.strip() for l in open(sys.argv[1]) if l.strip()]
assert max(days)<='2024-12-31'
todo=[d for d in days if not (OUT/f'{d}.csv').exists()]
def f(d):
    if time.time()-T0>LIM-16: return None
    c0=(pd.Timestamp(d)-pd.Timedelta(days=1190)).date()
    u=f'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=USEPUINDXD&cosd={c0}&coed={d}&vintage_date={d}'
    r=subprocess.run(['curl','-s','-m','40',u],capture_output=True,text=True).stdout
    if r.startswith('observation_date'): (OUT/f'{d}.csv').write_text(r); return True
    return False
with ThreadPoolExecutor(12) as ex: res=list(ex.map(f,todo))
print('fatti',res.count(True),'falliti',res.count(False),'restano',len(todo)-res.count(True), round(time.time()-T0))
