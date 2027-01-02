"""Prova 358: il conto giorno per giorno (venduti più IWM, per la C anche lo SPY). Usato da prova.py."""
import contextlib, io, sys
import numpy as np, pandas as pd

sys.path.insert(0, '/home/user/agentic_trading_system')
from stock.ricerca.rettifiche import correggi
from stock.ricerca.contanti import contanti_giornalieri
import casi as K

VERSIONI = {'A': dict(tenuta=63, posti=20, peso=0.05, spy=False), 'B': dict(tenuta=20, posti=10, peso=0.10, spy=False), 'C': dict(tenuta=63, posti=20, peso=0.025, spy=True)}
SEC, FINRA, ASTA, DEBITO = 20.6e-6, 0.000166, 0.0043, 0.0675


class Mercato:
    def __init__(self, b):
        g = pd.DatetimeIndex(K.giorni())
        self.g, self.N = g, len(g)
        self.b, self.serie = b, {}
        for nome in ('SPY', 'IWM'):
            y = pd.read_csv(K.R + f'yahoo_{nome}.csv', parse_dates=['Date']).set_index('Date')
            prima = y.AdjClose[y.index < g[0]].iloc[-1]
            y = y.reindex(g)
            setattr(self, nome, dict(o=(y.Open * y.AdjClose / y.Close).to_numpy(), c=y.AdjClose.to_numpy(), r=y.Close.to_numpy(), prima=prima))
            assert not np.isnan(y.AdjClose).any()
        self.r = contanti_giornalieri(g).to_numpy()
        self.gg = np.r_[0, np.diff(g.to_numpy()).astype('timedelta64[D]').astype(int)]
        sett = g.isocalendar().week.to_numpy()
        self.fine_sett = np.r_[sett[1:] != sett[:-1], True]
        mese = g.month.to_numpy()
        self.primo_mese = np.r_[False, mese[1:] != mese[:-1]]
        tot = b.groupby([b.data.dt.to_period('M'), 'col']).dollari.sum()
        self.top = {m: set(v.nlargest(100).index.get_level_values(1)) for m, v in tot.groupby(level=0)}
        self.mese_prima = [m - 1 for m in g.to_period('M')]
        self.gruppi = b.groupby('col', sort=False)

    def carica(self, cols):
        mancano = [c for c in cols if c not in self.serie]
        if not mancano:
            return
        d = self.b[self.b.col.isin(set(mancano))]
        for col, v in d.groupby('col', sort=False):
            v = v.set_index('data')
            sim = v.simbolo.iloc[0]
            C, O = pd.DataFrame({sim: v.c_a}), pd.DataFrame({sim: v.o_a})
            with contextlib.redirect_stdout(io.StringIO()):
                C, O = correggi(C, O)
            a = pd.DataFrame(dict(o=O[sim], c=C[sim], r=v.c_r)).reindex(self.g)
            self.serie[col] = (a.o.to_numpy(), a.c.to_numpy(), a.r.to_numpy(), int(np.flatnonzero(~np.isnan(a.c.to_numpy())).max()))

    def scarto(self, col, i):
        return 0.0002 if col in self.top.get(self.mese_prima[i], ()) else 0.0005


def prima_di(a, i, n=1):
    """Gli ultimi n valori finiti prima del giorno i."""
    v = a[max(0, i - 40):i]
    return v[~np.isnan(v)][-n:]


def coda(m, f):
    e = np.searchsorted(m.g.to_numpy(), f.filed.to_numpy(), side='right')
    f = f.assign(e=e).sort_values(['e', 'rapporto'], ascending=[True, False])
    out = {}
    for r in f.itertuples():
        if r.e < m.N:
            out.setdefault(r.e, []).append((r.col, r.cik, r.filed))
    return out


