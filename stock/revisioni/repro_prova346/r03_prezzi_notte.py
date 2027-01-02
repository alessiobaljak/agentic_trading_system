"""Domande 1 e 2: il rendimento di ogni posizione della notte rifatto dalle aste scaricate (chiusura di g, apertura di g+1) e dal rapporto fra chiusure aggiustate e non aggiustate."""
from base import *
import glob
DAT = RADICE / 'ricerca/dati'
f = pd.read_parquet(USC / 'posizioni_notte.parquet'); Z0 = tavola(False)[['g', 'sim', 'y', 'yb']].rename(columns={'y': 'y0', 'yb': 'yb0'}); f = f.merge(Z0, on=['g', 'sim'], how='left'); S = set(f.sim); print('titoli usati', len(S), 'di cui aggiunti (usciti o rinominati)', sum('~' in s for s in S))
def aste(cart, filtro='*.parquet'):
    L = []
    for p in glob.glob(str(DAT / cart / filtro)):
        d = pd.read_parquet(p); d = d[d.sim.isin(S)]
        if len(d): L.append(d[['sim', 'g', 'ap', 'ch']])
    d = pd.concat(L); d['g'] = pd.to_datetime(d.g); return d
A = pd.concat([aste('p176d', 'aste_*.parquet').assign(k=0), aste('aste1500').assign(k=1), aste('aste500').assign(k=2)]).sort_values('k', kind='stable').drop_duplicates(['sim', 'g'], keep='last'); print('righe aste', len(A))
b = pd.read_parquet(DAT / 'p176d_barre.parquet', columns=['col', 'data', 'o_a', 'c_a', 'c_r']); b = b[b.col.isin(S)].rename(columns={'col': 'sim', 'data': 'g'})
v = pd.concat([d[d.simbolo.isin(S)] for d in (pd.read_csv(p, usecols=['simbolo', 'ora', 'Open', 'Close'], dtype={'simbolo': str}, keep_default_na=False) for p in sorted(glob.glob(str(DAT / 'p167' / 'all_*.csv.gz'))))]); v['g'] = pd.to_datetime(v.ora.astype(str).str[:10]); v = v.rename(columns={'simbolo': 'sim', 'Close': 'c_a', 'Open': 'o_a'})[['sim', 'g', 'o_a', 'c_a']]
r = pd.concat([d[d.simbolo.isin(S)] for d in (pd.read_parquet(p) for p in glob.glob(str(DAT / 'grezze1500' / '*.parquet')))]); r['g'] = pd.to_datetime(r.ora); r = r.rename(columns={'simbolo': 'sim', 'Craw': 'c_r'})[['sim', 'g', 'c_r']].drop_duplicates(['sim', 'g'], keep='last')
v = v.merge(r, on=['sim', 'g'], how='left'); B = pd.concat([v, b[['sim', 'g', 'o_a', 'c_a', 'c_r']]]).drop_duplicates(['sim', 'g'], keep='first'); cal = np.sort(Z0.g.unique()); dopo = dict(zip(cal[:-1], cal[1:])); f['g1'] = f.g.map(dopo)
B['f'] = B.c_a / B.c_r; f = f.merge(A[['sim', 'g', 'ch']].rename(columns={'ch': 'ch_a'}), on=['sim', 'g'], how='left').merge(A[['sim', 'g', 'ap']].rename(columns={'g': 'g1', 'ap': 'ap_a'}), on=['sim', 'g1'], how='left')
f = f.merge(B[['sim', 'g', 'c_a', 'c_r', 'f']], on=['sim', 'g'], how='left').merge(B[['sim', 'g', 'o_a', 'f']].rename(columns={'g': 'g1', 'o_a': 'o1', 'f': 'f1'}), on=['sim', 'g1'], how='left')
k = f.f1 / f.f; k = k.where((k - 1).abs() > 2e-5, 1.0).fillna(1.0); f['mio'] = f.ap_a * k / f.ch_a - 1; f['barra'] = f.o1 / f.c_a - 1
u = f[f.g1.notna()].copy(); senza = u.mio.isna(); u['mio'] = u.mio.where(~senza, u.barra); d = (u.mio - u.y0).abs()
print('posizioni', len(u), 'con tutte e due le aste ufficiali %.2f%%' % (100 * (1 - senza.mean())), 'senza nessun prezzo dopo', int(u.mio.isna().sum())); print('uguali al mio (entro 1e-6)', round(100 * float((d < 1e-6).mean()), 3), '% ; oltre 0,1%:', int((d > 1e-3).sum()), '; oltre 1%:', int((d > 1e-2).sum()))
u['d'] = d; print(u.sort_values('d', ascending=False)[['g', 'sim', 'lato', 'y', 'y0', 'mio', 'yb0', 'ch_a', 'ap_a', 'c_r', 'f', 'f1']].head(12).to_string())
u['usd'] = u.val * u.lato * u.y.fillna(0); print('guadagno lordo in punti di conto: con aste', round(u[~senza].usd.sum() / 100, 1), 'con barre al posto dell asta', round(u[senza].usd.sum() / 100, 1))
print('corrette da prudente/pulita', int(((u.y - u.y0).abs() > 1e-9).sum()), 'tolte al guadagno (punti di conto)', round(float((u.val * u.lato * (u.y.fillna(0) - u.y0.fillna(0))).sum() / 100), 2))
# prezzo delle 15:45 contro asta di chiusura: la quantita' si decide su P1; e il valore per posizione
print('P1/ch-1: mediana assoluta %.4f%%, oltre 5%%: %d' % (100 * (u.P1 / u.ch - 1).abs().median(), int(((u.P1 / u.ch - 1).abs() > .05).sum())), 'valore massimo di una posizione', round(u.val.max(), 1))
u.drop(columns=['o1']).to_parquet(USC / 'posizioni_controllate.parquet')
n = u[u.y.isna()]; print('senza prezzo il giorno dopo', len(n)); print(n[['g', 'sim', 'lato', 'P1', 'val']].to_string())
