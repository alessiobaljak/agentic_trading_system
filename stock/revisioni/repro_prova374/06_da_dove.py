"""Da dove viene il guadagno: contributo di ogni strategia, giorni migliori, blocchi d'anni, clima, esposizione, probabilita' di un anno in rosso."""
from mio import *
D = dati(); H = regole(D); cal = D['cal']; c, m = cassa(D, DA, A_), spy(D, DA, A_); bn, bs, parti = bersagli(H); x, i = conto(D, bn, bs, DA, A_)
S = pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_374/serie.csv.gz', index_col=0, parse_dates=True)
g = (cal >= DA); C, O = D['C'], D['O']; rn = np.vstack([np.zeros(3), O[1:] / C[:-1] - 1]); rs = C / O - 1
con = {k: pd.Series(parti[0][k] * rn[:, FONDO[k]] + parti[1][k] * rs[:, FONDO[k]], index=cal)[g] for k in ORDINE}
T = pd.DataFrame({k: v.groupby(v.index.year).sum() * 100 for k, v in con.items()}); T['somma'] = T.sum(axis=1); T.loc['tutto, l anno'] = T.sum() / (len(x) / 252); print('punti lordi (somma dei rendimenti per quota dopo il tetto)'); print(T.round(1).to_string())
pos = {k: pd.Series((parti[0][k] + parti[1][k]) / 2, index=cal)[g] for k in ORDINE}; print('quota media', {k: round(v.mean(), 3) for k, v in pos.items()}, 'quota tagliata dal tetto', {k: round(1 - v.sum() / (pd.Series((H[k][0] + H[k][1]) / 2, index=cal)[g]).sum(), 3) for k, v in pos.items()})
print('guadagno lordo per quota di giorno (punti base)', {k: round(con[k].sum() / pos[k].sum() * 1e4, 1) for k in ORDINE})
for n in (5, 10, 20):
    b = x.sort_values(ascending=False).index[:n]; w = x.sort_values().index[:n]; bm = m.sort_values(ascending=False).index[:n]
    y = x.copy(); y[b] = 0; z = m.copy(); z[bm] = 0; zz = m.copy(); zz[b] = 0; u = x.copy(); u[w] = 0; d2 = x.copy(); d2[b] = c[b]
    print(f'senza i {n} migliori: A {annuo(y)*100:.1f}% (SPY senza gli stessi giorni {annuo(zz)*100:.1f}%, senza i suoi {annuo(z)*100:.1f}%), senza i {n} peggiori A {annuo(u)*100:.1f}%')
    if n == 10: print([(str(d.date()), round(x[d] * 100, 1), round(m[d] * 100, 1), [k for k in ORDINE if pos[k][d] > 0]) for d in b]); print('peggiori', [(str(d.date()), round(x[d] * 100, 1), round(m[d] * 100, 1)) for d in w]); print('anni senza i 10', {k: round(v * 100, 1) for k, v in anni(y).items()})
mm = (1 + x).resample('ME').prod() - 1; b = mm.sort_values(ascending=False).index[:3]; y = x[~x.index.to_period('M').isin(b.to_period('M'))]; print('tre mesi migliori', [(str(k)[:7], round(mm[k] * 100, 1)) for k in b], 'senza', round(float(np.prod(1 + y) ** (252 / len(x)) - 1) * 100, 1))
print('anno 2020 per trimestre', ((1 + x['2020']).resample('QE').prod() - 1).round(3).to_dict(), 'SPY', ((1 + m['2020']).resample('QE').prod() - 1).round(3).to_dict())
for n, a in (('senza 2020', [2020]), ('senza 2020 e 2021', [2020, 2021]), ('senza 2019-2021', [2019, 2020, 2021])): k = ~x.index.year.isin(a); e = (x - c)[k]; print(n, f'A {annuo(x[k])*100:.1f}% SPY {annuo(m[k])*100:.1f}% Sharpe {sh(e):.2f} contro {sh((m-c)[k]):.2f} t {t_rob(e)[0]:.2f}')
for n, a, b in (('2016-2019', '2016', '2019'), ('2020-2024', '2020', '2024'), ('2021-2024', '2021', '2024')): y, z, cc = x[a:b], m[a:b], c[a:b]; e = y - cc; t, ne = t_rob(e); print(n, f'A {annuo(y)*100:.1f}% {discesa(y)*100:.1f}% Sh {sh(e):.2f} t {t:.2f} | SPY {annuo(z)*100:.1f}% {discesa(z)*100:.1f}% Sh {sh(z-cc):.2f} | prob 0 {prob(e, ne):.3f} prob SPY {prob(e, ne, sh(z-cc)):.3f}')
# clima: mese dello SPY sopra +1%, sotto -1%, in mezzo
k = pd.cut(ms := (1 + m).resample('ME').prod() - 1, [-1, -0.01, 0.01, 1], labels=['ribasso', 'laterale', 'rialzo']); print('clima (mese dello SPY)', {q: (int((k == q).sum()), round(mm[k == q].mean() * 100, 2), round(ms[k == q].mean() * 100, 2)) for q in ('ribasso', 'laterale', 'rialzo')})
b = np.polyfit(m - c, x - c, 1); print('beta', round(b[0], 2), 'alfa anno', round(b[1] * 252, 3), 'corr', round(np.corrcoef(x, m)[0, 1], 2)); res = (x - c) - b[0] * (m - c); print('t dell alfa', round(t_rob(pd.Series(res))[0], 2), 'volatilita', round(x.std() * 252 ** .5, 3), round(m.std() * 252 ** .5, 3))
# SPY tenuto alla stessa esposizione media
for L in (1.27, 1.5, 1.9): y = L * m - (L - 1) * 0.0675 / 360 * D['gap'][g]; print(f'SPY a {L}: {annuo(y)*100:.1f}% {discesa(y)*100:.1f}%', {k: round(v * 100, 1) for k, v in anni(y).items()})
# probabilita' di un anno in rosso: blocchi di 21 giorni
r = np.random.default_rng(3)
def boot(y, n=252, B=20000, bl=21): v = y.to_numpy(); k = int(np.ceil(n / bl)); s = r.integers(0, len(v), (B, k)); idx = (s[:, :, None] + np.arange(bl)) % len(v); return np.prod(1 + v[idx.reshape(B, -1)[:, :n]], axis=1) - 1
q1 = boot(x); print('anno a caso da 2016-2024: quota in rosso', round((q1 <= 0).mean(), 3), 'due anni, almeno uno in rosso', round(1 - (q1 > 0).mean() ** 2, 3), 'quattro anni', round(1 - (q1 > 0).mean() ** 4, 3))
L = pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_374/serie_2000_2015.csv.gz', index_col=0, parse_dates=True)['A']; q2 = boot(pd.concat([L, x])); print('anno a caso da 2000-2024: quota in rosso', round((q2 <= 0).mean(), 3), 'due anni, almeno uno', round(1 - (q2 > 0).mean() ** 2, 3))
# finestre di un anno che cominciano ogni giorno
w = (1 + x).rolling(252).apply(np.prod, raw=True).dropna() - 1; wm = (1 + m).rolling(252).apply(np.prod, raw=True).dropna() - 1; print('anni mobili in rosso A', round((w <= 0).mean(), 3), 'peggiore', round(w.min(), 3), str(w.idxmin().date()), 'SPY', round((wm <= 0).mean(), 3), 'dal 2021', round((w['2022':] <= 0).mean(), 3)); print('anni mobili A sopra SPY', round((w > wm).mean(), 3))
