"""Prova 277: le societa' dove si lavora meglio. Regole in REGOLE.md, letture in AMBIGUITA.md.

  python3 prova.py controlli   -> solo controlli dei dati sui titoli in portafoglio (nessun rendimento del conto)
  python3 prova.py             -> V1, V2, 1.000 panieri a caso, esame intero; scrive risultati.json, RISULTATI.md, varianti.csv
"""
import csv, json, sys, re, math, hashlib, datetime as dt, collections, warnings
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/agentic_trading_system')
sys.path.insert(0, '/home/user/agentic_trading_system/stock/ricerca/prova_277')
from stock.ricerca import serie_complete as S
from stock.ricerca.rettifiche import correggi
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio

QUI = '/home/user/agentic_trading_system/stock/ricerca/prova_277/'
BASE, SEME, GIRI = 10000.0, 277, 1000
SEC, FINRA, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043
FONDI = re.compile(r'\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|\bIndex\b|Invesco QQQ', re.I)


class Dati:
    def __init__(self):
        p = S.barre()
        p = p[p.dollari > 0]
        self.simbolo = p.groupby('col').simbolo.first()
        T = {k: p.pivot(index='data', columns='col', values=k) for k in ('o_a', 'c_a', 'c_r', 'dollari')}
        del p
        self.giorni = T['c_a'].index
        self.cols = list(T['c_a'].columns)
        self.i = {c: n for n, c in enumerate(self.cols)}
        raw_su_corr = (T['c_r'] / T['c_a']).to_numpy()          # prima di correggi(): rapporto fra prezzo grezzo e corretto
        C, O = T['c_a'], T['o_a']
        # correggi() riconosce i simboli: si passa a gruppi di colonne con simbolo unico
        giro = self.simbolo.groupby(self.simbolo).cumcount()
        for k in sorted(giro.unique()):
            cols = giro.index[giro == k]
            nomi = self.simbolo[cols].tolist()
            c, o = C[cols].set_axis(nomi, axis=1), O[cols].set_axis(nomi, axis=1)
            cc, oo = correggi(c, o)
            C[cols], O[cols] = cc.to_numpy(), oo.to_numpy()
        self.presente = C.notna().to_numpy()
        self.ultimo = np.array([np.flatnonzero(self.presente[:, j])[-1] for j in range(len(self.cols))])
        self.O, self.C = O.to_numpy(), C.ffill().to_numpy()
        self.grezzo_o = self.O * raw_su_corr
        self.grezzo_c = pd.DataFrame(T['c_r']).ffill().to_numpy()
        D = T['dollari']
        self.medi = D.rolling(63, min_periods=1).mean().to_numpy()   # fino al giorno compreso
        self.cont = contanti_giornalieri(self.giorni).to_numpy()
        self.legame = pd.read_parquet(S.LEGAME)
        t = pd.read_csv(S.DATI / 'titoli_alpaca.csv', keep_default_na=False)
        fondi = set(t.simbolo[t.nome.str.contains(FONDI)])
        self.fondo = np.array([self.simbolo[c] in fondi for c in self.cols])
        self._top = {}

    def societa(self, k):
        """Colonne con una societa' nel legame al giorno k."""
        x = pd.DataFrame({'data': self.giorni[k], 'col': self.cols})
        x = S.attacca_serie(x, self.legame)
        return x.cik.notna().to_numpy() & ~self.fondo

    def top100(self, k):
        if k not in self._top:
            v = np.where(self.societa(k - 1) & self.presente[k - 1], self.medi[k - 1], np.nan)
            v = np.nan_to_num(v, nan=-1.0)
            self._top[k] = set(np.argsort(v)[::-1][:100].tolist())
        return self._top[k]


def spese(D, k, j, valore, grezzo, vendita):
    """Spese in dollari di uno scambio di `valore` dollari sul titolo j il giorno k."""
    azioni = valore / grezzo
    s = valore * (0.0002 if j in D.top100(k) else 0.0005) + azioni * ASTA
    if vendita:
        s += valore * SEC + min(azioni * FINRA, FINRA_MAX)
    return s


