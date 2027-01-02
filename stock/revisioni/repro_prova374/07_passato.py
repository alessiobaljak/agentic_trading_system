"""A, identica, 2000-2015: rifatta; prezzi d'apertura, contanti prima del 2006, calendario, VIX, debito, confronto con le serie salvate."""
from mio import *
D = dati(); cal = D['cal']; c, m = cassa(D, LDA, LA), spy(D, LDA, LA); H = regole(D, LDA)
S = pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_374/serie_2000_2015.csv.gz', index_col=0, parse_dates=True)
def riga2(x, c=c): return f"{annuo(x)*100:5.2f}% {discesa(x)*100:6.1f}% Sh {sh(x-c):.2f} rossi {sum(v<=0 for v in anni(x).values())} | " + ' '.join(f"{y%100:02d}:{v*100:.1f}" for y, v in anni(x).items())
def gira(H, D=D, **kw): b = bersagli(H); return conto(D, b[0], b[1], LDA, LA, **kw)
x, i = gira(H); print('giorni', len(x), len(S), 'scarto massimo', float((x - S['A']).abs().max()), 'SPY', float((m - S['SPY']).abs().max())); print('A   ', riga2(x)); print('SPY ', riga2(m)); print({k: round(float(v), 3) for k, v in i.items()}); e = x - c; t, ne = t_rob(e); print('t', round(t, 2), 'prob SPY', round(prob(e, ne, sh(m - c)), 3))
q = np.cumprod(1 + x); print('minimo', str(q.idxmin().date()), 'massimo prima', str(q[:q.idxmin()].idxmax().date()))
for k in ORDINE:
    b = bersagli(H, ordine=[z for z in ORDINE if z != k]); print('senza', k, riga2(conto(D, b[0], b[1], LDA, LA)[0]))
print('doppie', riga2(gira(H, k=2)[0])); print('ritardo', riga2(gira(H, ritardo=True)[0]))
# contanti prima del 2006: medie annue dei buoni a 3 mesi (valori tondi, a memoria: 5,8 3,4 1,6 1,0 1,4 3,2)
D2 = dict(D); tv = {2000: 5.8, 2001: 3.4, 2002: 1.6, 2003: 1.0, 2004: 1.4, 2005: 3.2}; D2['cont'] = D['cont'].copy()
for y, v in tv.items(): D2['cont'][cal.year == y] = v / 100 / 252
x2 = gira(H, D2)[0]; c2 = pd.Series(D2['cont'], index=cal).loc[LDA:LA]; print('con i contanti prima del 2006', riga2(x2, c2)); e2 = x2 - c2; print('   oltre gli interessi, composto', {k: round(v * 100, 1) for k, v in anni(e2).items()}, 't', round(t_rob(e2)[0], 2), 'SPY Sharpe', round(sh(m - c2), 2))
print('spese allo 0,1% per lato su tutto il 2000-2015 (ordine di grandezza di allora): ', end='')
import mio; mio.SCARTO = np.array([.001, .001, .001]); print(riga2(gira(H)[0])); mio.SCARTO = np.array([.0002, .0002, .0005])
# dati: apertura
for n in ('spy', 'qqq', 'ief', 'vix'):
    d = D[n].loc['2000':'2015']; cp = d['Close'].shift(1); print(n, 'righe', len(d), 'mancanti rispetto a SPY', len(D['spy'].loc['2000':'2015'].index.difference(d.index)), 'vuoti', int(d[['Open', 'High', 'Low', 'Close']].isna().sum().sum()), 'apertura fuori da min-max', int(((d.Open > d.High * 1.0001) | (d.Open < d.Low * .9999)).sum()), 'chiusura fuori', int(((d.Close > d.High * 1.0001) | (d.Close < d.Low * .9999)).sum()), 'massimo=minimo', int((d.High <= d.Low).sum()), 'apertura = chiusura di ieri', int((d.Open == cp).sum()), 'salti >12%', [str(k.date()) for k in d.index[(d.Close / cp - 1).abs() > .12]][:6] if n != 'vix' else '')
nb = pd.bdate_range('2000-01-03', '2015-12-31').difference(cal); print('giorni feriali senza borsa 2000-2015:', len(nb), 'l anno', dict(pd.Series(nb.year).value_counts().sort_index())); nb2 = pd.bdate_range('2016-01-04', '2024-12-31').difference(cal); print('2016-2024:', len(nb2), dict(pd.Series(nb2.year).value_counts().sort_index()))
print('VIX accesi', round(float(H['VIX'][0][(cal >= LDA) & (cal <= LA)].mean()), 3), 'nel 2016-2024', round(float(H['VIX'][0][cal >= DA].mean()), 3))
# fine mese con chiusure non previste (Sandy)
z = cal[(cal >= '2012-10-22') & (cal <= '2012-11-02')]; print([(str(d.date()), H['88'][0][cal.get_loc(d)]) for d in z])
