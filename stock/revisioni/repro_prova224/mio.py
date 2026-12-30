"""Revisione della prova 224: posizioni rifatte dai file grezzi (senza posizioni.py né i moduli delle prove) e un conto in quote e contanti.
Solo fino al 31/12/2024. Convenzione: N[t] = quota tenuta nella notte t-1 -> t (decisa alla chiusura di t-1), G[t] = quota tenuta nella seduta t (decisa all'apertura di t)."""
import sys; sys.dont_write_bytecode = True
import json, math
import numpy as np, pandas as pd
R = '/home/user/agentic_trading_system/stock/ricerca/'
DAT = R + 'dati/'
FINE = pd.Timestamp('2024-12-31'); ST = ['SPY', 'QQQ', 'IEF', 'TLT', 'GLD', 'DBC', 'UUP']
FILES = {'SPY': 'SPY.csv', 'QQQ': 'yahoo_QQQ.csv', 'IEF': 'p28_yahoo_IEF.csv', 'TLT': 'p61_yahoo_TLT.csv', 'GLD': 'p61_yahoo_GLD.csv', 'DBC': 'p61_yahoo_DBC.csv', 'UUP': 'p61_yahoo_UUP.csv'}


def leggi(f):
    d = pd.read_csv(f, index_col=0, parse_dates=True).sort_index(); d = d[d.index <= FINE]
    return d.rename(columns={'Adj Close': 'AdjClose'})


def prezzi():
    P = {s: leggi(DAT + FILES[s]) for s in ST}
    cal = P['SPY'].index
    out = {}
    for s, d in P.items():
        d = d.reindex(cal); d['AO'] = d.Open * d.AdjClose / d.Close; d['AC'] = d.AdjClose; out[s] = d
    return cal, out