def conto(D, piano, dettaglio=False):
    """piano: lista di (giorno d'entrata k, colonne). Rende il valore del conto a ogni chiusura, le spese e gli scambi."""
    n = len(D.giorni)
    eq = np.empty(n); cassa = BASE; q = {}; cambi = dict(piano); totale = 0.0; scambi = 0; uscite = []; pesi = []
    for k in range(n):
        cassa *= 1 + D.cont[k]
        if k in cambi:
            nuovi = [j for j in cambi[k] if D.presente[k, j] and D.O[k, j] > 0]
            prezzo = {j: D.O[k, j] for j in set(nuovi) | set(q) if D.presente[k, j]}
            for j in list(q):
                if j not in prezzo:
                    prezzo[j] = D.C[k - 1, j]
            vale = {j: q[j] * prezzo[j] for j in q}
            patrimonio = cassa + sum(vale.values())
            costo = 0.0
            for _ in range(3):
                obiettivo = (patrimonio - costo) / len(nuovi)
                diff = {j: (obiettivo if j in nuovi else 0.0) - vale.get(j, 0.0) for j in set(nuovi) | set(q)}
                costi = {j: spese(D, k, j, abs(v), D.grezzo_o[k, j] if D.presente[k, j] else D.grezzo_c[k - 1, j], v < 0)
                         for j, v in diff.items() if abs(v) > 0.005}
                costo = sum(costi.values())
            totale += costo; scambi += len(costi)
            q = {j: obiettivo / prezzo[j] for j in nuovi}
            cassa = patrimonio - costo - obiettivo * len(nuovi)
        for j in list(q):
            if D.ultimo[j] == k and k < n - 1:                       # ultima barra: la societa' esce dalla borsa
                v = q.pop(j) * D.C[k, j]
                c = spese(D, k, j, v, D.grezzo_c[k, j], True)
                cassa += v - c; totale += c; scambi += 1
                uscite.append((D.simbolo[D.cols[j]], str(D.giorni[k].date())))
        eq[k] = cassa + sum(x * D.C[k, j] for j, x in q.items())
    return (eq, totale, scambi, uscite) if dettaglio else eq


def rendimenti(D, eq):
    return pd.Series(eq / np.concatenate([[BASE], eq[:-1]]) - 1, index=D.giorni)


def discesa(eq):
    e = np.concatenate([[BASE], eq])
    return float((e / np.maximum.accumulate(e) - 1).min())


def piani(D):
    L = list(csv.DictReader(open(QUI + 'legami.csv')))
    can = {}
    for r in L:
        if r['simbolo']:
            can[r['nome']] = r['simbolo']
    can['Quicken Loans'] = 'RKT'
    anno = {a: {can.get(r['nome'], r['nome']) for r in L if r['anno'] == str(a)} for a in range(2015, 2025)}
    v1, v2, info = [], [], []
    for a in range(2016, 2025):
        righe = [r for r in L if r['anno'] == str(a)]
        g = pd.Timestamp(righe[0]['data_annuncio'])
        k = int(np.flatnonzero(D.giorni > g)[4])
        cols = {}
        for r in righe:
            if r['col']:
                cols[D.i[r['col']]] = r
        due = [j for j, r in cols.items() if can[r['nome']] in anno[a - 1]]
        v1.append((k, sorted(cols))); v2.append((k, sorted(due)))
        info.append(dict(anno=a, annuncio=str(g.date()), k=k, entrata=str(D.giorni[k].date()), nomi=len(righe), quotate=len(cols),
                         private_o_non_quotate=len(righe) - len(cols), comprate_v1=int(sum(D.presente[k, j] for j in cols)),
                         comprate_v2=int(sum(D.presente[k, j] for j in due)),
                         senza_barra=[D.simbolo[D.cols[j]] for j in cols if not D.presente[k, j]]))
    return v1, v2, info


def controlli(D):
    v1, _, info = piani(D)
    strani, fine, diversi = [], [], []
    for n, (k, cols) in enumerate(v1):
        h = v1[n + 1][0] if n + 1 < len(v1) else len(D.giorni) - 1
        for j in cols:
            c = D.C[k:h + 1, j]
            r = c[1:] / c[:-1] - 1
            for t in np.flatnonzero(np.abs(np.nan_to_num(r)) > 0.30):
                i = k + t + 1
                strani.append((D.simbolo[D.cols[j]], str(D.giorni[i].date()), round(float(r[t]), 3), round(float(D.grezzo_c[i, j] / D.grezzo_c[i - 1, j] - 1), 3)))
            g_ = D.grezzo_c[k + 1:h + 1, j] / D.grezzo_c[k:h, j] - 1
            for t in np.flatnonzero((np.abs(np.nan_to_num(r)) > 0.08) & (np.abs(np.nan_to_num(r - g_)) > 0.06)):
                diversi.append((D.simbolo[D.cols[j]], str(D.giorni[k + t + 1].date()), round(float(r[t]), 3), round(float(g_[t]), 3)))
            if D.ultimo[j] < h:
                fine.append((D.simbolo[D.cols[j]], str(D.giorni[D.ultimo[j]].date())))
    print('entrate', [(x['entrata'], x['comprate_v1'], x['comprate_v2']) for x in info])
    print('senza barra', [(x['anno'], x['senza_barra']) for x in info if x['senza_barra']])
    print('mosse oltre il 30% (simbolo, giorno, corretta, grezza):', strani)
    print('serie finite:', sorted(set(fine)))
    print('corretta diversa dalla grezza:', sorted(set(diversi)))


