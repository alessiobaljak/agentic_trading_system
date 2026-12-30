"""Seconda fonte: rendimenti di Alpaca (corretti) contro Yahoo per i sette fondi, dove il file di Alpaca c'è già."""
from mio import *
import glob
cal, P = prezzi()
for s in ST:
    f = [x for x in sorted(glob.glob(DAT + f'alpaca_{s}_1Day_*_all.csv.gz')) if ('_2016-01-01_2024-12-31' in x or '_2015-01-01_2024-12-31' in x)]
    if not f: print(s, 'nessun file'); continue
    a = pd.read_csv(f[0]); t = pd.to_datetime(a.iloc[:, 0].astype(str).str[:10]); a.index = t; a = a[a.index <= FINE]; a = a.reindex(cal[cal >= '2016-05-02'])
    y = P[s].loc[a.index]; ra, ry = a.Close.pct_change(), y.AC.pct_change(); oa, oy = a.Close / a.Open - 1, y.Close / y.Open - 1
    print(s, f[0].split('/')[-1], 'giorni', int(a.Close.notna().sum()), 'corr', round(ra.corr(ry), 5), 'max scarto', round((ra - ry).abs().max() * 100, 2), (ra - ry).abs().idxmax().date(), 'annuo A/Y', [round(float(((1 + z.dropna()).prod() ** (252 / z.notna().sum()) - 1) * 100), 2) for z in (ra, ry)], 'seduta corr', round(oa.corr(oy), 4))
