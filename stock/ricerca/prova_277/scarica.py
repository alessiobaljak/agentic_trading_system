"""Scarica pagine pubbliche (una alla volta, al massimo 1 al secondo) in ricerca/dati/p277/pagine/."""
import sys, time, pathlib, hashlib, requests

DOVE = pathlib.Path('/home/user/agentic_trading_system/stock/ricerca/dati/p277/pagine')
UA = {'User-Agent': 'ricerca-azioni contatto@example.com'}

def scarica(url, nome=None):
    DOVE.mkdir(parents=True, exist_ok=True)
    f = DOVE / (nome or hashlib.sha1(url.encode()).hexdigest()[:16] + '.html')
    if f.exists():
        return f, 200
    time.sleep(2)
    try:
        r = requests.get(url, headers=UA, timeout=40)
    except Exception as e:
        print('errore', type(e).__name__, url)
        return None, 0
    if r.status_code != 200:
        return None, r.status_code
    f.write_bytes(r.content)
    return f, 200

if __name__ == '__main__':
    for u in sys.argv[1:]:
        f, c = scarica(u)
        print(c, f.name if f else '-', f.stat().st_size if f else 0, u[:90])