def a_caso(D, v1, info, eq1, spy_tot, spy_dd):
    rng = np.random.default_rng(SEME)
    inq = []
    for (k, cols), x in zip(v1, info):
        a = int(np.flatnonzero(D.giorni <= pd.Timestamp(x['annuncio']))[-1])
        ok = D.presente[a] & D.presente[k] & (D.societa(a) | np.isin(np.arange(len(D.cols)), cols)) & ~D.fondo
        u = np.flatnonzero(ok)
        dec = np.ceil(pd.Series(D.medi[a, u]).rank(method='first').to_numpy() / len(u) * 10).astype(int)
        di = dict(zip(u.tolist(), dec.tolist()))
        miei = [j for j in cols if D.presente[k, j]]
        serve = collections.Counter(di[j] if j in di else 10 for j in miei)
        inq.append((k, {d: u[dec == d] for d in serve}, serve))
        x['universo_a_caso'] = len(u); x['fasce'] = dict(sorted((int(d), c) for d, c in serve.items()))
    fin, dd = np.empty(GIRI), np.empty(GIRI)
    for g in range(GIRI):
        piano = [(k, sorted(int(j) for d, c in serve.items() for j in rng.choice(gr[d], c, replace=False))) for k, gr, serve in inq]
        eq = conto(D, piano)
        fin[g], dd[g] = eq[-1] / BASE - 1, discesa(eq)
    tot1 = eq1[-1] / BASE - 1
    passa = (fin > spy_tot) & (dd >= spy_dd)
    return dict(giri=GIRI, seme=SEME, quota_che_passa_il_criterio_1=float(passa.mean()), quota_con_rendimento_non_sotto_V1=float((fin >= tot1).mean()),
                quota_con_rendimento_sopra_spy=float((fin > spy_tot).mean()), quota_con_discesa_non_peggiore=float((dd >= spy_dd).mean()),
                rendimento_mediano=float(np.median(fin)), rendimento_95=float(np.quantile(fin, .95)), discesa_mediana=float(np.median(dd)))


def tronca(x, confronto, cont):
    """t e probabilita' con i giorni efficaci mai sopra i giorni veri."""
    r = E.esame(x, confronto=confronto, contanti=cont)
    m, iv = r['misure'], r['in_vigore']
    n = min(iv['giorni_efficaci'], len(x))
    out = dict(giorni_efficaci=n, t=m['sharpe'] * math.sqrt(n / E.GIORNI), p=E.prob_non_fortuna(m['sharpe'], n, m['asimmetria'], m['curtosi']))
    if confronto is not None:
        out['p_battere_spy'] = E.prob_non_fortuna(m['sharpe'], n, m['asimmetria'], m['curtosi'], soglia_annua=r['confronto_spy']['misure']['sharpe'])
    return out


def settori(D):
    from classifiche import fortune
    L = list(csv.DictReader(open(QUI + 'legami.csv')))
    out = {}
    for a in range(2016, 2025):
        ind = {}
        for v in fortune(a)[0]:
            d = v.get('data') or '{}'
            d = json.loads(d) if isinstance(d, str) else d
            import html
            ind[html.unescape(v['title'])] = d.get('Industry') or d.get('industry') or 'non scritto'
        c = collections.Counter(ind.get(r['nome'], 'non scritto') for r in L if r['anno'] == str(a) and r['col'])
        tot = sum(c.values())
        out[a] = {k: round(v / tot, 3) for k, v in c.most_common()}
    return out