def gira(m, queue, tenuta, posti, peso, spy, prestito=0.03, compensa=False, sorteggio=None, rng=None):
    N = m.N
    E, E_prima = 10000.0, 10000.0
    pos, iwm, sp = {}, 0.0, 0.0                      # iwm e sp in unità del prezzo corretto
    spese = dict(scarto=0.0, tasse=0.0, prestito=0.0, debito=0.0)
    interessi, ret, corto, lordo = 0.0, np.zeros(N), np.zeros(N), np.zeros(N)
    salt = dict(posti=0, aperta=0, sotto10=0, barra=0, limite=0, margine=0, aumento_saltato=0, vuoto=0)
    fatte = []
    I, S = m.IWM, m.SPY

    def paga(valore, quote, scarto, vendita):
        nonlocal E
        a = valore * scarto + ASTA * quote
        t = (valore * SEC + min(FINRA * quote, 8.3)) if vendita else 0.0
        spese['scarto'] += a
        spese['tasse'] += t
        E -= a + t

    def etf(unita, nuovo_valore, dati, i):
        """Porta un fondo al valore voluto (al prezzo di chiusura); rende le nuove unità."""
        d = nuovo_valore - unita * dati['c'][i]
        if abs(d) > 1e-9:
            paga(abs(d), abs(d) / dati['r'][i], 0.0002, d < 0)
        return nuovo_valore / dati['c'][i]

    def chiudi(col, i):
        nonlocal iwm
        p = pos.pop(col)
        o, c, r, _ = m.serie[p['col']]
        v = p['q'] * p['last']
        raw = prima_di(r, i + 1)[0]
        paga(v, v / raw, m.scarto(p['col'], i), False)
        esce = min(v, iwm * I['c'][i])
        if esce > 0:
            paga(esce, esce / I['r'][i], 0.0002, True)
            iwm -= esce / I['c'][i]
        fatte.append(dict(col=p['col'], cik=col, i0=p['i0'], i1=i, p0=p['p0'], p1=p['last']))

    for i in range(N):
        E_prima = E
        if i:
            lung = iwm * I['c'][i - 1] + sp * S['c'][i - 1]
            vend = sum(p['q'] * p['last'] for p in pos.values())
            inc = max(0.0, E - lung) * m.r[i]
            deb = max(0.0, lung - E - (vend if compensa else 0.0)) * DEBITO * m.gg[i] / 360
            pre = vend * prestito * m.gg[i] / 360
            E += inc - deb - pre
            interessi += inc
            spese['debito'] += deb
            spese['prestito'] += pre
            E += iwm * (I['o'][i] - I['c'][i - 1]) + sp * (S['o'][i] - S['c'][i - 1])
        for p in pos.values():
            o = m.serie[p['col']][0][i]
            if o == o:
                E -= p['q'] * (o - p['last'])
                p['last'] = o
        if i == 0 and spy:
            paga(E, E / S['r'][0], 0.0002, False)
            sp = E / S['o'][0]
        for col, cik, F in queue.get(i, ()):
            if sorteggio is not None:
                cand = [x for x in sorteggio.get(F, ()) if x[1] not in pos]
                if not cand:
                    salt['vuoto'] += 1
                    continue
                if len(pos) >= posti:
                    salt['posti'] += 1
                    continue
                col, cik = cand[rng.integers(len(cand))]
            if cik in pos:
                salt['aperta'] += 1
                continue
            if len(pos) >= posti:
                salt['posti'] += 1
                continue
            o, c, r, _ = m.serie[col]
            if not o[i] == o[i]:
                salt['barra'] += 1
                continue
            u = prima_di(c, i, 2)
            if len(u) == 2 and u[1] / u[0] - 1 <= -0.10:
                salt['sotto10'] += 1
                continue
            n = int(peso * E_prima // prima_di(r, i)[0])
            if n < 1:
                continue
            v = n * r[i] * o[i] / c[i]
            ora = sum(p['q'] * p['last'] for p in pos.values()) + iwm * I['o'][i] + sp * S['o'][i]
            if ora + 2 * v > 2.01 * E:
                salt['limite'] += 1
                continue
            paga(v, n, m.scarto(col, i), True)
            pos[cik] = dict(col=col, q=v / o[i], last=o[i], eta=0, i0=i, p0=o[i])
            paga(v, v / (I['r'][i] * I['o'][i] / I['c'][i]), 0.0002, False)
            iwm += v / I['o'][i]
        # chiusura
        E += iwm * (I['c'][i] - (I['o'][i])) + sp * (S['c'][i] - S['o'][i]) if i else sp * (S['c'][0] - S['o'][0]) + iwm * (I['c'][0] - I['o'][0])
        for p in pos.values():
            c = m.serie[p['col']][1][i]
            if c == c:
                E -= p['q'] * (c - p['last'])
                p['last'] = c
            p['eta'] += 1
        for cik in [k for k, p in pos.items() if p['eta'] >= tenuta or (m.serie[p['col']][3] <= i and i < N - 1)]:
            chiudi(cik, i)
        if m.primo_mese[i]:
            for cik, p in pos.items():
                o, c, r, _ = m.serie[p['col']]
                if not c[i] == c[i]:
                    continue
                n = int(peso * E_prima // r[i])
                d = n * r[i] - p['q'] * c[i]
                if d > 0:
                    u = prima_di(c, i, 2)
                    ora = sum(x['q'] * x['last'] for x in pos.values()) + iwm * I['c'][i] + sp * S['c'][i]
                    if (len(u) == 2 and u[1] / u[0] - 1 <= -0.10) or ora + 2 * d > 2.01 * E:
                        salt['aumento_saltato'] += 1
                        continue
                if abs(d) > 1e-9:
                    paga(abs(d), abs(d) / r[i], m.scarto(p['col'], i), d > 0)
                    p['q'] += d / c[i]
            if spy:
                sp = etf(sp, E, S, i)
        if m.fine_sett[i] or m.primo_mese[i]:
            iwm = etf(iwm, sum(p['q'] * p['last'] for p in pos.values()), I, i)
        # margine
        req = 0.3 * (iwm * I['c'][i] + sp * S['c'][i])
        for p in pos.values():
            v, raw = p['q'] * p['last'], prima_di(m.serie[p['col']][2], i + 1)[0]
            n = v / raw
            req += max(5 * n, 0.3 * v) if raw >= 5 else max(2.5 * n, v)
        if pos and E < req:
            salt['margine'] += 1
            for cik in list(pos):
                chiudi(cik, i)
        vend = sum(p['q'] * p['last'] for p in pos.values())
        corto[i] = vend / E
        lordo[i] = (vend + iwm * I['c'][i] + sp * S['c'][i]) / E
        ret[i] = E / E_prima - 1
        assert E > 0
    for p in pos.values():
        fatte.append(dict(col=p['col'], cik=None, i0=p['i0'], i1=N - 1, p0=p['p0'], p1=p['last']))
    return dict(ret=pd.Series(ret, index=m.g), spese=spese, interessi=interessi, corto=corto, lordo=lordo, salt=salt, fatte=pd.DataFrame(fatte), finale=E, quanti=len(pos))
