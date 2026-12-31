"""Guarda com'e' fatta una pagina salvata: titolo, date, blocchi di dati."""
import sys, re, pathlib
DOVE = pathlib.Path('/home/user/agentic_trading_system/stock/ricerca/dati/p277/pagine')
for n in sys.argv[1:]:
    t = (DOVE / n).read_text(errors='ignore')
    print(n, len(t))
    print(' titolo:', (re.findall(r'<title>(.*?)</title>', t, re.S) or ['-'])[0][:120])
    print(' script:', [(m[0][:60], len(m[1])) for m in re.findall(r'<script([^>]*)>(.*?)</script>', t, re.S) if len(m[1]) > 20000])
    print(' date:', sorted(set(re.findall(r'"date(?:Published|Modified|Created)"\s*:\s*"([^"]{10})', t)))[:5])
    print(' rank:', len(re.findall(r'"rank"', t, re.I)), ' Wegmans:', t.count('Wegmans'), ' Salesforce:', t.count('Salesforce'), ' Hilton:', t.count('Hilton'))
