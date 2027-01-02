"""Revisione della prova 346: la notte e il conto rifatti da zero, senza importare calcolo_346, calcolo_224, posizioni, prova_172, prova_176.
Le posizioni delle undici regole sui fondi vengono da repro_prova224/mio.py (del revisore, dai file grezzi). Solo fino al 31/12/2024.
Convenzione: N[t] = quota tenuta nella notte t-1 -> t (ordine alla chiusura di t-1); G[t] = quota tenuta nella seduta t (ordine all'apertura di t)."""
import sys; sys.dont_write_bytecode = True
import math
from pathlib import Path
import numpy as np, pandas as pd
RADICE = Path('/home/user/agentic_trading_system/stock')
sys.path.insert(0, str(RADICE / 'revisioni' / 'repro_prova224'))
import mio as M
USC = RADICE / 'ricerca' / 'dati' / 'rev346'
FINE = pd.Timestamp('2024-12-31'); DA = pd.Timestamp('2018-01-02')
SEC, PREST, COMM = 20.6e-6, 0.03, 0.0043


def tavola(corretta=True):
    """La tavola della notte; `corretta` = le correzioni gia' decise prima di questa prova, riscritte qui."""
    Z = pd.read_parquet(RADICE / 'ricerca/dati/p176d/tavola.parquet'); Z = Z[Z.g <= FINE].reset_index(drop=True)
    if not corretta: return Z
    lk = ((Z.sim == 'LK') | Z.sim.str.startswith('LK~')) & (Z.g == '2020-04-06'); Z.loc[lk, 'y'] = -0.43
    strana = ~((Z.ch / Z.P1 - 1).abs() <= 0.15); Z.loc[strana, 'ch'] = Z.P1[strana]
    lontana = (Z.y - Z.yb).abs() > 0.05; med = Z.groupby('g').V2.transform('median'); alto = Z.V2 > med
    a = np.minimum(Z.y, Z.yb); b = np.maximum(Z.y, Z.yb); Z.loc[lontana & alto, 'y'] = a[lontana & alto]; Z.loc[lontana & ~alto, 'y'] = b[lontana & ~alto]
    Z.loc[(Z.sim == 'BHVN') & (Z.g == '2022-10-03'), ['y', 'yb']] = 0.0
    dop = Z.duplicated(['g', 'P1', 'ch'], keep='first') & Z.ch.notna(); return Z[~dop].reset_index(drop=True)


def scegli(Z, fetta=200.0, n=25, intere=True, blocco=-0.07):
    """25 comprati e 25 venduti per notte, scelti con il solo punteggio, il prezzo delle 15:45 e la discesa del giorno."""
    Z = Z.sort_values('g', kind='stable').reset_index(drop=True)          # due gruppi uno sotto l'altro: prima i 500, poi gli altri
    V, P, G = Z.V2.to_numpy(), Z.P1.to_numpy(), Z.giu.to_numpy(); ok = np.isfinite(V)
    if intere: ok &= P * 1.01 <= fetta
    cod = Z.g.to_numpy(); tagli = np.r_[0, np.flatnonzero(cod[1:] != cod[:-1]) + 1, len(cod)]; L = []; S = []
    ordinate = np.all(cod[1:] >= cod[:-1])
    if not ordinate: raise SystemExit('tavola non ordinata per giorno')
    for a, b in zip(tagli[:-1], tagli[1:]):
        i = a + np.flatnonzero(ok[a:b])
        if len(i) < 2 * n + 20: continue
        giu = i[np.argsort(-V[i], kind='stable')]; su_ = set(giu[:n].tolist()); L.append(giu[:n])
        v = i[~(G[i] < blocco)]; v = v[np.argsort(V[v], kind='stable')][:n]; S.append(np.array([j for j in v if j not in su_]))
    L, S = np.concatenate(L), np.concatenate(S); f = pd.concat([Z.loc[L].assign(lato=1), Z.loc[S].assign(lato=-1)])
    f['q'] = np.floor(fetta / (f.P1 * 1.01)) if intere else fetta / f.ch.where(f.ch > 0, f.P1)
    f['val'] = f.q * f.ch.where(f.ch > 0, f.P1); return f


