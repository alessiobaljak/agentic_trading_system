"""Le condizioni della sezione 7 rifatte con codice mio: esame (anni, t, probabilita' con lo sconto), 2, 3, 4, 5, 7 per A, e con +0,01% e +0,02%; le parti uguali vere e teoriche rifatte."""
from base import *
from scipy.stats import norm
cal, P, H, P3, C = pezzi(); i0 = C.i0; idx = cal[i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]; Z = tavola(); f = scegli(Z); f4 = scegli(Z, fetta=50.); ft = scegli(Z, fetta=50., intere=False); QQ = {'conto224': .25, 'vix': .25, 'feste': .25}
def sh(y): return float(y.mean() / y.std(ddof=1) * 252 ** .5)
def sconto(x, tutti, n):
    """Sharpe corretto per n versioni (Bailey e Lopez de Prado): soglia = massimo atteso fra n prove senza valore."""
    T = len(x); S = [s for s in tutti if abs(s * math.sqrt(T / 252)) <= 3]; S = S if len(S) >= 2 else tutti; v = np.std(np.array(S) / math.sqrt(252), ddof=1); g = .5772156649; s0 = v * ((1 - g) * norm.ppf(1 - 1 / n) + g * norm.ppf(1 - 1 / (n * math.e))); _, ne, s = nw(x); return prob(s, min(ne, T), x, s0 * math.sqrt(252))
def ann(x): return float((1 + x).prod() ** (252 / len(x)) - 1)
def dd(x): e = np.r_[1, np.cumprod(1 + x.to_numpy())]; return float((e / np.maximum.accumulate(e) - 1).min())
for e in (0, 1e-4, 2e-4):
    X = {'A': C.gira346(*somma(P3, TERZI), nt=notte(f, e), tetto=.9)[0], 'B': C.gira346(*somma(P3, {'conto224': 1.}), nt=notte(f, e), tetto=.9)[0], 'C': C.gira346(*somma(P3, TERZI), tetto=1.9)[0], 'Uv': C.gira346(*somma(P3, QQ), nt=notte(f4, e))[0], 'Ut': C.gira346(*somma(P3, QQ), nt=notte(ft, e))[0], 'notte': C.gira346(*somma(P3, {'vix': 0.}), nt=notte(f, e))[0], 'conto224': C.gira346(*somma(P3, {'conto224': 1.}))[0]}
    a = X['A']; S = [sh(X[k] - c) for k in 'ABC']; Sd = [sh(X[k] - spy) for k in 'ABC']; y = a - c; t, ne, s = nw(y); pa = prob(s, min(ne, len(y)), y, sh(spy - c)); pb = sconto(a - spy, Sd, 3); pe = sconto(y, S, 3); ol = oltre(a, c)
    mig = max(('notte', 'conto224'), key=lambda k: ann(X[k])); b = X[mig]; q = lambda x: (round(100 * ann(x), 1), round(100 * dd(x), 1), round(sh(x - c), 2))
    c3 = all(ann(a) > ann(X[u]) and sh(a - c) > sh(X[u] - c) and dd(a) >= dd(X[u]) for u in ('Uv', 'Ut'))
    print(f'+{1e4*e:g}pb A', q(a), 'SPY', q(spy), 'migliore', mig, q(b), 'U vera', q(X['Uv']), 'U teorica', q(X['Ut'])); print('   1', ann(a) > ann(spy) and dd(a) >= dd(spy), '| 2', (ann(a) > ann(b) and dd(a) >= dd(b)) or (ann(a) >= ann(b) and dd(a) - dd(b) >= .05), '| 3', c3, '| 5: a %.3f b %.3f' % (pa, pb), '| 6: t %.2f, probabilita %.4f, anni sotto gli interessi' % (t, pe), [k for k, v in ol.items() if v[0] <= 0])
