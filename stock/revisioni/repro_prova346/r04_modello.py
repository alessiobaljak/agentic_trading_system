"""Domanda 3: per ogni anno si riaddestra un modello (un seme) con i soli giorni prima dell'anno, tagliati da me, e si confronta con quello salvato; poi i punteggi della tavola. Uso: r04_modello.py ANNO SEME"""
from base import *
import joblib, time
from sklearn.ensemble import HistGradientBoostingRegressor as HG
a, s = int(sys.argv[1]), int(sys.argv[2]); DAT = RADICE / 'ricerca/dati'; t0 = time.time()
F = ["notte5", "giorno5", "notte21", "giorno21", "notte63", "giorno63", "notte252", "giorno252", "ultima_notte", "oggi", "ieri", "r5", "r21", "r252", "osc", "scambi", "vol", "max", "scarto", "dow", "lungo", "giu_r", "q15", "q30", "prezzo"]
X, T, n, ultimo = [], [], 0, None
te = []
for nome in ('p176_500_sviluppo', 'p176_sviluppo'):
    d = pd.read_parquet(DAT / f'{nome}.parquet', columns=['g', 'sim', 'y', 'nspy'] + F, filters=[('g', '<', pd.Timestamp(a + 1, 1, 1))]); te.append(d[d.g.dt.year == a]); d = d[d.g < pd.Timestamp(a, 1, 1)]
    X.append(d)
g = np.sort(np.unique(np.concatenate([d.g.unique() for d in X]))); lim = g[-6]
tr = [d[(d.g <= lim) & d.y.notna()] for d in X]; y = np.concatenate([(d.y - d.nspy).clip(-.05, .05).to_numpy('float32') for d in tr]); x = np.concatenate([d[F].to_numpy('float32') for d in tr]); del X, tr
print(a, 'righe di allenamento', len(y), 'dal', pd.Timestamp(g[0]).date(), 'all', pd.Timestamp(lim).date(), flush=True)
m = HG(max_iter=200, learning_rate=.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, early_stopping=False, max_features=.5, random_state=s).fit(x, y); del x, y
L = joblib.load(DAT / 'p176' / f'v2_{a}.joblib'); te = pd.concat(te); xt = te[F].to_numpy('float32'); p = m.predict(xt); q = L[s - 1].predict(xt)
print('  punteggi mio modello contro salvato, seme', s, ': scarto max %.1e' % np.abs(p - q).max(), 'correlazione %.6f' % np.corrcoef(p, q)[0, 1], 'alberi salvati', L[s - 1].n_iter_, flush=True)
V = sum(k.predict(xt) for k in L) / 5; Z = tavola(False); Z = Z[Z.g.dt.year == a][['g', 'sim', 'V2']].merge(te[['g', 'sim']].assign(V=V), on=['g', 'sim']); d = (Z.V2 - Z.V).abs()
print('  tavola contro modelli salvati sui dati vecchi: righe comuni', len(Z), 'uguali (1e-9) %.1f%%' % (100 * (d < 1e-9).mean()), 'correlazione %.5f' % np.corrcoef(Z.V2, Z.V)[0, 1], round(time.time() - t0), 's', flush=True)
