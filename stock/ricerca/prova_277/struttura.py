"""Stampa la struttura (chiavi) dei dati incorporati nelle pagine salvate."""
import sys, re, json, pathlib
DOVE = pathlib.Path('/home/user/agentic_trading_system/stock/ricerca/dati/p277/pagine')
t = (DOVE / sys.argv[1]).read_text(errors='ignore')
if '__NEXT_DATA__' in t:
    d = json.loads(re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', t, re.S).group(1))
    pp = d['props']['pageProps']
    print('pageProps', list(pp)[:20])
    def cerca(o, p, prof=0):
        if prof > 7: return
        if isinstance(o, list) and len(o) >= 50:
            print(p, len(o), list(o[0])[:14] if isinstance(o[0], dict) else str(o[0])[:80])
            if isinstance(o[0], dict): print('  es:', json.dumps(o[0])[:700])
            return
        if isinstance(o, dict):
            for k, v in o.items(): cerca(v, p + '.' + k, prof + 1)
        elif isinstance(o, list):
            for i, v in enumerate(o[:8]): cerca(v, p + f'[{i}]', prof + 1)
    cerca(pp, 'pp')
else:
    d = re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1)
    print(d[:900])
