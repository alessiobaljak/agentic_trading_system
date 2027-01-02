"""Quanto direbbe l'apertura di due anni: probabilita' di passare il criterio scritto se A e' come nel 2016-2024 e se e' come nel 2000-2015 (blocchi di 21 giorni, A e SPY insieme). Nessun dato del 2025-2026. E A con spese piu' basse."""
from mio import *
D = dati(); H = regole(D); b = bersagli(H); c, m = cassa(D, DA, A_), spy(D, DA, A_); x = conto(D, *b[:2], DA, A_)[0]; HL = regole(D, LDA); bl = bersagli(HL); xl = conto(D, *bl[:2], LDA, LA)[0]; ml = spy(D, LDA, LA)
for k in (0.0, 0.25, 0.5): y = conto(D, *b[:2], DA, A_, k=k)[0]; print('spese per', k, riga(y, c))
g = np.random.default_rng(11); B = 6000
def prova(a, s, nome):
    a, s = a.to_numpy(), s.to_numpy(); ok = [0, 0, 0, 0]
    for _ in range(B):
        i = ((g.integers(0, len(a), 24)[:, None] + np.arange(21)) % len(a)).ravel()[:504]; p, q = np.cumprod(1 + a[i]), np.cumprod(1 + s[i])
        r1 = p[251] > 1 and p[503] > p[251]; r2 = p[-1] > q[-1]; r3 = (p / np.maximum.accumulate(np.r_[1, p])[1:] - 1).min() >= (q / np.maximum.accumulate(np.r_[1, q])[1:] - 1).min(); ok[0] += r1; ok[1] += r2; ok[2] += r3; ok[3] += r1 and r2 and r3
    print(f'{nome}: due anni in guadagno {ok[0]/B:.2f}, piu dello SPY {ok[1]/B:.2f}, discesa non peggiore {ok[2]/B:.2f}, tutte e tre {ok[3]/B:.2f}'); return ok[3] / B
p1, p2 = prova(x, m, 'come nel 2016-2024'), prova(xl, ml, 'come nel 2000-2015'); print('rapporto fra le due probabilita', round(p1 / p2, 2), '| lo SPY tenuto, stessi blocchi, non conta')
Y = anni(pd.concat([xl, x])); print('anni in rosso 2000-2024', [y for y, v in Y.items() if v <= 0], len(Y)); z = pd.concat([xl, x]); mz = pd.concat([ml, m]); print('25 anni: A', round(annuo(z) * 100, 1), round(discesa(z) * 100, 1), 'SPY', round(annuo(mz) * 100, 1), round(discesa(mz) * 100, 1), 'Sharpe', round(sh(z), 2), round(sh(mz), 2)); 
for a_, b_ in (('2003', '2015'), ('2009', '2015'), ('2009', '2024'), ('2013', '2024')): print(a_, b_, 'A', round(annuo(z[a_:b_]) * 100, 1), round(discesa(z[a_:b_]) * 100, 1), 'SPY', round(annuo(mz[a_:b_]) * 100, 1), round(discesa(mz[a_:b_]) * 100, 1))
for nome, a, s in (('2016-2024', x, m), ('2000-2015', xl, ml)):
    R = []
    for y in range(a.index[0].year, a.index[-1].year): p, q = a[str(y):str(y + 1)], s[str(y):str(y + 1)]; R.append((min(anni(p).values()) > 0, annuo(p) > annuo(q), discesa(p) >= discesa(q)))
    R = np.array(R); print('coppie vere di anni', nome, len(R), 'due in guadagno', int(R[:, 0].sum()), 'piu dello SPY', int(R[:, 1].sum()), 'discesa non peggiore', int(R[:, 2].sum()), 'tutte', int(R.all(axis=1).sum()))
