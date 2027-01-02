"""A con ordini ai prezzi veri delle 9:35 e delle 15:50 (SPY e QQQ minuti, IEF barre da 5 minuti), contro apertura e chiusura ufficiali (Yahoo)."""
from mio import *
import glob
D = dati(); H = regole(D); bn, bs, p = bersagli(H); c, m = cassa(D, DA, A_), spy(D, DA, A_); cal = D['cal']; T = len(cal)
def col(s):
    if s != 'IEF': d = pd.read_csv(DATI + f'rev374/min_{s}.csv', index_col=0, parse_dates=True); z = pd.DataFrame({h: d[h] * d['ap'] for h in ('0931', '0935', '0940', '1000')} | {h: d[h] * d['ch'] for h in ('1545', '1550', '1555')}); z['ch'] = d['ch']; z['ap'] = d['ap']; return z
    b = pd.concat([pd.read_parquet(f, columns=['o', 'c', 'g', 'min']) for f in sorted(glob.glob(DATI + 'p166/IEF_20*.parquet')) if '_2025' not in f and '_2026' not in f]); R = []
    for g, x in b.groupby('g'):
        x = x[(x['min'] >= 570) & (x['min'] < 960)]
        if not len(x) or str(g) > '2024-12-31': continue
        f = 780 if x['min'].max() < 800 else 960; r = {'g': pd.Timestamp(str(g)), 'ap': x.o.iloc[0], 'ch': x.c.iloc[-1]}
        for h, q in (('0931', 570), ('0935', 575), ('0940', 580), ('1000', 600), ('1545', f - 15), ('1550', f - 10), ('1555', f - 5)): y = x[x['min'] >= q]; r[h] = y.o.iloc[0] if len(y) else x.c.iloc[-1]
        R.append(r)
    return pd.DataFrame(R).set_index('g')
F = {}
for j, s in enumerate(('SPY', 'QQQ', 'IEF')):
    z = col(s).reindex(cal); k = z['ch'] / pd.Series(D['C'][:, j], index=cal); mz = k.rolling(7, center=True, min_periods=1).median()      # fattore fra le due fonti
    for h in z.columns: F[(s, h)] = (z[h] / mz)
    a = pd.DataFrame({'15:50/chiusura': F[(s, '1550')] / D['C'][:, j], '9:35/apertura': F[(s, '0935')] / D['O'][:, j], '9:30/apertura': F[(s, 'ap')] / D['O'][:, j], '15:59/chiusura': F[(s, 'ch')] / D['C'][:, j]}).loc[DA:] - 1
    print(s, 'giorni', int(a.notna().all(axis=1).sum()), 'media pb', (a.mean() * 1e4).round(2).to_dict(), 'sd pb', (a.std() * 1e4).round(1).to_dict(), 'estremi', (a.abs().max() * 1e4).round(0).to_dict())
def rap(h, base): return np.column_stack([(F[(s, h)] / D[base][:, j]).fillna(1.0).to_numpy() for j, s in enumerate(('SPY', 'QQQ', 'IEF'))])
def r(n, x): e = x - c; print(f'{n:30s}', riga(x, c), f'| t {t_rob(e)[0]:.2f}/{t_rob(e,tetto=True)[0]:.2f} p {prob(e, t_rob(e)[1], sh(m-c)):.3f}'); return x
uno = np.ones((T, 3))
r('prezzi della prova', conto(D, bn, bs, DA, A_)[0])
for a, b in (('0935', '1550'), ('0931', '1555'), ('0940', '1545'), ('1000', '1545'), (None, '1550'), ('0935', None)):
    fo, fc = rap(a, 'O') if a else uno, rap(b, 'C') if b else uno; x = r(f'{a} e {b}', conto(D, bn, bs, DA, A_, fc=fc, fo=fo)[0])
    if (a, b) == ('0935', '1550'): x.to_csv(DATI + 'rev374/mia_A_orari.csv')
fo, fc = rap('0935', 'O'), rap('1550', 'C'); r('9:35 e 15:50, spese doppie', conto(D, bn, bs, DA, A_, fc=fc, fo=fo, k=2)[0]); r('9:35 e 15:50, ritardo', conto(D, bn, bs, DA, A_, fc=fc, fo=fo, ritardo=True)[0])
for k in ORDINE:
    b = bersagli(H, ordine=[z for z in ORDINE if z != k]); r('9:35 e 15:50, senza ' + k, conto(D, b[0], b[1], DA, A_, fc=fc, fo=fo)[0])
# rumore: stessi scarti dalle ore vere presi da giorni a caso
g = np.random.default_rng(1); i0 = cal.searchsorted(DA); an = []
for _ in range(150):
    pe = np.arange(T); pe[i0:] = g.permutation(np.arange(i0, T)); x = conto(D, bn, bs, DA, A_, fc=fc[pe], fo=fo[pe])[0]; an.append([annuo(x), discesa(x), anni(x)[2022], anni_media(x - c)[2022]])
an = np.array(an); print('scarti rimescolati, 150 giri: annuo', np.percentile(an[:, 0], [5, 50, 95]).round(4), 'discesa', np.percentile(an[:, 1], [5, 50, 95]).round(4), '2022 netto', np.percentile(an[:, 2], [5, 50, 95]).round(4), 'quota 2022 netto<=0', (an[:, 2] <= 0).mean(), 'quota 2022 media<=0', (an[:, 3] <= 0).mean())
