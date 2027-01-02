"""Revisione della prova 374, versione A: rifatta da zero dai file grezzi (nessun import dal codice della prova). Solo fino al 31/12/2024.
Conto in dollari e quote: contanti (negativi = debito) e quote di SPY, QQQ, IEF; due momenti al giorno, apertura e chiusura."""
import math
import numpy as np, pandas as pd
DATI = '/home/user/agentic_trading_system/stock/ricerca/dati/'
FINE = pd.Timestamp('2024-12-31')
SCARTO = np.array([0.0002, 0.0002, 0.0005]); SEC, FINRA, DEB = 0.0000206, 0.000166, 0.0675
ORDINE = ['88', '35', '20', 'VIX']; FONDO = {'88': 2, '35': 1, '20': 0, 'VIX': 0}

def leggi(f):
    d = pd.read_csv(DATI + f, index_col=0, parse_dates=True).sort_index(); d.columns = [c.replace(' ', '') for c in d.columns]
    d = d[d.index <= FINE]; assert d.index.is_unique and d.index.max() <= FINE; return d

def dati(lungo=True):
    s, q, i, v = leggi('SPY.csv'), leggi('QQQ.csv'), leggi('p28_yahoo_IEF.csv'), leggi('p34_yahoo_VIX.csv')
    cal = s.index; D = {'cal': cal, 'spy': s, 'qqq': q, 'ief': i, 'vix': v}
    C = np.column_stack([x['AdjClose'].reindex(cal).to_numpy(float) for x in (s, q, i)])
    O = np.column_stack([(x['Open'] * x['AdjClose'] / x['Close']).reindex(cal).to_numpy(float) for x in (s, q, i)])
    D['C'], D['O'] = C, O                                         # prezzi con i dividendi reinvestiti
    D['grezzo'] = np.column_stack([x['Close'].reindex(cal).to_numpy(float) for x in (s, q, i)])
    t = leggi('p61_fred_DTB3.csv'); t = pd.to_numeric(t.iloc[:, 0], errors='coerce').dropna()
    # tasso pubblicato fino al giorno prima: ultimo valore con data < giorno (buoni del Tesoro, l'anno / 252)
    pos = t.index.searchsorted(cal, side='left') - 1
    D['cont'] = np.where(pos >= 0, t.to_numpy()[np.maximum(pos, 0)] / 100 / 252, 0.0)
    D['gap'] = np.r_[1, np.diff(cal.values).astype('timedelta64[D]').astype(int)].astype(float)
    return D

# ---------------------------------------------------------------- le quattro regole, ognuna come (notte, seduta): quota tenuta nella notte che finisce in t, e durante la seduta t
def r_vix(D, R=10, ritardo=2, soglia=0.0):
    """VIX(t)^2 meno varianza di R giorni dello SPY: se positiva, SPY dalla chiusura di t+1 a quella di t+2."""
    a = D['spy']['AdjClose']; r = np.log(a).diff() * 0 + a / a.shift(1) - 1
    real = r.rolling(R).std(ddof=1) * math.sqrt(252) * 100
    v = D['vix']['Close'].reindex(a.index)
    acceso = ((v ** 2 - real ** 2) > soglia).to_numpy(); n = len(acceso); p = np.zeros(n)
    for g in range(ritardo, n): p[g] = 1.0 if acceso[g - ritardo] else 0.0
    return p, p.copy()

def r_feste(D, da, prima=5, dopo=5, togli=(), feste=None):
    """Dalla chiusura di v-5 a quella di v+5, v = ultima seduta prima della festa; finestre che si accavallano saltate; calendario che parte da `da`."""
    cal = D['cal']; c = cal[cal >= da]; n0 = len(cal) - len(c); borse = set(c)
    if feste is None:
        feste = [g for g in pd.date_range(c[0], c[-1]) if g.weekday() < 5 and g not in borse and g not in set(pd.to_datetime(list(togli)))]
    vig = sorted({max(k for k in [c.searchsorted(g) - 1]) for g in feste}); p = np.zeros(len(cal)); ultima = -1; usate = []
    for v in vig:
        e, u = v - prima, v + dopo
        if e < 0 or u >= len(c) or e < ultima: continue
        p[n0 + e + 1:n0 + u + 1] = 1; ultima = u; usate.append((c[v], c[e], c[u]))
    return p, p.copy(), usate

def r_nasdaq(D, soglia=0.1, tieni=2, da=pd.Timestamp('2000-01-03')):
    """(chiusura-minimo)/(massimo-minimo) del QQQ < 0,1 alla chiusura di t: dall'apertura di t+1 alla chiusura di t+2; niente entrate se gia' dentro."""
    q = D['qqq'].reindex(D['cal']); h, l, c = q['High'].to_numpy(float), q['Low'].to_numpy(float), q['Close'].to_numpy(float); n = len(q)
    notte, sed = np.zeros(n), np.zeros(n); libero_da = -1                     # primo giorno in cui si puo' ricomprare
    for t in range(n - 1):
        if D['cal'][t] < da or not (h[t] > l[t]) or not (c[t] - l[t]) / (h[t] - l[t]) < soglia or t + 1 < libero_da: continue
        u = min(t + tieni, n - 1); sed[t + 1:u + 1] = 1; notte[t + 2:u + 1] = 1; libero_da = u + 1
    return notte, sed

