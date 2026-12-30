"""Versione C e U più la 176 con il conto indipendente; controllo che la notte della 176 sia messa nel giorno giusto; dati dei fondi."""
from mio import *
cal, P = prezzi(); H, _ = posizioni(cal, P); C = Conto(cal, P); idx = cal[C.i0:]; c = pd.Series(C.c, index=cal)[idx]
s = leggi(DAT + 'p218/serie_176.csv').iloc[:, 0].astype(float); r = s.reindex(cal).shift(1).to_numpy()          # data della serie = chiusura d'entrata: guadagna nella notte verso il giorno dopo
X = pd.read_csv('/home/user/agentic_trading_system/stock/insieme/risultati_224/serie.csv.gz', index_col=0, parse_dates=True)
for n, q in (('C', QA), ('U176', QU)): N, G = quote(q)(H); x, i = C.gira(N, G, C.molt(N, G), notte=r); print(n, mis(x, c), 'scarto dalla salvata', abs(x - X[n]).max(), 'anni', {int(a): round(float(z.mean() * 25200), 1) for a, z in (x - c).groupby(x.index.year)})
o = pd.read_csv(R + 'prova_176/risultati/serie_completo_sviluppo.csv', index_col=0, parse_dates=True); o = o[o.index <= FINE]['elenco completo, +1 pb per lato']; d = (o - s).dropna(); print('176: primo', s.index[0].date(), 'commissione media a notte su lorda 1', round(d.mean() * 1e4, 2), 'punti base;', round(d.mean() * 25200, 1), 'punti l\'anno')
rn = pd.Series(np.r_[np.nan, C.O[1:, 0] / C.C[:-1, 0] - 1], index=cal)
print('correlazione della 176 con la notte dello SPY: data +1', round(pd.Series(r, index=cal).corr(rn), 3), 'data stessa', round(s.reindex(cal).corr(rn), 3))
for k in ST:
    d = P[k].loc['2015-04-01':]; x = d.AC.pct_change(); n = d.AO / d.AC.shift(1) - 1
    print(k, len(d), 'vuoti', int(d[['Open', 'Close', 'AC']].isna().sum().sum()), 'doppi', int(d.index.duplicated().sum()), 'fuori dai massimi e minimi', int(((d.Open > d.High * 1.0001) | (d.Open < d.Low * .9999) | (d.Close > d.High * 1.0001) | (d.Close < d.Low * .9999)).sum()), 'max giorno', round(x.abs().max() * 100, 1), 'max notte', round(n.abs().max() * 100, 1), 'apertura = chiusura prima', int((d.Open == d.Close.shift(1)).sum()))
