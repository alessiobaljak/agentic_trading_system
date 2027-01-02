"""Scarica robots.txt e i dati trimestrali dei moduli 3, 4, 5 (SEC), una richiesta ogni 2 secondi."""
import os, sys, time, urllib.request

D = '/home/user/agentic_trading_system/stock/ricerca/dati/p358/tmp/zip'
os.makedirs(D, exist_ok=True)
UA = {'User-Agent': 'ricerca-azioni contatto@example.com'}


def prendi(url, nome):
    p = os.path.join(D, nome)
    if os.path.exists(p):
        return p
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120)
    b = r.read()
    open(p, 'wb').write(b)
    time.sleep(2)
    return p


r = prendi('https://www.sec.gov/robots.txt', 'robots.txt')
righe = open(r).read().split('\n')
print('robots: righe', len(righe), '| Disallow con files/structureddata:', [x for x in righe if 'structureddata' in x])
for q in sys.argv[1:]:
    p = prendi(f'https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{q}_form345.zip', q + '.zip')
    print(q, os.path.getsize(p) // 1000000, 'MB')
