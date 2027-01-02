"""Confronta i file del rilancio (r08) con quelli salvati dalla prova."""
import json, filecmp
A, B = '/home/user/agentic_trading_system/stock/insieme/risultati_346/', '/home/user/agentic_trading_system/stock/ricerca/dati/rev346/rilancio/'
def giro(x, y, p=''):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y)): giro(x.get(k), y.get(k), p + '/' + k)
    elif isinstance(x, float) and isinstance(y, float):
        if abs(x - y) > 1e-9: print(p, x, y)
    elif x != y: print(p, str(x)[:100], '->', str(y)[:110])
for f in ('lettura.json', 'lettura_un_centesimo.json', 'info.json'): print(f); giro(json.load(open(A + f)), json.load(open(B + f)))
print('per_anno identico', filecmp.cmp(A + 'per_anno.csv', B + 'per_anno.csv', shallow=False))