def posizioni(cal, P, vix=None, epu_pesi=None, inizio='2016-01-04', impreviste=()):
    """Tutte le quote. `inizio`: primo giorno di 20, 60, 61, 96 (nella prova 4/1/2016); `impreviste`: chiusure non annunciate, che la 20 non può usare."""
    T = len(cal); H = {}; z = lambda: (np.zeros((T, 7)), np.zeros((T, 7)))
    ix = {s: i for i, s in enumerate(ST)}
    C = P['SPY'].AC.to_numpy(float); r = np.r_[np.nan, C[1:] / C[:-1] - 1]
    def chiusura(H_, dec, j):               # dec[t] = quota decisa e comprata alla chiusura di t
        N, G = H_; N[1:, j] = dec[:-1]; G[1:, j] = dec[:-1]
    def apertura(H_, q, j):                 # q[t] = quota comprata all'apertura di t
        N, G = H_; G[:, j] = q; N[1:, j] = q[:-1]
    # 20 vigilie di festa dal 2016: feste = giorni feriali senza borsa
    c0 = int(np.searchsorted(cal, pd.Timestamp(inizio))); aperti = set(cal[c0:])
    vig = []
    for d in pd.bdate_range(cal[c0], cal[-1]):
        if d not in aperti and str(d.date()) not in impreviste: vig.append(int(np.searchsorted(cal, d)) - 1)
    dec = np.zeros(T); ult = -1; fin20 = []
    for v in sorted(set(vig)):
        a, b = v - 5, v + 5
        if a < c0 or b > T - 1 or a < ult: continue
        dec[a:b] = 1; ult = b; fin20.append((cal[a], cal[v], cal[b]))
    H['20'] = z(); chiusura(H['20'], dec, 0)
    # 35
    q = P['QQQ']; ib = (q.Close - q.Low) / (q.High - q.Low); sg = (ib < 0.1).to_numpy() & (cal >= pd.Timestamp('2000-01-03'))
    N, G = z(); t = 0
    occupato = -1                            # ultimo giorno in cui si è dentro fino alla chiusura
    for t in range(T - 1):
        if sg[t] and t + 1 > occupato:
            u = min(t + 2, T - 1); G[t + 1:u + 1, 1] = 1; N[t + 2:u + 1, 1] = 1; occupato = u
    H['35'] = (N, G)
    # 50 e VIX: segnale alla chiusura di t, ordine alla chiusura di t+1
    V = leggi(DAT + 'p34_yahoo_VIX.csv').Close.reindex(cal) if vix is None else vix[0]
    V9 = leggi(DAT + 'p50_cboe_VIX9D.csv').Close if vix is None else vix[1]
    V9 = V9.reindex(cal).ffill(limit=5)
    s50 = np.where((V9.notna() & V.notna()), (V9 <= V).astype(float), 0.0)
    H['50'] = z(); chiusura(H['50'], np.r_[0.0, s50[:-1]], 0)
    real = pd.Series(r).rolling(10).std().to_numpy() * math.sqrt(252) * 100
    with np.errstate(invalid='ignore'): s34 = np.where(np.isfinite(real) & np.isfinite(V.to_numpy()), (V.to_numpy() ** 2 > real ** 2).astype(float), 0.0)
    H['VIX'] = z(); chiusura(H['VIX'], np.r_[0.0, s34[:-1]], 0)
    # 56: rifatta dall'indice scaricato (variante 4: fuori se z - z(28 giorni prima) > 1), ordine alla chiusura del venerdì
    if epu_pesi is None: epu_pesi = pesi56(cal)
    dec = np.zeros(T); s = epu_pesi.copy(); w = pd.Series(np.nan, index=cal); w.loc[s.index] = s.values; H['56'] = z(); chiusura(H['56'], w.ffill().fillna(0).to_numpy(), 0)
    # 60: ultima seduta della settimana, vol 21 giorni, banda 0,10, ordine all'apertura dopo
    sig = pd.Series(r).rolling(21).std().to_numpy() * math.sqrt(252); wk = [d.isocalendar()[:2] for d in cal]
    q60 = np.zeros(T); cur = 0.0
    for i in range(T - 1):
        q60[i] = cur if i else 0.0
        if wk[i] != wk[i + 1] and cal[i] >= pd.Timestamp(inizio) and np.isfinite(sig[i]):
            n = min(max(0.15 / sig[i], 0.25), 1.5)
            if cur == 0 or abs(n - cur) >= 0.10 - 1e-12: cur = n
        q60[i + 1] = cur
    H['60'] = z(); apertura(H['60'], q60, 0)
    # 61: SPY fisso più tendenza a 252 giorni
    fm = [i for i in range(T - 1) if cal[i].month != cal[i + 1].month]
    Q = np.zeros((T, 4)); cur = np.zeros(4); A = np.column_stack([P[s].AC.to_numpy(float) for s in ST[3:]]); ra = np.vstack([np.full(4, np.nan), A[1:] / A[:-1] - 1])
    for i in fm:
        if i < 252 or not np.isfinite(A[i - 252]).all(): continue
        sd = ra[i - 62:i + 1].std(0, ddof=1) * math.sqrt(252); se = np.where(A[i] / A[i - 252] - 1 > 0, 1.0, -1.0); tg = se * np.minimum(0.04 / sd, 0.5)
        if abs(tg).sum() > 1.5: tg = tg * 1.5 / abs(tg).sum()
        n = np.where((np.sign(tg) != np.sign(cur)) | (abs(tg - cur) >= 0.10 - 1e-12), tg, cur)
        if abs(n).sum() > 1.5: n = n * 1.5 / abs(n).sum()
        Q[i + 1:] = n; cur = n
    H['61'] = z()
    for j in range(4): apertura(H['61'], Q[:, j], 3 + j)
    H['61'][0][c0:, 0] = 1; H['61'][1][c0:, 0] = 1
    # 88 e 153: IEF dalla chiusura di T-3 a quella di T (T = ultima seduta del mese)
    dec = np.zeros(T)
    for i in fm + [T - 1]:
        if i >= 3 and np.isfinite(P['IEF'].AC.iloc[i - 3]): dec[i - 3:i] = 1
    H['88'] = z(); chiusura(H['88'], dec, 2); H['153'] = z(); chiusura(H['153'], dec, 2); H['153'][0][:, 0] = 1; H['153'][1][:, 0] = 1
    # 96
    vol = pd.Series(r).rolling(21).std().to_numpy(); q96 = np.zeros(T); cur = 0.0
    for i in fm:
        if cal[i] < pd.Timestamp(inizio) - pd.Timedelta(days=34) or i < 1025: continue
        so = np.percentile(vol[i - 1000:i], 80); a, b = vol[i - 1] > so, vol[i] > so
        if a == b: cur = 0.0 if b else 1.0
        q96[i + 1:] = cur
    H['96'] = z(); apertura(H['96'], q96, 0)
    # 116: DIX e GEX, 504 giorni prima, ordine all'apertura di t+2 (righe del file)
    d = leggi(R + 'prova_116/dati/DIX_raw.csv'); dx, gx = d.dix.to_numpy(float), d.gex.to_numpy(float); b = np.full(len(d), np.nan)
    for t in range(504, len(d)):
        b[t] = 0.5 if gx[t] < np.percentile(gx[t - 504:t], 20) else (1.25 if dx[t] > np.percentile(dx[t - 504:t], 50) else 1.0)
    s = pd.Series(b, index=d.index).shift(2); q = s.reindex(s.index.union(cal)).ffill().reindex(cal).fillna(0).to_numpy()
    q[cal < pd.Timestamp('2015-01-02')] = 0
    H['116'] = z(); apertura(H['116'], q, 0)
    return H, fin20


