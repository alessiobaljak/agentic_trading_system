"""Regola SEC 201: dopo un calo del 10% la vendita allo scoperto e' limitata per il resto della seduta e per quella dopo. La prova guarda solo il prezzo delle 15:45 di oggi (-7%).
Il minimo del giorno manca per quasi tutti i titoli: si usano apertura di oggi, apertura e chiusura di ieri; soglia certa -10%, stima intera -8% (tarata nella revisione della 350, 07 e 10)."""
from base import *
import glob
DAT = RADICE / 'ricerca/dati'; cal, P, H, P3, C = pezzi(); i0 = C.i0; idx = cal[i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]; NG = somma(P3, TERZI); Z = tavola(); f = scegli(Z)
# candidati alla vendita: i 60 punteggi piu' bassi di ogni notte fra i comprabili interi (bastano per il rimpiazzo)
k = Z[(Z.P1 * 1.01 <= 200) & ~(Z.giu < -.07)]; k = k[k.groupby('g').V2.rank(method='first') <= 60]; S = set(k.sim); L = []
for p in sorted(glob.glob(str(DAT / 'p167' / 'all_*.csv.gz'))): d = pd.read_csv(p, usecols=['simbolo', 'ora', 'Open', 'Close'], dtype={'simbolo': str}, keep_default_na=False, na_values=['']); L.append(d[d.simbolo.isin(S)])
v = pd.concat(L).rename(columns={'simbolo': 'sim'}); v['g'] = pd.to_datetime(v.ora.astype(str).str[:10]); b = pd.read_parquet(DAT / 'p176d_barre.parquet', columns=['col', 'data', 'o_a', 'c_a']); b = b[b.col.isin(S)].rename(columns={'col': 'sim', 'data': 'g', 'o_a': 'Open', 'c_a': 'Close'})
p = pd.concat([v[['sim', 'g', 'Open', 'Close']], b]).drop_duplicates(['sim', 'g']).sort_values(['sim', 'g']); pr = p.groupby('sim').Close.shift(1); p['apre'] = p.Open / pr - 1; p['basso'] = np.minimum(p.Open, p.Close) / pr - 1; p['ieri'] = p.groupby('sim').basso.shift(1)
Z = Z.merge(p[['sim', 'g', 'apre', 'ieri']], on=['sim', 'g'], how='left'); f = f.merge(p[['sim', 'g', 'apre', 'ieri']], on=['sim', 'g'], how='left')
def r(n, x): m = misura(x, c, spy); a = anni(x); o = oltre(x, c); print(f"{n:66s} {m['annuo']:6.2f} {m['discesa']:7.2f} t {m['t']:.2f} anni", list(a.values()), 'oltre 21-24', [o[y][0] for y in range(2021, 2025)])
for s in (-.10, -.08):
    no = (f.lato < 0) & ((f.apre <= s) | (f.ieri <= s)); z = Z.copy(); z.loc[(z.apre <= s) | (z.ieri <= s), 'giu'] = -1.; w = scegli(z); q = f[f.lato < 0]; lo = -1e4 * q.y.fillna(0)
    print('soglia', s, 'venduti sotto divieto', int(no.sum()), '%.1f%%' % (100 * no.sum() / (f.lato < 0).sum()), 'guadagno medio di un venduto: sotto divieto %.1f punti base, altri %.1f' % (lo[no[q.index]].mean(), lo[~no[q.index]].mean()))
    for e in (0, 1e-4, 2e-4): r(f'  posto vuoto +{1e4*e:g}pb', C.gira346(*NG, nt=notte(f[~no], e), tetto=.9)[0]); r(f'  si passa al titolo dopo +{1e4*e:g}pb', C.gira346(*NG, nt=notte(w, e), tetto=.9)[0])
