"""A come la farebbe la macchina: ordini alle 9:35 e 15:50, finestra di Natale 2024 aperta, calendario vero, interessi dal regolamento; esame intero con il file ufficiale."""
import sys; sys.path.insert(0, '/home/user/agentic_trading_system')
from mio import *
src = open('04_orari.py').read().split("uno = np.ones((T, 3))")[0]; exec(src.split('"""', 2)[2])
from stock.ricerca.prova_001 import esame as E; from stock.ricerca.giudizio import giudizio
fo, fc = rap('0935', 'O'), rap('1550', 'C'); H0 = H
q = r_feste(D, LDA)[0].copy(); q[cal.searchsorted(pd.Timestamp('2024-12-18')):] = 1; Hv = H | {'20': (q, q)}
def es(n, x):
    e = E.esame(x, confronto=m, contanti=c, sharpe_versioni=[E.sharpe(x - c), 1.032, 1.002], n_versioni=3); g = giudizio(e); d = E.esame(x - m, sharpe_versioni=[E.sharpe(x - m), .76, .5], n_versioni=3)
    print(f'{n:44s}', riga(x, c), '|', g['scritta'], '| t', round(e['in_vigore']['t_robusto'], 2), 'p SPY', round(e['confronto_spy']['probabilita_di_battere_lo_spy'], 3), 'p differenza', round(d['esame']['sconto']['probabilita'], 3))
b = bersagli(H); es('A della prova', conto(D, *b[:2], DA, A_)[0])
b = bersagli(Hv); es('bordi del calendario corretti', conto(D, *b[:2], DA, A_)[0])
x, i = conto(D, *b[:2], DA, A_, fc=fc, fo=fo, giorno_extra=True); es('come la farebbe la macchina', x); print({k: round(float(v), 3) for k, v in i.items()})
es('... spese doppie', conto(D, *b[:2], DA, A_, fc=fc, fo=fo, giorno_extra=True, k=2)[0]); es('... un giorno di ritardo', conto(D, *b[:2], DA, A_, fc=fc, fo=fo, giorno_extra=True, ritardo=True)[0])
pv = D['vix']['Close'].reindex(cal) ** 2 - (D['spy']['AdjClose'].pct_change().rolling(10).std() * math.sqrt(252) * 100) ** 2
print('premio del 12/3/2020 (VIX^2 meno varianza):', round(pv[pd.Timestamp('2020-03-12')], 1), 'VIX', round(D['vix']['Close'][pd.Timestamp('2020-03-12')], 2))
t = cal.get_loc(pd.Timestamp('2020-03-16')); z = H['VIX'][0].copy(); z[t] = 1; b = bersagli(H | {'VIX': (z, z)}); es('con il solo 16/3/2020 acceso', conto(D, *b[:2], DA, A_)[0])