def pesi56(cal, epu=None):
    e = leggi(DAT + 'p56_fred_USEPUINDXD.csv').iloc[:, 0].astype(float) if epu is None else epu
    l = np.log(e.asfreq('D').rolling(5).mean())
    def zz(c):
        x = np.array([l.get(c - pd.Timedelta(days=7 * k), np.nan) for k in range(156)]); return (x[0] - x.mean()) / x.std(ddof=1)
    out = {}
    for f in pd.date_range('2016-01-04', FINE, freq='W-FRI'):
        d = cal[cal.searchsorted(f, side='right') - 1]
        if d < pd.Timestamp('2016-01-04'): continue
        c = d - pd.Timedelta(days=1); dz = zz(c) - zz(c - pd.Timedelta(days=28)); out[d] = 0.0 if dz > 1 else 1.0
    return pd.Series(out)


def tassi(cal):
    d = pd.read_csv(DAT + 'p61_fred_DTB3.csv'); s = pd.to_numeric(d.iloc[:, 1], errors='coerce'); s.index = pd.to_datetime(d.iloc[:, 0]); s = s[s.index <= FINE].dropna()
    k = s.index.searchsorted(cal, side='left') - 1       # ultimo tasso pubblicato prima del giorno
    return np.where(k >= 0, s.to_numpy()[np.maximum(k, 0)], 0) / 100 / 252


SC = np.array([2, 2, 5, 5, 5, 5, 5]) / 1e4