def notte(f, extra=0.0, comm=COMM, capitale=1e4, prest=PREST, finra=0.0):
    """Per data di decisione: guadagno, comprato, venduto sul capitale (10.000 $)."""
    lato = f.lato.to_numpy(); y = f.y.fillna(0).to_numpy(); v = f.val.to_numpy(); q = f.q.to_numpy(); g = f.giorni.fillna(1).to_numpy()
    usd = v * lato * y - v * SEC - np.where(lato < 0, v * prest / 360 * g, 0.0) - v * 2 * extra - q * 2 * comm - q * finra
    d = pd.DataFrame({'g': f.g.to_numpy(), 'pl': usd / capitale, 'L': np.where(lato > 0, v, 0) / capitale, 'S': np.where(lato < 0, v, 0) / capitale}); return d.groupby('g').sum().sort_index()


class Conto(M.Conto):
    def gira346(s, N, G, nt=None, tetto=None, k=1.0, debito=0.0675, prestito=0.03, capitale=1e4, ritardo=0, perno=None):
        """Quote e contanti. nt = tabella di notte() (data di decisione) o None. tetto = massimo della parte in fondi. Il conto cresce; la notte vale in frazione del conto, come nella prova."""
        if ritardo:
            N = np.vstack([np.zeros((ritardo, 7)), N[:-ritardo]]); G = np.vstack([np.zeros((ritardo, 7)), G[:-ritardo]])
        T = s.T; pl = np.zeros(T); nl = np.zeros(T); nc = np.zeros(T)
        if nt is not None:
            pos = {d: i for i, d in enumerate(s.cal)}
            for d, r in nt.iterrows():
                i = pos[d] + 1
                if i < T: pl[i], nl[i], nc[i] = r.pl, r.L, r.S
        K, q = capitale, np.zeros(7); x = []; D = {a: [] for a in ('spese', 'debito', 'int', 'prestito', 'ln', 'lapre', 'lg', 'debfrac')}
        def ordina(w, p, t):
            nonlocal K, q
            v = K + q @ p; g = np.abs(w).sum()
            if tetto and g > tetto: w = w * tetto / g
            tgt = w * v
            for j in range(7):
                if tgt[j] < 0: pz = s.grezzo[t - 1, j] * v / v; tgt[j] = -math.floor(-tgt[j] * 1e4 / capitale / pz) * pz * capitale / 1e4
            nuovo = tgt / p; d = (nuovo - q) * p; ven = np.maximum(-d, 0)
            costo = (np.abs(d) * M.SC * k).sum() + ven.sum() * SEC * k + (ven / s.grezzo[t - 1] * 0.000166 * k).sum(); K -= d.sum() + costo; q = nuovo; return costo / v
        D['spese0'] = ordina(N[s.i0], s.C[s.i0 - 1], s.i0); base = capitale
        for t in range(s.i0, T):
            pc = s.C[t - 1]; e = K + q @ pc; L = np.maximum(q * pc, 0).sum() + nl[t] * e; S = np.maximum(-q * pc, 0).sum()
            D['lapre'].append((np.abs(q * pc).sum() + (nl[t] + nc[t]) * e) / e)                      # comprato piu' venduto al momento in cui si apre la notte
            i_ = max(e - L, 0) * s.c[t]; b_ = max(L - e, 0) * debito / 360 * s.gap[t]; p_ = S * prestito / 360 * s.gap[t]; K += i_ - b_ - p_ + pl[t] * e
            po = s.O[t]; v = K + q @ po; D['ln'].append((np.abs(q * po).sum() + (nl[t] + nc[t]) * e) / v); D['debfrac'].append(max(L - e, 0) / e)
            D['int'].append(i_ / e); D['debito'].append(b_ / e); D['prestito'].append(p_ / e)
            c1 = ordina(G[t], po, t); v = K + q @ po; D['lg'].append(np.abs(q * po).sum() / v); c2 = 0.0
            if t + 1 < T: c2 = ordina(N[t + 1], s.C[t], t)
            v = K + q @ s.C[t]; x.append(v / base - 1); base = v; D['spese'].append(c1 + c2)
            if v <= 0: raise RuntimeError('conto a zero')
        return pd.Series(x, index=s.cal[s.i0:]), D


