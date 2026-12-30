"""Sguardo nel futuro: si sconvolgono prezzi, VIX, DIX e indice dei giornali dal giorno t in poi e si rifanno posizioni e moltiplicatore. Niente di deciso prima deve cambiare."""
from mio import *
import mio
cal, P = prezzi(); g = np.random.default_rng(1); H, f20 = posizioni(cal, P); C = Conto(cal, P); i0 = C.i0
V = leggi(DAT + 'p34_yahoo_VIX.csv').Close.reindex(cal); V9 = leggi(DAT + 'p50_cboe_VIX9D.csv').Close; w56 = pesi56(cal)
mA = C.molt(*quote(QA)(H)); leggi0 = mio.leggi
giorni = sorted(g.choice(np.arange(i0 + 5, len(cal) - 5), int(sys.argv[1]), replace=False)); male = {}
usa_oggi = {}
for t in giorni:
    P2 = {s: d.copy() for s, d in P.items()}
    for s, d in P2.items():
        n = len(cal) - t; f = np.exp(np.cumsum(g.normal(0, .05, n)))
        for k in ('Close', 'AC', 'High', 'Low'):          # il giorno t cambia da dopo l'apertura: chiusura, massimo, minimo
            a = d[k].to_numpy(float).copy(); a[t:] = a[t:] * f * (1.03 if k == 'High' else .97 if k == 'Low' else 1); d[k] = a
        a = d['AO'].to_numpy(float).copy(); a[t + 1:] = a[t + 1:] * f[1:]; d['AO'] = a
    V2 = V.copy(); V2.iloc[t:] *= np.exp(g.normal(0, .5, len(cal) - t)); V92 = V9.copy(); k = V92.index >= cal[t]; V92[k] *= np.exp(g.normal(0, .5, k.sum()))
    def leggi2(f):
        d = leggi0(f)
        if 'DIX' in f:
            k = d.index >= cal[t]; d.loc[k, 'dix'] = g.uniform(.3, .55, k.sum()); d.loc[k, 'gex'] = g.normal(0, 5e9, k.sum())
        return d
    mio.leggi = leggi2; H2, _ = posizioni(cal, P2, vix=(V2, V92), epu_pesi=w56); mio.leggi = leggi0
    for k in UNDICI:
        a = max(abs(H[k][0][:t + 1] - H2[k][0][:t + 1]).max(), abs(H[k][1][:t + 1] - H2[k][1][:t + 1]).max())   # note prima della chiusura di t: notte e seduta fino a t
        if a > 1e-9: male.setdefault(k, []).append(str(cal[t].date()))
        if abs(H[k][0][t + 1] - H2[k][0][t + 1]).max() > 1e-9: usa_oggi.setdefault(k, []).append(str(cal[t].date()))   # ordine alla chiusura di t che usa la chiusura di t
    C2 = Conto(cal, P2); m2 = C2.molt(*quote(QA)(H2))
    if abs(mA[:t + 2] - m2[:t + 2]).max() > 1e-9: male.setdefault('m', []).append(str(cal[t].date()))
print('giorni provati', len(giorni), 'posizioni già prese cambiate dal futuro:', male or 'nessuna'); print('ordini alla chiusura che usano la chiusura dello stesso giorno:', {k: len(v) for k, v in usa_oggi.items()} or 'nessuno')
if len(sys.argv) > 2:
    imp = [(a.date(), v.date(), b.date()) for a, v, b in f20 if a >= pd.Timestamp('2016-04-01')]; print(len(imp), 'finestre della 20; intorno al 5/12/2018:', [x for x in imp if '2018-11' <= str(x[0])[:7] <= '2018-12'])