class Conto:
    """Conto in quote: contanti K (negativi = debito), quote q in unità di prezzo rettificato. 10.000 $ di partenza."""
    def __init__(s, cal, P, da='2016-05-02'):
        s.cal = cal; s.O = np.column_stack([P[x].AO.ffill().bfill().to_numpy(float) for x in ST]); s.C = np.column_stack([P[x].AC.ffill().bfill().to_numpy(float) for x in ST])
        s.grezzo = np.column_stack([P[x].Close.ffill().bfill().to_numpy(float) for x in ST])
        s.gap = np.r_[1, np.diff(cal.values).astype('timedelta64[D]').astype(int)]; s.c = tassi(cal); s.da = pd.Timestamp(da); s.i0 = int(np.searchsorted(cal, s.da))
        s.T = len(cal)

    def molt(s, N, G):
        rn = np.vstack([np.zeros(7), s.O[1:] / s.C[:-1] - 1]); ri = s.C / s.O - 1
        lib = (1 + (N * rn).sum(1)) * (1 + (G * ri).sum(1)) - 1; spy = (1 + rn[:, 0]) * (1 + ri[:, 0]) - 1; m = np.ones(s.T)
        for d in range(63, s.T - 2):
            if s.cal[d].month != s.cal[d + 1].month and s.cal[d] >= (s.da - pd.Timedelta(days=31)):
                m[d + 2:] = spy[d - 63:d].std(ddof=1) / lib[d - 63:d].std(ddof=1)
        return m

    def gira(s, N, G, m=None, tetto=1.9, capitale=1e4, k=1.0, interi=True, debito=0.0675, prestito=0.03, soglia=0.0, esec=None, regolamento=False, notte=None, q_notte=0.5):
        """N, G quote prima di m. Rende la serie e i dettagli."""
        m = np.ones(s.T) if m is None else m
        K, q = capitale, np.zeros(7); x = []; info = {'spese': [], 'debito': [], 'prestito': [], 'int': [], 'ln': [], 'lg': [], 'giornata': 0, 'potere': 0, 'regT': 0, 'n_ordini': 0, 'min_marg': 9.0, 'saltati': 0}
        comprati_oggi = np.zeros(7)
        def ordina(w, p, t, apre, t_=None):          # t_ = giorno della chiusura in cui si ordina
            nonlocal K, q
            v = K + q @ p; g = abs(w).sum(); lim = (tetto or 0) - (q_notte if (notte is not None and not apre and np.isfinite(notte[t_ + 1])) else 0)
            if tetto and g > lim: w = w * lim / g
            tgt = w * v
            for j in range(7):
                if tgt[j] < 0 and interi:
                    pz = s.grezzo[t - 1, j]; tgt[j] = -math.floor(-tgt[j] / pz) * pz
            nuovo = tgt / p; d = (nuovo - q) * p
            if soglia: 
                fermo = (abs(d) < soglia) & (np.sign(nuovo) == np.sign(q)); info['saltati'] += int((fermo & (abs(d) > 0)).sum()); d = np.where(fermo, 0, d); nuovo = np.where(fermo, q, nuovo)
            ven = np.maximum(-d, 0); costo = (abs(d) * SC * k).sum() + ven.sum() * 20.6e-6 * k + (ven / s.grezzo[t - 1] * 0.000166 * k).sum()
            # potere d'acquisto: ordini d'aumento prima che le vendite siano eseguite, contro 2 volte il conto
            prima = abs(q * p).sum(); aumento = np.maximum(abs(nuovo * p) - abs(q * p), 0).sum()
            info['potere'] += int(prima + aumento > 2 * v); info['n_ordini'] += int((abs(d) > 0.01).sum())
            K -= d.sum() + costo + ((d * ((esec[1] if apre else esec[0])[t if apre else t_] - 1)).sum() if esec is not None else 0.0); q = nuovo; return costo / v, d
        ordina(N[s.i0] * m[s.i0], s.C[s.i0 - 1], s.i0, False, s.i0 - 1); base = capitale
        deb_prec = 0.0
        for t in range(s.i0, s.T):
            pc = s.C[t - 1]; e = K + q @ pc; L = np.maximum(q * pc, 0).sum(); L += q_notte * e / 2 if notte is not None and np.isfinite(notte[t]) else 0; S = np.maximum(-q * pc, 0).sum()
            i_ = max(e - L, 0) * s.c[t]; b_ = (deb_prec if regolamento else max(L - e, 0)) * debito / 360 * s.gap[t]; deb_prec = max(L - e, 0); p_ = S * prestito / 360 * s.gap[t]
            K += i_ - b_ - p_ + (q_notte * e * notte[t] if notte is not None and np.isfinite(notte[t]) else 0); po = s.O[t]; v = K + q @ po
            info['ln'].append(abs(q * po).sum() / v); info['min_marg'] = min(info['min_marg'], v / (0.30 * abs(q * po).sum())); info['int'].append(i_ / e); info['debito'].append(b_ / e); info['prestito'].append(p_ / e)
            c1, d1 = ordina(G[t] * m[t], po, t, True); v = K + q @ po; info['lg'].append(abs(q * po).sum() / v)
            c2 = 0; v2 = K + q @ s.C[t]; info['min_marg'] = min(info['min_marg'], v2 / (0.30 * abs(q * s.C[t]).sum()))
            if t + 1 < s.T:
                c2, d2 = ordina(N[t + 1] * m[t + 1], s.C[t], t, False, t)
                info['giornata'] += int(((d1 * d2 < 0) & (np.minimum(abs(d1), abs(d2)) > 1)).any())
            v = K + q @ s.C[t]; x.append(v / base - 1); base = v; info['spese'].append(c1 + c2)
            assert v > 0
        x = pd.Series(x, index=s.cal[s.i0:]); r = {k_: float(np.mean(info[k_]) * 252 * 100) for k_ in ('spese', 'debito', 'prestito', 'int')}
        r |= {'ln_media': float(np.mean(info['ln'])), 'ln_max': float(np.max(info['ln'])), 'lg_media': float(np.mean(info['lg'])), 'lg_max': float(np.max(info['lg'])), 'finale': float(base)}
        r |= {k_: info[k_] for k_ in ('giornata', 'potere', 'n_ordini', 'saltati', 'min_marg')}
        return x, r


def mis(x, c=None):
    e = np.r_[1.0, np.cumprod(1 + x.to_numpy())]; pk = np.maximum.accumulate(e); dd = e / pk - 1
    r = {'annuo': e[-1] ** (252 / len(x)) - 1, 'discesa': dd.min()}
    if c is not None: y = x - c; r['sharpe'] = y.mean() / y.std() * math.sqrt(252)
    return r


def quote(d): return lambda H: (sum(w * H[k][0] for k, w in d.items()), sum(w * H[k][1] for k, w in d.items()))
UNDICI = ['20', '35', '50', '56', '60', '61', '88', '96', '116', '153', 'VIX']
QA = {k: (1 / 3 if k in ('20', '35', '88') else 1 / 8) for k in UNDICI}; QU = {k: 1 / 11 for k in UNDICI}
