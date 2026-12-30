"""Le condizioni 1-7 di A (e i numeri d'esame di A, B, U) rifatti con il conto indipendente e formule scritte qui."""
from mio import *
from scipy import stats
cal, P = prezzi(); H, _ = posizioni(cal, P); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]
QB = {k: .25 / n for n, v in ((6, ['50', '56', '60', '96', '116', 'VIX']), (2, ['61', '153']), (2, ['20', '88']), (1, ['35'])) for k in v}
def rit(a): b = np.zeros_like(a); b[1:] = a[:-1]; return b
def fai(q, ritardo=False, k=1.0, **kw):
    N, G = quote(q)(H); m = C.molt(N, G)
    if ritardo: N, G, m = rit(N), rit(G), np.r_[1.0, m[:-1]]
    return C.gira(N, G, m, k=k, **kw)[0]
def riga(n, x, cc=c): r = mis(x, cc.reindex(x.index)); print(f"{n:34s} {r['annuo']*100:6.2f}% {r['discesa']*100:7.2f}% Sh {r['sharpe']:.3f}"); return r
A, B, U = fai(QA), fai(QB), fai(QU); vix = C.gira(*H['VIX'], tetto=None)[0]
ra, rb, ru, rv, rs = riga('A', A), riga('B', B), riga('U', U), riga('VIX da sola', vix), riga('SPY', spy)
print('sole', {k: round(mis(C.gira(*H[k], tetto=None)[0])['annuo'] * 100, 2) for k in UNDICI})
# 4
lo, hi = 0.05, 2.0
for _ in range(30):
    me = (lo + hi) / 2; d = mis(C.gira(H['VIX'][0] * me, H['VIX'][1] * me, tetto=None)[0])['discesa']; lo, hi = (me, hi) if d >= ra['discesa'] else (lo, me)
riga(f'VIX x {lo:.3f}', C.gira(H['VIX'][0] * lo, H['VIX'][1] * lo, tetto=None)[0])
# 5 e 6
def robusto(x, L=20):
    u = x - x.mean(); n = len(u); s = (u @ u) / n + 2 * sum((1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, L + 1)); return u.var() / s
def psr(x, sr0, tetto):
    x = np.asarray(x); n = len(x); r = robusto(x); ne = n * (min(r, 1) if tetto else r); s = x.mean() / x.std(ddof=1); g3, g4 = pd.Series(x).skew(), pd.Series(x).kurt() + 3
    return stats.norm.cdf((s - sr0 / math.sqrt(252)) * math.sqrt(ne - 1) / math.sqrt(1 - g3 * s + (g4 - 1) / 4 * s * s)), s * math.sqrt(ne), r
def dsr(x, altri, n, tetto):
    v = np.array(altri) / math.sqrt(252); V = np.sqrt(((v - 0) ** 2).mean()) if False else v.std(ddof=1); e = 0.5772156649
    return psr(x, math.sqrt(252) * V * ((1 - e) * stats.norm.ppf(1 - 1 / n) + e * stats.norm.ppf(1 - 1 / (n * math.e))), tetto)[0]
Cx = pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_224/serie.csv.gz', index_col=0, parse_dates=True).C
sh = lambda x: x.mean() / x.std() * math.sqrt(252); D = [sh(x - spy) for x in (A, B, Cx)]
for n, x in (('A', A), ('B', B), ('C', Cx), ('U', U)):
    for tt in (False, True):
        a, t, r = psr(x - c, sh(spy - c), tt); b = dsr(x - spy, D if n != 'U' else D + [sh(U - spy)], 3 if n != 'U' else 4, tt); z, _, _ = psr(x - c, 0, tt)
        print(n, 'con il tetto ai giorni veri' if tt else 'regola in vigore', f'p(a) {a:.3f} p(b, dispersione semplice) {b:.3f} t {t:.2f} rapporto {r:.2f} prob senza sconto {z:.4f}')
    y = {int(k): round(v.mean() * 252 * 100, 1) for k, v in (x - c).groupby(x.index.year)}; print('   anni oltre i contanti', y)
print('differenza A-SPY: media %.2f punti, t %.2f; A-U: media %.2f, t %.2f; A-VIX %.2f, t %.2f' % sum((((A - z).mean() * 25200, (A - z).mean() / (A - z).std() * math.sqrt(len(A))) for z in (spy, U, vix)), ()))
# 7
for n, kw in (('ritardo', dict(ritardo=True)), ('spese doppie', dict(k=2.0))): riga('A ' + n, fai(QA, **kw)); riga('U ' + n, fai(QU, **kw))
s = (A - U).rolling(60).sum(); f = int(np.nanargmax(s)); ep = idx[f - 59:f + 1]; print('episodio', ep[0].date(), ep[-1].date()); [riga(n + ' senza episodio', x.drop(ep)) for n, x in (('A', A), ('U', U), ('SPY', spy))]
def buca(x): e = (1 + x).cumprod(); d = e / e.cummax() - 1; b = d.idxmin(); a = e[:b].idxmax(); dopo = e[b:][e[b:] >= e[a]]; return a.date(), b.date(), (dopo.index[0].date() if len(dopo) else 'mai'), round(d.min() * 100, 1)
for n, x in (('A', A), ('U', U), ('VIX', vix), ('SPY', spy)): print('discesa', n, buca(x), 'giorno peggiore', x.idxmin().date(), round(x.min() * 100, 2))
l = np.log1p(A); print('primi 5 giorni', round(l.nlargest(5).sum() / l.sum() * 100), '% del guadagno (SPY', round(np.log1p(spy).nlargest(5).sum() / np.log1p(spy).sum() * 100), '%); 3 mesi migliori', round(l.groupby(l.index.to_period('M')).sum().nlargest(3).sum() / l.sum() * 100), '%')
for a, b in ((2016, 2020), (2021, 2024)): k = (idx.year >= a) & (idx.year <= b); print(a, b, {n: {q: round(float(v), 3) for q, v in mis(x[k], c[k]).items()} for n, x in (('A', A), ('U', U), ('VIX', vix), ('SPY', spy))})
sma = P['SPY'].AC / P['SPY'].AC.rolling(200).mean() > 1; reg = sma.shift(1).reindex(idx)
for n, k in (('SPY sopra la media a 200', reg == True), ('sotto', reg == False)): print(n, int(k.sum()), {m: round(x[k].mean() * 25200, 1) for m, x in (('A', A), ('U', U), ('VIX', vix), ('SPY', spy))})