def r_mese(D, k=3):
    """IEF dalla chiusura di T-3 a quella dell'ultima seduta del mese."""
    cal = D['cal']; ok = D['cal'] >= pd.Timestamp('2002-07-30'); p = np.zeros(len(cal)); m = cal.year * 12 + cal.month
    fine = [g for g in range(len(cal)) if g == len(cal) - 1 or m[g] != m[g + 1]]; primo = int(np.argmax(ok))
    for f in fine:
        if f - k >= primo: p[f - k + 1:f + 1] = 1
    return p, p.copy()

def regole(D, da_feste=pd.Timestamp('2016-01-04'), **kw):
    return {'88': r_mese(D, kw.get('k', 3)), '35': r_nasdaq(D, kw.get('ibs', 0.1), kw.get('tieni', 2)),
            '20': r_feste(D, da_feste, kw.get('prima', 5), kw.get('dopo', 5), kw.get('togli', ()), kw.get('feste'))[:2], 'VIX': r_vix(D, kw.get('R', 10), soglia=kw.get('pv', 0.0))}

def bersagli(H, tetto=1.9, ordine=ORDINE, quote=None):
    """Precedenza: ognuno prende il suo finche' c'e' posto. Rende (notte, seduta), T x 3, e quanto ha preso ciascuno."""
    T = len(H['88'][0]); B, parti = [], []
    for z in (0, 1):
        w = np.zeros((T, 3)); pieno = np.zeros(T); pp = {}
        for k in ordine:
            vuole = H[k][z] * (1.0 if quote is None else quote[k]); ha = np.minimum(vuole, np.maximum(tetto - pieno, 0)) if tetto else vuole
            w[:, FONDO[k]] += ha; pieno = pieno + ha; pp[k] = ha
        B.append(w); parti.append(pp)
    return B[0], B[1], parti

# ---------------------------------------------------------------- il conto
def conto(D, bn, bs, da, a, k=1.0, banda=0.05, sopra=1.95, ritardo=False, fc=None, fo=None, cap=10000.0, deb=DEB, cont=True, giorno_extra=False, minimo=1.0, regolamento=False, registro=None):
    """fc, fo: rapporto (T x 3) fra prezzo vero dell'ordine e chiusura / apertura (None = prezzo della prova). giorno_extra: interessi sul saldo della sera prima della data di regolamento."""
    cal, C, O = D['cal'], np.nan_to_num(D['C'], nan=1.0), np.nan_to_num(D['O'], nan=1.0); g = D['grezzo']; T = len(cal)
    if ritardo: bn, bs = np.vstack([np.zeros((1, 3)), bn[:-1]]), np.vstack([np.zeros((1, 3)), bs[:-1]])
    i0, i1 = cal.searchsorted(da), cal.searchsorted(a, side='right')
    s = {'cassa': cap, 'q': np.zeros(3), 'tg': np.zeros(3), 'spese': 0.0}; x = []; ord_ = []; inf = {n: [] for n in ('notte', 'seduta', 'debito', 'inter', 'spese', 'marg', 'ordini', 'scambio', 'sposta')}; stesso = 0
    def prezzo_tassa(t): return np.where(np.isfinite(g[t - 1]), g[t - 1], 100.0)
    def manda(t, prezzi, eseg, tg):
        val = s['q'] * prezzi; E = s['cassa'] + val.sum(); w = val / E
        if np.abs(w).sum() > sopra: chi = np.ones(3, bool)
        else: chi = (np.abs(tg - s['tg']) > 1e-9) | (np.abs(w - tg) > banda)
        s['tg'] = tg; d = np.where(chi, tg * E - val, 0.0); d[np.abs(d) < minimo] = 0.0
        sp = np.abs(d) @ SCARTO * k + np.maximum(-d, 0).sum() * SEC * k + (np.maximum(-d, 0) / prezzo_tassa(t) * FINRA * k).sum()
        s['q'] = s['q'] + d / prezzi; s['cassa'] -= (d * eseg).sum() + sp; s['spese'] += sp
        if registro is not None and np.any(d): registro.append((cal[t], eseg is fo1 if False else '', d.copy(), E))
        return d, E
    fo1 = None; uno = np.ones(3)
    # ingresso alla chiusura del giorno prima
    t = i0 - 1; d, E = manda(t + 1, C[t], uno, bn[i0]); base = cap; deb_prec = s['cassa']
    for t in range(i0, i1):
        sp0 = s['spese']; E0 = s['cassa'] + (s['q'] * C[t - 1]).sum(); saldo = s['cassa']
        inter = max(saldo, 0) * D['cont'][t] if cont else 0.0
        sal = min(saldo, 0) if not giorno_extra else min(deb_prec, 0)
        debito = -sal * deb / 360 * D['gap'][t]; s['cassa'] += inter - debito; deb_prec = saldo
        val = s['q'] * O[t]; E = s['cassa'] + val.sum(); inf['notte'].append(val.sum() / E); inf['marg'].append(E / max(val.sum(), 1e-9) if val.sum() > 0 else 9.0)
        d1, Eo = manda(t, O[t], uno if fo is None else fo[t], bs[t]); val = s['q'] * O[t]; inf['seduta'].append(val.sum() / (s['cassa'] + val.sum()))
        val = s['q'] * C[t]; E = s['cassa'] + val.sum(); inf['marg'].append(E / max(val.sum(), 1e-9) if val.sum() > 0 else 9.0)
        d2 = np.zeros(3)
        if t + 1 < T: d2, _ = manda(t + 1, C[t], uno if fc is None else fc[t], bn[t + 1])
        stesso += int((d1 * d2 < 0).sum()); E = s['cassa'] + (s['q'] * C[t]).sum(); x.append(E / base - 1); base = E
        for d in (d1, d2): ord_ += [abs(z) / E * cap for z in d if z != 0]; 
        inf['debito'].append(debito / E0); inf['inter'].append(inter / E0); inf['spese'].append((s['spese'] - sp0) / E0); inf['scambio'].append((np.abs(d1).sum() + np.abs(d2).sum()) / E0)
    o = np.array(ord_); i = {n: float(np.mean(v) * 25200) for n, v in inf.items() if n in ('debito', 'inter', 'spese')}
    i |= {'notte_media': np.mean(inf['notte']), 'notte_max': np.max(inf['notte']), 'seduta_max': np.max(inf['seduta']), 'margine_minimo': np.min(inf['marg']), 'ordini_anno': len(o) / (len(x) / 252), 'ordine_min': o.min() if len(o) else 0, 'ordine_mediano': np.median(o) if len(o) else 0, 'stesso_giorno': stesso, 'scambi_anno': np.mean(inf['scambio']) * 252}
    return pd.Series(x, index=cal[i0:i1]), i

