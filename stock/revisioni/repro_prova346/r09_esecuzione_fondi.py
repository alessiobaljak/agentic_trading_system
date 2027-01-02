"""Domanda 6: i fondi non si ordinano in asta a frazioni. Due modi che si possono fare davvero: (a) 15:50 e 9:35 a frazioni (SPY e QQQ dalle barre al minuto), (b) alle aste con quote intere; e il caso severo: sempre il prezzo peggiore fra asta e barra per ogni titolo della notte."""
from base import *
import glob, re
sys.path.insert(0, str(RADICE / 'revisioni' / 'repro_prova224')); from minuti import leggi
for s in ('SPY', 'QQQ'):
    o = USC / f'min_{s}.csv'
    if o.exists(): continue
    F = [f for f in sorted(glob.glob(str(RADICE / 'ricerca/dati') + f'/alpaca_{s}_1Min_*_all.csv.gz')) if re.search(r'_20\d\d-(01|04|07|10)-01_20\d\d-(01|04|07|10)-01_', f) and '1Min_2025' not in f and '1Min_2026' not in f and int(re.search(r'1Min_(20\d\d)', f).group(1)) >= 2017]
    R = pd.concat([leggi(f) for f in F]).drop_duplicates('g').set_index('g').sort_index(); R.to_csv(o); print(s, len(F), 'file', len(R), 'giorni', R.index[0], R.index[-1], flush=True)
cal, P, H, P3, C = pezzi(); i0 = C.i0; idx = cal[i0:]; c = pd.Series(C.c, index=cal)[idx]; spy = P['SPY'].AC.pct_change()[idx]; f = pd.read_parquet(USC / 'posizioni_notte.parquet'); N, G = somma(P3, TERZI)
m = {s: pd.read_csv(USC / f'min_{s}.csv', index_col=0, parse_dates=True).reindex(cal).fillna(1.0) for s in ('SPY', 'QQQ')}; print('giorni con le barre al minuto 2018-2024', int((m['SPY'].loc[idx, 'prima_della_chiusura'] != 1).sum()), 'su', len(idx))


def gira(nt, ore=None, interi=False, ritardo=0):
    """Come Conto.gira346, con il prezzo vero dell'ordine (ore) o con quote intere dei fondi comprati (10.000 $)."""
    NN, GG = (N, G) if not ritardo else (np.vstack([np.zeros((1, 7)), N[:-1]]), np.vstack([np.zeros((1, 7)), G[:-1]])); T = C.T; z = nt.reindex(cal).shift(1).fillna(0); pl, nl = z.pl.to_numpy(), z.L.to_numpy(); E = 1.0; V = np.zeros(7); x = []; inv = []
    def ordina(w, t, k, tb):
        nonlocal E, V
        g = np.abs(w).sum(); w = w * .9 / g if g > .9 else w; tg = w * E
        for j in range(7):
            if tg[j] < 0 or interi: pz = C.grezzo[t - 1, j]; tg[j] = np.sign(tg[j]) * math.floor(abs(tg[j]) * 1e4 / E / pz) * pz * E / 1e4 if interi else -math.floor(-tg[j] * 1e4 / pz) * pz / 1e4
        d = tg - V; ven = np.maximum(-d, 0); costo = (np.abs(d) * M.SC).sum() + ven.sum() * SEC + (ven / C.grezzo[t - 1] * .000166).sum()
        if ore: costo += sum(d[j] * (m[s][k].iloc[tb] - 1) for j, s in enumerate(('SPY', 'QQQ')))
        E -= costo; V = tg
    ordina(N[i0], i0, 'prima_della_chiusura', i0 - 1); b = 1.0
    rn = np.vstack([np.zeros(7), C.O[1:] / C.C[:-1] - 1]); ri = C.C / C.O - 1
    for t in range(i0, T):
        E0 = E; L = V[V > 0].sum() + nl[t] * E0; S = -V[V < 0].sum(); g = V * rn[t]; E += g.sum() + pl[t] * E0 + max(E0 - L, 0) * C.c[t] - max(L - E0, 0) * .0675 / 360 * C.gap[t] - S * .03 / 360 * C.gap[t]; V = V + g; ordina(GG[t], t, 'dopo_l_apertura', t); inv.append(np.abs(V).sum() / E); g = V * ri[t]; E += g.sum(); V = V + g
        if t + 1 < T: ordina(NN[t + 1], t, 'prima_della_chiusura', t)
        x.append(E / b - 1); b = E
    return pd.Series(x, index=idx), np.mean(inv)
w = f.copy(); pe = np.minimum(w.lato * w.y, w.lato * w.yb) * w.lato; w['y'] = np.where(w.y.notna() & w.yb.notna(), pe, w.y)
for e in (0, 1e-4):
    nt = notte(f, e)
    for n, k in (('prezzi della prova', {}), ('15:50 e 9:35 a frazioni', {'ore': True}), ('aste con quote intere', {'interi': True})):
        x, i = gira(nt, **k); r = misura(x, c, spy); print(f'+{1e4*e:g}pb {n:28s}', r['annuo'], r['discesa'], 't', r['t'], list(anni(x).values()), 'oltre 21-24', [v[0] for a, v in oltre(x, c).items() if a > 2020], 'investito di giorno %.2f' % i)
    x, _ = gira(notte(w, e)); r = misura(x, c, spy); print(f'+{1e4*e:g}pb sempre il prezzo peggiore (asta o barra)', r['annuo'], r['discesa'], 't', r['t'], list(anni(x).values()))