def calcola():
    D = Dati()
    v1, v2, info = piani(D)
    eq1, sp1, ns1, us1 = conto(D, v1, True)
    eq2, sp2, ns2, us2 = conto(D, v2, True)
    x1, x2 = rendimenti(D, eq1), rendimenti(D, eq2)
    s = pd.read_csv(S.DATI / 'SPY.csv', parse_dates=['Date']).set_index('Date')['Adj Close']
    s = s[s.index <= '2024-12-31']
    spy = s.pct_change().reindex(D.giorni)
    assert spy.notna().all(), 'giorni senza SPY'
    eqs = BASE * np.cumprod(1 + spy.to_numpy())
    cont = pd.Series(D.cont, index=D.giorni)
    sh = [E.sharpe(x1 - cont), E.sharpe(x2 - cont)]
    shd = [E.sharpe(x1 - spy), E.sharpe(x2 - spy)]
    out = dict(info=info, sharpe_versioni=sh, sharpe_differenze=shd)
    primo = v1[0][0]
    for nome, x, eq, sp, ns, us, piano, diff in (('V1', x1, eq1, sp1, ns1, us1, v1, x1 - spy), ('V2', x2, eq2, sp2, ns2, us2, v2, x2 - spy), ('SPY', spy, eqs, 0, 0, [], None, None)):
        anni = {}
        for a, g in x.groupby(x.index.year):
            c = cont[g.index]; z = spy[g.index]
            anni[int(a)] = dict(rendimento=float((1 + g).prod() - 1), oltre_interessi_composto=float((1 + g).prod() - (1 + c).prod()),
                                somma_oltre=float((g - c).sum()), spy=float((1 + z).prod() - 1))
        e = eq[primo - 1:] / eq[primo - 1]
        v = dict(finale=float(eq[-1]), totale=float(eq[-1] / BASE - 1), annuo=float((eq[-1] / BASE) ** (252 / len(eq)) - 1), discesa=discesa(eq),
                 sharpe_oltre=E.sharpe(x - cont), spese=float(sp), scambi=int(ns), uscite=us, anni=anni,
                 dalla_prima_entrata=dict(totale=float(e[-1] - 1), discesa=float((e / np.maximum.accumulate(e) - 1).min())))
        if nome != 'SPY':
            r = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=2)
            v['esame'] = r
            v['giudizio'] = giudizio(r)
            d = E.esame(diff, sharpe_versioni=shd, n_versioni=2)
            v['differenza'] = dict(sharpe=d['misure']['sharpe'], sconto=d['esame']['sconto'], annuo_somma=d['misure']['annuo_somma'],
                                   t=d['in_vigore']['t_robusto'], giorni_efficaci=d['in_vigore']['giorni_efficaci'])
            v['tronca'] = tronca(x, spy, cont)
            v['anni_in_perdita_composti'] = [a for a, z in anni.items() if not z['oltre_interessi_composto'] > 0]
            v['nomi_per_anno'] = [len([j for j in cols if D.presente[k, j]]) for k, cols in piano]
        out[nome] = v
    out['a_caso'] = a_caso(D, v1, info, eq1, out['SPY']['totale'], out['SPY']['discesa'])
    out['settori'] = settori(D)
    pd.DataFrame(dict(data=D.giorni, V1=eq1, V2=eq2, SPY=eqs)).to_csv(QUI + 'conto_giorno_per_giorno.csv', index=False)
    json.dump(out, open(QUI + 'risultati.json', 'w'), indent=1, default=float)
    registra(out, len(D.giorni))
    for n in ('V1', 'V2', 'SPY'):
        v = out[n]
        print(n, f"finale {v['finale']:.0f} tot {v['totale']:.3f} dd {v['discesa']:.3f} sh {v['sharpe_oltre']:.3f}", v.get('giudizio', {}).get('scritta', ''))
    v = out['V1']
    print('p battere spy', v['esame']['confronto_spy']['probabilita_di_battere_lo_spy'], 'diff', v['differenza']['sconto'])
    print('troncati', v['tronca'])
    print('a caso', {k: round(z, 3) for k, z in out['a_caso'].items()})


def registra(out, giorni):
    f = QUI + 'varianti.csv'
    import os
    nuovo = not os.path.exists(f)
    with open(f, 'a', newline='') as fh:
        w = csv.writer(fh)
        if nuovo:
            w.writerow('ora_utc prova variante parametri impronta scala seme giorni totale discesa sharpe_oltre spese_dollari esito note'.split())
        for n, par in (('V1', 'tutta la classifica quotata, quote uguali, cambio annuale, entrata 5 giorni di borsa dopo'),
                       ('V2', 'solo presenti anche l anno prima, quote uguali, cambio annuale, entrata 5 giorni di borsa dopo')):
            v = out[n]
            w.writerow([dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M:%S'), 277, n, par, hashlib.sha1(par.encode()).hexdigest()[:10], 'giorno', SEME, giorni,
                        round(v['totale'], 4), round(v['discesa'], 4), round(v['sharpe_oltre'], 4), round(v['spese'], 2), v['giudizio']['scritta'], ''])


if __name__ == '__main__':
    warnings.filterwarnings('ignore', category=FutureWarning)
    warnings.filterwarnings('ignore', category=RuntimeWarning)
    controlli(Dati()) if sys.argv[1:] == ['controlli'] else calcola()
