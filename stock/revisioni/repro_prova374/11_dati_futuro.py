"""Dati 2016-2024, prova del taglio (nessun futuro), mezze giornate, giorni in cui le fonti danno un segnale diverso, segnali scorsi, date della discesa."""
from mio import *
import mio
D = dati(); H = regole(D); cal = D['cal']; c, m = cassa(D, DA, A_), spy(D, DA, A_); bn, bs, p = bersagli(H); x, _ = conto(D, bn, bs, DA, A_)
def alp(s, t='all'): d = pd.read_csv(DATI + f'alpaca_{s}_1Day_2016-01-01_2024-12-31_{t}.csv.gz', index_col=0); d.index = pd.to_datetime(d.index.astype(str).str[:10]); d.columns = [k.capitalize() for k in d.columns]; return d[d.index <= FINE]
for s, n in (('SPY', 'spy'), ('QQQ', 'qqq'), ('IEF', 'ief')):
    d = D[n].loc['2016':]; f = DATI + f'alpaca_{s}_1Day_2016-01-01_2024-12-31_raw.csv.gz'; import os
    tipo = 'raw' if os.path.exists(f) else 'all'; a = alp(s, tipo).reindex(d.index); r = lambda q: (q / q.shift(1) - 1)
    print(s, 'righe', len(d), 'doppie', int(d.index.duplicated().sum()), 'weekend', int((d.index.weekday > 4).sum()), 'vuoti', int(d[['Open', 'High', 'Low', 'Close']].isna().sum().sum()), 'barre Alpaca mancanti', int(a['Close'].isna().sum()), tipo, 'chiusura giorno su giorno: differenze oltre 0,1% con Alpaca', int(((r(d['AdjClose'] if tipo == 'all' else d['Close']) - r(a['Close'])).abs() > .001).sum()), 'oltre 0,5%', int(((r(d['AdjClose'] if tipo == 'all' else d['Close']) - r(a['Close'])).abs() > .005).sum()), 'apertura', int(((d['Open'] / d['Close'] - a['Open'] / a['Close']).abs() > .005).sum()))
v = D['vix'].loc['2016':]; print('VIX mancanti rispetto allo SPY', len(cal[cal >= DA].difference(v.index)), 'min', v.Close.min(), 'max', v.Close.max(), 'correlazione con lo SPY nello stesso giorno', round(v.Close.pct_change().corr(D['spy']['AdjClose'].pct_change()), 2), 'DTB3 ultimo', D['cont'][-1] * 25200)
# taglio: rifaccio le posizioni con i dati fino al giorno g: la decisione presa a g (chiusura: notte g+1) e all'apertura di g dev'essere la stessa
g = np.random.default_rng(1); prove = sorted(g.choice(np.arange(cal.searchsorted(DA) + 30, len(cal) - 8), 150, replace=False)); err = {k: 0 for k in ORDINE}
for t in prove:
    Z = {k: (v[v.index <= cal[t]] if hasattr(v, 'index') and k in ('spy', 'qqq', 'ief', 'vix') else v) for k, v in D.items()}; Z['cal'] = cal[:t + 1]
    # alla chiusura di t la prova decide la quota di t+1 con VIX e SPY fino a t-1; all'apertura di t+1 il QQQ fino a t
    a = Z['spy']['AdjClose']; r = a / a.shift(1) - 1; re = r.iloc[t - 10:t].std(ddof=1) * math.sqrt(252) * 100; err['VIX'] += int((Z['vix']['Close'].iloc[:].reindex(a.index).iloc[t - 1] ** 2 - re ** 2 > 0) != bool(H['VIX'][0][t + 1]))
    q = r_nasdaq(Z); err['35'] += int(q[1][t] != H['35'][1][t]) + int(q[0][t] != H['35'][0][t])
    qq = D['qqq'].iloc[:]; h, l, cc = (D['qqq'].reindex(cal)[k].to_numpy(float) for k in ('High', 'Low', 'Close'))
    entra = H['35'][1][t + 1] == 1 and H['35'][0][t + 1] == 0; err['35'] += int(entra and not ((cc[t] - l[t]) / (h[t] - l[t]) < .1))
