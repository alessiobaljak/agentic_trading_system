"""A rifatta da zero, confronto con le serie salvate, esame, parita' delle posizioni."""
from mio import *
import json
D = dati(); H = regole(D); bn, bs, p = bersagli(H); x, i = conto(D, bn, bs, DA, A_)
S = pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_374/serie.csv.gz', index_col=0, parse_dates=True)
c, m = cassa(D, DA, A_), spy(D, DA, A_)
print('giorni', len(x), len(S), 'scarto massimo A', float((x - S['A']).abs().max()), 'SPY', float((m - S['SPY']).abs().max()))
print('A  ', riga(x, c)); print('SPY', riga(m, c)); print({k: round(float(v), 3) for k, v in i.items()})
e = x - c; t, ne = t_rob(e); tt, nt = t_rob(e, tetto=True); print('t', round(t, 3), ne, 'col tetto', round(tt, 3), nt, 'semplice', round(sh(e) * math.sqrt(len(e) / 252), 3), 't65', [round(z, 3) for z in t_rob(e, 65)])
print('prob non fortuna', round(prob(e, ne), 4), 'battere SPY', round(prob(e, ne, sh(m - c)), 4), 'col tetto', round(prob(e, nt, sh(m - c)), 4))
d = x - m; td, nd = t_rob(d); print('differenza: Sharpe', round(sh(d), 3), 't', round(td, 3), nd, 'prob', round(prob(d, nd), 4))
for n, r in (('settimane', 'W'), ('mesi', 'ME')):
    z = (1 + x).resample(r).prod() / (1 + c).resample(r).prod() - 1; print('t su', n, round(z.mean() / z.std() * math.sqrt(len(z)), 3))
mm = (1 + x).resample('ME').prod() - 1; ms = (1 + m).resample('ME').prod() - 1; print('mesi in guadagno', round((mm > 0).mean(), 3), round((ms > 0).mean(), 3), 'peggiore', round(mm.min(), 4), str(mm.idxmin())[:7])
x.to_csv(DATI + 'rev374/mia_A.csv')
