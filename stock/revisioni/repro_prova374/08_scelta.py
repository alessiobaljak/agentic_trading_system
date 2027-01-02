"""Codice originale rilanciato senza scrivere nella sua cartella: parita' di A, B, C; posizioni uguali alle mie; le 330 scelte e quanto costa averne scelta una dopo aver visto gli anni."""
import sys; sys.path.insert(0, '/home/user/agentic_trading_system')
import itertools, os
from mio import *
from stock.insieme import calcolo_374 as Q
D0 = Q.carica(); S = pd.read_csv(Q.RIS / 'serie.csv.gz', index_col=0, parse_dates=True); c, m = D0['cc'], D0['spy']
for v in 'ABC': print(v, 'rilanciata contro salvata', float((Q.conto(D0, Q.VERSIONI[v]) - S[v]).abs().max()))
D = dati(); H = regole(D)
for k in ORDINE: a = D0['H'][k]; g = D0['cal'] >= DA; print(k, 'posizioni diverse 2016-2024', int((a[0][g][:, FONDO[k]] != H[k][0][g]).sum() + (a[1][g][:, FONDO[k]] != H[k][1][g]).sum()))
f = DATI + 'rev374/le_330.pkl'
if not os.path.exists(f): X = pd.DataFrame({'+'.join(t): Q.conto(D0, [{k: 1.0} for k in t]) for t in Q.scelte(D0)}); X.to_pickle(f)
X = pd.read_pickle(f); nome = '+'.join(Q.QUATTRO); print('A fra le 330:', float((X[nome] - S['A']).abs().max()))
E = X.sub(c, axis=0); yr = X.index.year; an = pd.DataFrame({y: np.prod(1 + X[yr == y], axis=0) - 1 for y in sorted(set(yr))}); med = pd.DataFrame({y: E[yr == y].mean() for y in sorted(set(yr))})
print('scelte senza anni in rosso netti dal 2021', int((an.loc[:, 2021:] > 0).all(axis=1).sum()), 'dal 2018', int((an.loc[:, 2018:] > 0).all(axis=1).sum()), 'sempre', int((an > 0).all(axis=1).sum()), '| contati come l esame: dal 2021', int((med.loc[:, 2021:] > 0).all(axis=1).sum()), 'dal 2018', int((med.loc[:, 2018:] > 0).all(axis=1).sum()))
print('chi non perde dal 2021 (netto):', list(an.index[(an.loc[:, 2021:] > 0).all(axis=1)])[:12])
sharpe_ = lambda e: e.mean() / e.std() * math.sqrt(252)
SH = sharpe_(E); print('Sharpe delle 330: media', round(SH.mean(), 3), 'sd', round(SH.std(), 3), 'A', round(SH[nome], 3))
# scelta fatta su meta' degli anni, giudicata sull'altra meta' (tutte le 126 divisioni 4/5 e le 84 divisioni 6/3)
Y = sorted(set(yr)); M = {y: E[yr == y] for y in Y}
def prova(k):
    out = []
    for tr in itertools.combinations(Y, k):
        te = [y for y in Y if y not in tr]; a, b = pd.concat([M[y] for y in tr]), pd.concat([M[y] for y in te]); sa, sb = sharpe_(a), sharpe_(b); w = sa.idxmax(); msk = np.isin(yr, te); xs, ms = X[w][msk], m[msk]
        out.append((w == nome, sb[w], sb.median(), (sb < sb[w]).mean(), sh((m - c)[msk]), (annuo(xs) - annuo(ms)) * 100, (sa[nome] >= sa.quantile(.99)), sa[w]))
    o = pd.DataFrame(out, columns=['e_A', 'fuori', 'mediana_fuori', 'rango_fuori', 'spy', 'punti_su_spy', 'x', 'dentro']); return o
for k in (5, 6, 7):
    o = prova(k); print(f'scelta su {k} anni, giudicata sugli altri {9-k}: divisioni {len(o)}, la scelta e A {o.e_A.mean():.2f}, Sharpe dentro {o.dentro.mean():.2f}, fuori {o.fuori.mean():.2f} (mediana delle 330 {o.mediana_fuori.mean():.2f}, SPY {o.spy.mean():.2f}), rango fuori {o.rango_fuori.mean():.2f}, peggio della mediana {(o.rango_fuori<.5).mean():.2f}, punti l anno sullo SPY {o.punti_su_spy.mean():.1f}, sotto lo SPY {(o.punti_su_spy<0).mean():.2f}')
# in avanti: scelta sul 2016-2020, giudicata sul 2021-2024
for tr in (range(2016, 2019), range(2016, 2020), range(2016, 2021), range(2016, 2022)):
    a = np.isin(yr, list(tr)); w = sharpe_(E[a]).idxmax(); q = X[w][~a]; print('scelta su', tr[0], '-', tr[-1], ':', w, f'| dopo {annuo(q)*100:.1f}% {discesa(q)*100:.1f}% SPY {annuo(m[~a])*100:.1f}%', {y: round(v * 100, 1) for y, v in anni(q).items()}, 'posto di A allora', int((sharpe_(E[a]) > sharpe_(E[a])[nome]).sum() + 1))
# sconto per piu' versioni (informazione)
from scipy import stats
e = S['A'] - c; t, ne = t_rob(e, tetto=True)
for n, sd in ((3, np.std([1.257, 1.03, 1.00], ddof=1)), (35, SH.std()), (330, SH.std())):
    s0 = sd * ((1 - .5772) * stats.norm.ppf(1 - 1 / n) + .5772 * stats.norm.ppf(1 - 1 / (n * math.e))); print(f'{n} versioni: soglia Sharpe {s0:.2f}, probabilita sopra zero {prob(e, ne, s0):.3f}, sopra lo SPY piu la soglia {prob(e, ne, sh(m-c)+s0):.3f}, sopra il massimo atteso a caso fra le 330 ({SH.mean()+s0:.2f}) {prob(e, ne, SH.mean()+s0):.3f}')