print('prova del taglio su 150 giorni: decisioni diverse', {k: err[k] for k in ('VIX', '35')}, '(20 e 88: solo calendario)')
# mezze giornate
MZ = pd.to_datetime('2016-11-25 2017-07-03 2017-11-24 2018-07-03 2018-11-23 2018-12-24 2019-07-03 2019-11-29 2019-12-24 2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24'.split())
k = [(str(d.date()), bn[cal.get_loc(d) + 1].round(2).tolist()) for d in MZ if cal.get_loc(d) + 1 < len(cal) and np.abs(bn[cal.get_loc(d) + 1] - bs[cal.get_loc(d)]).max() > 1e-9]; print('mezze giornate (chiusura alle 13) con ordini alla chiusura:', len(k), 'su', len(MZ), k[:6])
b2 = bn.copy(); 
for d in MZ:
    t = cal.get_loc(d)
    if t + 1 < len(cal): b2[t + 1] = bs[t]
bs2 = bs.copy(); print('se nelle mezze giornate non si ordina alla chiusura (si recupera alla prima apertura):', riga(conto(D, b2, bs, DA, A_)[0], c))
# segnali diversi fra le fonti
q, s = alp('QQQ'), alp('SPY'); S2 = D['spy'].copy(); S2.loc[s.index, 'AdjClose'] = s['Close'] * (S2['AdjClose'].loc[s.index[0]] / s['Close'].iloc[0]); D3 = dict(D); D3['spy'] = S2; h3 = r_vix(D3); w = np.flatnonzero(h3[0] != H['VIX'][0]); print('VIX: giorni con quota diversa usando le chiusure di Alpaca', [(str(cal[t].date()), int(H['VIX'][0][t]), int(h3[0][t]), round(float(C_) * 100, 1)) for t, C_ in ((t, D['C'][t, 0] / D['C'][t - 1, 0] - 1) for t in w)])
pv = (D['vix']['Close'].reindex(cal) ** 2 - ((D['spy']['AdjClose'].pct_change().rolling(10).std() * math.sqrt(252) * 100) ** 2)).loc[DA:]; print('giorni con premio a meno di 20 da zero (VIX^2):', int((pv.abs() < 20).sum()), 'su', len(pv))
e = np.cumprod(1 + x); dd = e / e.cummax() - 1; t = dd.idxmin(); print('discesa peggiore', round(dd.min(), 4), 'dal', e[:t].idxmax().date(), 'al', t.date(), 'recupero', e[t:][e[t:] >= e[:t].max()].index[0].date())
L = (1 + dd).lt(1); print('giorni sotto il massimo', round(L.mean(), 2), 'piu lungo', int(L.groupby((~L).cumsum()).sum().max()), 'sedute'); dn = (x - c); print('Sortino', round(float(dn.mean() / np.sqrt((np.minimum(dn, 0) ** 2).mean()) * 252 ** .5), 2))
# segnali scorsi, con il mio motore
i0 = cal.searchsorted(DA); T = len(cal) - i0; r = np.random.default_rng(99); R = []
for _ in range(100):
    s_ = int(r.integers(63, T - 63)); Hs = {k: tuple(np.r_[z[:i0], np.roll(z[i0:], s_)] for z in H[k]) for k in ORDINE}; b = bersagli(Hs); y = conto(D, b[0], b[1], DA, A_)[0]; R.append((annuo(y), sh(y - c)))
R = np.array(R); print('100 giri con i segnali scorsi: annuo 5/50/95/max', np.r_[np.percentile(R[:, 0], [5, 50, 95]), R[:, 0].max()].round(3), 'Sharpe', np.r_[np.percentile(R[:, 1], [50, 95]), R[:, 1].max()].round(2))