# ---------------------------------------------------------------- misure, riscritte
def annuo(x): return float(np.prod(1 + x.to_numpy()) ** (252 / len(x)) - 1)
def discesa(x): e = np.r_[1, np.cumprod(1 + x.to_numpy())]; return float((e / np.maximum.accumulate(e) - 1).min())
def sh(x): return float(x.mean() / x.std(ddof=1) * math.sqrt(252))
def anni(x): return {int(y): float(np.prod(1 + z) - 1) for y, z in x.groupby(x.index.year)}
def anni_media(x): return {int(y): float(z.mean() * 252) for y, z in x.groupby(x.index.year)}
def t_rob(x, rit=20, tetto=False):
    u = x.to_numpy() - x.mean(); n = len(u); s0 = u @ u / n; s = s0 + sum(2 * (1 - j / (rit + 1)) * (u[j:] @ u[:-j]) / n for j in range(1, rit + 1))
    ne = n * s0 / s; ne = min(ne, n) if tetto else ne; return sh(x) * math.sqrt(round(ne) / 252), int(round(ne))
def prob(x, ne, sopra=0.0):
    from scipy import stats
    z = x.to_numpy(); S, S0 = sh(x) / math.sqrt(252), sopra / math.sqrt(252); g3, g4 = float(pd.Series(z).skew()), float(pd.Series(z).kurt() + 3)
    return float(stats.norm.cdf((S - S0) * math.sqrt(ne - 1) / math.sqrt(1 - g3 * S + (g4 - 1) / 4 * S * S)))
def spy(D, da, a): c = pd.Series(D['C'][:, 0], index=D['cal']); return (c / c.shift(1) - 1).loc[da:a]
def cassa(D, da, a): return pd.Series(D['cont'], index=D['cal']).loc[da:a]
DA, A_ = pd.Timestamp('2016-01-04'), FINE; LDA, LA = pd.Timestamp('2000-01-03'), pd.Timestamp('2015-12-31')
def riga(x, c): return f"{annuo(x)*100:6.2f}% {discesa(x)*100:7.2f}% Sh {sh(x-c):.3f} | netto " + ' '.join(f"{y%100:02d}:{v*100:.1f}" for y, v in anni(x).items()) + ' | oltre comp ' + ' '.join(f"{y%100:02d}:{v*100:.1f}" for y, v in anni(x - c).items() if y >= 2018 or y < 2016 and v < 0) + ' | media ' + ' '.join(f"{y%100:02d}:{v*100:.1f}" for y, v in anni_media(x - c).items() if y >= 2021)
