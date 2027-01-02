"""Spese doppie, ritardo, soglia, tetto, precedenze, parametri, senza ciascuna, giorni migliori, confronti di esposizione."""
from mio import *
import itertools, sys
D = dati(); H = regole(D); bn, bs, p = bersagli(H); c, m = cassa(D, DA, A_), spy(D, DA, A_)
def r(n, x): print(f'{n:34s}', riga(x, c), f'| t {t_rob(x-c)[0]:.2f}/{t_rob(x-c,tetto=True)[0]:.2f}')
def fa(n, H=H, tetto=1.9, ordine=ORDINE, quote=None, **kw): b = bersagli(H, tetto, ordine, quote); x, i = conto(D, b[0], b[1], DA, A_, **kw); r(n, x); return x, i
cosa = sys.argv[1]
x0, _ = fa('A')
if cosa == '1':
    fa('spese doppie', k=2); fa('spese per 1,5', k=1.5); fa('ritardo un giorno', ritardo=True); fa('spese doppie e ritardo', k=2, ritardo=True)
    fa('debito dal regolamento (un giorno dopo)', giorno_extra=True); fa('senza interessi sui contanti', cont=False); fa('debito 8%', deb=0.08); fa('conto da 2.000 $', cap=2000); fa('conto da 100.000 $', cap=100000)
    for b in (0.0, 0.03, 0.04, 0.045, 0.055, 0.06, 0.07, 0.10, 0.20): fa(f'soglia {b}', banda=b)
    for t in (1.0, 1.25, 1.5, 1.7, 1.8, 1.85, 1.95, 2.0): fa(f'tetto {t}', tetto=t, sopra=t + 0.05)
elif cosa == '2':
    for o in itertools.permutations(ORDINE): fa('ordine ' + ' '.join(o), ordine=list(o))
elif cosa == '3':
    for k in ORDINE: fa('senza ' + k, ordine=[z for z in ORDINE if z != k])
    for k in ORDINE: fa('solo ' + k, ordine=[k])
    for a, b in itertools.combinations(ORDINE, 2): fa(f'solo {a} e {b}', ordine=[a, b])
elif cosa == '4':
    for R in (5, 8, 9, 11, 12, 15, 21): fa(f'VIX R={R}', regole(D, R=R))
    for s in (0.05, 0.08, 0.09, 0.11, 0.12, 0.15, 0.2): fa(f'IBS {s}', regole(D, ibs=s))
    for s in (1, 3, 4): fa(f'35 tenuta {s}', regole(D, tieni=s))
    for s in (3, 4, 6, 7): fa(f'feste prima {s}', regole(D, prima=s))
    for s in (3, 4, 6, 7): fa(f'feste dopo {s}', regole(D, dopo=s))
    for s in (1, 2, 4, 5): fa(f'88 k={s}', regole(D, k=s))
