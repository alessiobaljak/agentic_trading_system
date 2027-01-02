"""La 20 dentro A: feste non previste, finestra di Natale 2024 tagliata dalla fine dei dati, partenza del calendario, fonte Alpaca per l'IBS e la volatilita', solo prezzo (il conto demo non paga cedole), quote intere, 2000-2015."""
from mio import *
D = dati(); H = regole(D); cal = D['cal']; c, m = cassa(D, DA, A_), spy(D, DA, A_)
def r(n, x, c=c): e = x - c; print(f'{n:40s}', riga(x, c), f'| t {t_rob(e)[0]:.2f}'); return x
def gira(H, D=D, da=DA, a=A_, **kw): b = bersagli(H); return conto(D, b[0], b[1], da, a, **kw)
r('A', gira(H)[0])
_, _, u = r_feste(D, DA); print('finestre della 20, 2016-2024:', len(u)); print([str(v.date()) for v, _, _ in u if v.year in (2018, 2022, 2024)])
z = r_feste(D, DA, togli=['2018-12-05'])
r('senza il 5/12/2018 (lutto, annunciato il 1/12)', gira(H | {'20': z[:2]})[0])
# Natale 2024: vigilia 24/12, entrata alla chiusura del 17/12, uscita il 2/1/2025: la finestra c'era, la prova la salta
p = H['20'][0].copy(); i = cal.searchsorted(pd.Timestamp('2024-12-18')); print('posizione della 20 dal 18/12/2024:', p[i:], cal[i - 1].date()); p[i:] = 1; x24 = r('con la finestra di Natale 2024 aperta', gira(H | {'20': (p, p)})[0]); p24 = p
q20 = r_feste(D, LDA); dif = (q20[0] != H['20'][0]) & (cal >= DA); print('20 con calendario dal 2000 contro dal 2016: giorni diversi', int(dif.sum()), [str(d.date()) for d in cal[dif]][:12])
r('20 con il calendario dal 2000', gira(H | {'20': q20[:2]})[0])
p = q20[0].copy(); p[i:] = 1; r('tutte e due le correzioni ai bordi', gira(H | {'20': (p, p)})[0])
# segnali con i dati di Alpaca (quelli che avrebbe la macchina)
def alp(s): d = pd.read_csv(DATI + f'alpaca_{s}_1Day_2016-01-01_2024-12-31_all.csv.gz', index_col=0); d.index = pd.to_datetime(d.index.astype(str).str[:10]); d.columns = [k.capitalize() for k in d.columns]; return d[d.index <= FINE]
q, s = alp('QQQ'), alp('SPY'); D2 = dict(D); qq = D['qqq'].copy(); qq[['High', 'Low', 'Close']] = qq[['High', 'Low', 'Close']].astype(float); qq.loc[q.index, ['High', 'Low', 'Close']] = q[['High', 'Low', 'Close']].to_numpy(); D2['qqq'] = qq
h2 = r_nasdaq(D2); g = cal >= DA; print('35: giorni in posizione Yahoo', int(H['35'][1][g].sum()), 'Alpaca', int(h2[1][g].sum()), 'diversi', int((h2[1] != H['35'][1])[g].sum())); r('IBS con le barre di Alpaca', gira(H | {'35': h2})[0])
S2 = D['spy'].copy(); k = S2['AdjClose'].loc[s.index[0]] / s['Close'].iloc[0]; S2.loc[s.index, 'AdjClose'] = s['Close'] * k; D3 = dict(D); D3['spy'] = S2; h3 = r_vix(D3); print('VIX: giorni diversi', int((h3[0] != H['VIX'][0])[g].sum())); r('VIX con le chiusure di Alpaca', gira(H | {'VIX': h3})[0]); r('tutti e due i segnali da Alpaca', gira(H | {'VIX': h3, '35': h2})[0])
# segnale VIX un giorno prima o dopo (ora del dato)
for z in (1, 3): r(f'VIX con ordine dopo {z} chiusure', gira(H | {'VIX': r_vix(D, ritardo=z)})[0])
# solo prezzo: il conto demo non paga le cedole
D4 = dict(D); G = np.column_stack([D[n]['Close'].reindex(cal).to_numpy(float) for n in ('spy', 'qqq', 'ief')]); D4['C'] = G; D4['O'] = np.column_stack([D[n]['Open'].reindex(cal).to_numpy(float) for n in ('spy', 'qqq', 'ief')]); r('solo prezzo (niente cedole)', gira(H, D4)[0])
# trattenuta del 15% sulle cedole
D5 = dict(D); w = 0.85; D5['C'] = np.exp(np.log(D['C']) * w + np.log(G) * (1 - w)); D5['O'] = D5['C'] * D['O'] / D['C']; r('cedole meno 15%', gira(H, D5)[0])