def pezzi():
    cal, P = M.prezzi(); H, f20 = M.posizioni(cal, P); C = Conto(cal, P, da='2016-05-02')
    N, G = M.quote(M.QA)(H); m = C.molt(N, G)                         # moltiplicatore con la storia dal 2016, come nella 224
    def tet(w, lim): g = np.abs(w).sum(1); return w * np.where(g > lim, lim / np.maximum(g, 1e-12), 1.0)[:, None]
    P3 = {'conto224': (tet(N * m[:, None], 1.9), tet(G * m[:, None], 1.9)), 'vix': H['VIX'], 'feste': (2 * H['20'][0], 2 * H['20'][1])}
    C.i0 = int(np.searchsorted(cal, DA)); return cal, P, H, P3, C


def somma(P3, quote):
    return sum(w * P3[a][0] for a, w in quote.items()), sum(w * P3[a][1] for a, w in quote.items())


TERZI = {'conto224': 1 / 3, 'vix': 1 / 3, 'feste': 1 / 3}


def anni(x): return {int(a): round(100 * float((1 + g).prod() - 1), 2) for a, g in x.groupby(x.index.year)}


def nw(y, rit=20, tetto=False):
    """t di Newey e West come nell'esame: Sharpe annuo x radice(giorni efficaci/252)."""
    v = np.asarray(y, float); n = len(v); u = v - v.mean(); s = u @ u / n; lunga = s + sum(2 * (1 - k / (rit + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, rit + 1)); r = s / lunga
    if tetto: r = min(r, 1.0)
    ne = max(3, int(round(n * r))); sh = v.mean() / v.std(ddof=1) * math.sqrt(252); return sh * math.sqrt(ne / 252), ne, sh


def prob(sh, ne, v, soglia=0.0):
    from scipy.stats import norm
    a = pd.Series(v).skew(); c = pd.Series(v).kurt() + 3; s, s0 = sh / math.sqrt(252), soglia / math.sqrt(252); return float(norm.cdf((s - s0) * math.sqrt(ne - 1) / math.sqrt(max(1e-12, 1 - a * s + (c - 1) / 4 * s * s))))


def misura(x, c, spy=None):
    e = np.r_[1.0, np.cumprod(1 + x.to_numpy())]; dd = (e / np.maximum.accumulate(e) - 1).min(); y = x - c.reindex(x.index); t, ne, sh = nw(y); tt, _, _ = nw(y, tetto=True)
    r = {'annuo': round(float(100 * (e[-1] ** (252 / len(x)) - 1)), 2), 'discesa': round(float(100 * dd), 2), 'sharpe': round(float(sh), 3), 't': round(float(t), 2), 't_tetto': round(float(tt), 2), 'p0': round(prob(sh, ne, y), 4)}
    if spy is not None and not np.allclose(x, spy.reindex(x.index)):
        ys = (spy - c).reindex(x.index); shs = ys.mean() / ys.std(ddof=1) * math.sqrt(252); d = x - spy.reindex(x.index); td, nd, sd = nw(d); r |= {'p_a': round(prob(sh, min(ne, len(x)), y, shs), 4), 'p_diff_senza_sconto': round(prob(sd, min(nd, len(x)), d), 4)}
    return r


def oltre(x, c):
    """Anno per anno oltre gli interessi: somma annualizzata (come l'esame) e composto."""
    y = x - c.reindex(x.index); r = {}
    for a, g in y.groupby(y.index.year): r[int(a)] = (round(float(g.mean() * 25200), 2), round(float(100 * ((1 + x[g.index]).prod() - (1 + c.reindex(g.index)).prod())), 2))
    return r
