"""Prova 358: rendimenti delle tre versioni, informazioni accanto, segnale rimescolato, esame. Uso: python3 prova.py versioni | rimescolato"""
import csv, datetime as dt, glob, json, os, sys, warnings
import numpy as np, pandas as pd

sys.path.insert(0, '/home/user/agentic_trading_system')
sys.path.insert(0, '/home/user/agentic_trading_system/stock/ricerca/prova_358')
from stock.ricerca.prova_001.esame import esame, misure, sharpe, prob_non_fortuna
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri
import casi as K
import conto as C

QUI = '/home/user/agentic_trading_system/stock/ricerca/prova_358/'
TMP = K.B + 'tmp/'
CAMPI = ['quando', 'versione', 'che_cosa', 'operazioni', 'annuo', 'discesa', 'sharpe', 'spese', 'nota']


def registra(**r):
    nuovo = not os.path.exists(QUI + 'varianti.csv')
    with open(QUI + 'varianti.csv', 'a', newline='') as f:
        w = csv.DictWriter(f, CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow(dict(quando=dt.datetime.utcnow().strftime('%Y-%m-%d %H:%M'), **r))


def prepara():
    f = pd.read_csv(K.B + 'casi.csv', parse_dates=['filed'])
    b = pd.read_parquet(TMP + 'serie.parquet')
    m = C.Mercato(b)
    m.carica(set(f.col))
    spy = pd.Series(m.SPY['c'] / np.r_[m.SPY['prima'], m.SPY['c'][:-1]] - 1, index=m.g)
    return f, b, m, spy, contanti_giornalieri(m.g)


def mesi_su_cento(x):
    g = (1 + x).groupby(x.index.to_period('M'))
    v = g.prod()[g.size() >= 10] - 1
    return round(float((v > 0).mean() * 100), 1)


def riassunto(x, s, c, n):
    u, sp = misure(x), misure(s)
    return dict(operazioni=n, annuo=round(u['annuo_composto'] * 100, 2), discesa=round(u['discesa_max'] * 100, 1), sharpe=round(u['sharpe'], 2),
                sharpe_oltre=round(sharpe(x - c), 2), mesi=mesi_su_cento(x), spy_annuo=round(sp['annuo_composto'] * 100, 2), spy_discesa=round(sp['discesa_max'] * 100, 1),
                spy_sharpe=round(sp['sharpe'], 2), spy_sharpe_oltre=round(sharpe(s - c), 2), spy_mesi=mesi_su_cento(s))


def criterio(x, s):
    u, sp = misure(x), misure(s)
    return bool(u['annuo_composto'] > sp['annuo_composto'] and u['discesa_max'] >= sp['discesa_max'])


def anni(x, s, c):
    out = {}
    for a, g in x.groupby(x.index.year):
        i = g.index
        out[int(a)] = dict(conto=round(float((1 + g).prod() - 1) * 100, 2), spy=round(float((1 + s[i]).prod() - 1) * 100, 2), contanti=round(float((1 + c[i]).prod() - 1) * 100, 2),
                           somma_oltre=round(float((g - c[i]).sum()) * 100, 2), composto_oltre=round(float((1 + g).prod() - (1 + c[i]).prod()) * 100, 2))
    return out


def fa_versioni():
    f, b, m, spy, c = prepara()
    q = C.coda(m, f)
    giri, tutto = {}, {}
    for v, p in C.VERSIONI.items():
        giri[v] = C.gira(m, q, **p)
    sh = [sharpe(giri[v]['ret'] - c) for v in C.VERSIONI]
    sh_d = [sharpe(giri[v]['ret'] - spy) for v in C.VERSIONI]
    for v, r in giri.items():
        x = r['ret']
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            e = esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
            d = esame(x - spy, sharpe_versioni=sh_d, n_versioni=3)
        N = len(x)
        iv = e['in_vigore']
        neff = min(iv['giorni_efficaci'], N)
        ms = e['misure']
        spese = {k: round(float(val)) for k, val in r['spese'].items()}
        o = riassunto(x, spy, c, len(r['fatte']))
        o.update(criterio=criterio(x, spy), spese_dollari=spese, interessi=round(r['interessi']), finale=round(r['finale']), giudizio=giudizio(e),
                 t=round(iv['t_robusto'], 2), giorni_eff=iv['giorni_efficaci'], giorni=N, t_tetto=round(ms['sharpe'] * (neff / 252) ** 0.5, 2),
                 prob=round(iv['probabilita'], 3), prob_sconto=round(e['esame']['sconto']['probabilita'], 3),
                 prob_spy=round(e['confronto_spy']['probabilita_di_battere_lo_spy'], 3),
                 prob_spy_tetto=round(prob_non_fortuna(ms['sharpe'], neff, ms['asimmetria'], ms['curtosi'], soglia_annua=e['confronto_spy']['misure']['sharpe']), 3),
                 prob_diff=round(d['esame']['sconto']['probabilita'], 3), anni=anni(x, spy, c),
                 aperture_anno=pd.Series(m.g[r['fatte'].i0.to_numpy()].year).value_counts().sort_index().to_dict(),
                 corto_medio=round(float(r['corto'].mean()), 3), corto_max=round(float(r['corto'].max()), 3), lordo_medio=round(float(r['lordo'].mean()), 3),
                 lordo_max=round(float(r['lordo'].max()), 3), saltati=r['salt'])
        tutto[v] = o
        registra(versione=v, che_cosa='versione delle regole', operazioni=o['operazioni'], annuo=o['annuo'], discesa=o['discesa'], sharpe=o['sharpe'], spese=sum(spese.values()), nota=o['giudizio']['scritta'])
        x.to_csv(TMP + f'ret_{v}.csv')
        r['fatte'].to_csv(TMP + f'fatte_{v}.csv', index=False)
    n = pd.read_csv(K.R + 'titoli_alpaca.csv', keep_default_na=False).drop_duplicates('simbolo')
    facili = set(n.simbolo[n.facile_prestito.astype(str) == 'True'])
    qf = C.coda(m, f[f.simbolo.isin(facili)])
    info = {}
    for v, p in C.VERSIONI.items():
        for nome, extra, qq in (('prestito 0%', dict(prestito=0.0), q), ('prestito 15%', dict(prestito=0.15), q), ('solo facili da prestare oggi', {}, qf), ('debito compensato', dict(compensa=True), q)):
            r = C.gira(m, qq, **p, **extra)
            x = r['ret']
            o = riassunto(x, spy, c, len(r['fatte']))
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                e = esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
            o.update(criterio=criterio(x, spy), anni_perdita=e['esame']['anni_non_positivi'], prob_spy=round(e['confronto_spy']['probabilita_di_battere_lo_spy'], 3), t=round(e['in_vigore']['t_robusto'], 2))
            info[f'{v} {nome}'] = o
            registra(versione=v, che_cosa='informazione: ' + nome, operazioni=o['operazioni'], annuo=o['annuo'], discesa=o['discesa'], sharpe=o['sharpe'], spese='', nota='non decide')
    tutto['info'] = info
    # scarto da IWM per caso (venduti della A), dall'apertura d'entrata
    righe = []
    I = m.IWM
    for t in pd.read_csv(TMP + 'fatte_A.csv').itertuples():
        o, cl, _, _ = m.serie[t.col]
        s = pd.Series(cl).ffill().to_numpy()
        punti = [(o[t.i0], I['o'][t.i0])] + [(s[t.i0 + k - 1], I['c'][t.i0 + k - 1]) if t.i0 + k - 1 < m.N else (np.nan, np.nan) for k in (1, 5, 20, 63)]
        pz = lambda a, z: (punti[z][0] / punti[a][0]) - (punti[z][1] / punti[a][1])
        righe.append(dict(g1=pz(0, 1), s1_5=pz(0, 2), s6_20=pz(2, 3), s21_63=pz(3, 4), anno=m.g[t.i0].year))
    d = pd.DataFrame(righe)
    tutto['scarto_iwm'] = {k: dict(n=int(d[k].notna().sum()), media=round(float(d[k].mean()) * 100, 2), mediana=round(float(d[k].median()) * 100, 2),
                                  errore=round(float(d[k].std() / d[k].notna().sum() ** 0.5) * 100, 2)) for k in ('g1', 's1_5', 's6_20', 's21_63')}
    json.dump(tutto, open(TMP + 'esiti.json', 'w'), indent=1, default=str)
    for v in C.VERSIONI:
        o = tutto[v]
        print(v, {k: o[k] for k in ('operazioni', 'annuo', 'discesa', 'sharpe', 'spy_annuo', 'spy_discesa', 'criterio', 't', 't_tetto', 'prob_sconto', 'prob_spy', 'prob_diff', 'mesi', 'spy_mesi')})
        print('  ', o['giudizio']['scritta'], o['saltati'])


def bacino(f, b, m):
    """Per ogni F: le società che passano i filtri 6 e 7, quotate da non più di 5 anni."""
    L = pd.read_parquet(K.R + 'legame_tutte.parquet')
    b4 = pd.concat([pd.read_csv(x) for x in glob.glob(K.B + 'j/b4_*.csv')])
    b4 = pd.to_datetime(b4.data).groupby(b4.cik).min()
    prima = b.groupby('col').data.min()
    L = L[L.col.isin(prima.index)]
    p = prima.reindex(L.col).groupby(L.cik.to_numpy()).min()
    ipo = p.where(p > m.g[9], b4.reindex(p.index))
    print('società col 424B4 al posto della prima barra:', int(((p <= m.g[9]) & ipo.notna()).sum()), '| senza data, fuori:', int(ipo.isna().sum()))
    fondi = K.nomi_fondo() | K.CHIUSI
    date = np.sort(f.filed.unique())
    serie = {k: (v.data.to_numpy(), v.med_d.to_numpy(), v.c_r.to_numpy(), v.simbolo.iloc[0]) for k, v in b[b.col.isin(L.col)].groupby('col', sort=False)}
    righe = []
    for r in L.itertuples():
        q = ipo.get(r.cik)
        g, md, cr, sim = serie[r.col]
        if pd.isna(q) or sim in fondi or sim in ('CBX', 'IGZ', 'ZBZX'):
            continue
        F = date[(date >= np.datetime64(max(r.da, q), 'ns')) & (date <= np.datetime64(min(r.a, q + pd.DateOffset(years=5)), 'ns'))]
        F = F[F > np.datetime64(q, 'ns')]
        i = np.searchsorted(g, F) - 1
        ok = (i >= 0)
        F, i = F[ok], i[ok]
        ok = ((F - g[i]) <= np.timedelta64(10, 'D')) & (md[i] >= 2e6) & (cr[i] >= 5)
        righe += [(x, r.col, r.cik, d) for x, d in zip(F[ok], md[i][ok])]
    d = pd.DataFrame(righe, columns=['F', 'col', 'cik', 'd']).sort_values('d', ascending=False).drop_duplicates(['F', 'cik']).sort_values(['F', 'cik'])
    return {pd.Timestamp(k): list(zip(v.col, v.cik)) for k, v in d.groupby('F')}


def fa_rimescolato(giri=200):
    f, b, m, spy, c = prepara()
    sacco = bacino(f, b, m)
    n = np.array([len(sacco.get(x, ())) for x in f.filed])
    print('società nel sacco per caso: mediana', int(np.median(n)), 'minimo', int(n.min()), 'massimo', int(n.max()))
    m.carica({x[0] for v in sacco.values() for x in v})
    q = C.coda(m, f)
    rng = np.random.default_rng(358)
    out = []
    for k in range(giri):
        r = C.gira(m, q, **C.VERSIONI['A'], sorteggio=sacco, rng=rng)
        u = misure(r['ret'])
        out.append(dict(giro=k, annuo=u['annuo_composto'] * 100, discesa=u['discesa_max'] * 100, sharpe=u['sharpe'], passa=criterio(r['ret'], spy), operazioni=len(r['fatte']), corto=float(r['corto'].mean())))
    d = pd.DataFrame(out)
    d.to_csv(TMP + 'rimescolato.csv', index=False)
    a = misure(pd.read_csv(TMP + 'ret_A.csv', index_col=0, parse_dates=[0]).iloc[:, 0])['annuo_composto'] * 100
    o = dict(giri=giri, passano=int(d.passa.sum()), mediana_annuo=round(float(d.annuo.median()), 2), A_annuo=round(a, 2), quota_giri_sotto_A=round(float((d.annuo < a).mean()), 3),
             p5=round(float(d.annuo.quantile(0.05)), 2), p95=round(float(d.annuo.quantile(0.95)), 2), discesa_mediana=round(float(d.discesa.median()), 1),
             operazioni_mediane=int(d.operazioni.median()), corto_medio=round(float(d['corto'].median()), 3))
    json.dump(o, open(TMP + 'rimescolato.json', 'w'), indent=1)
    registra(versione='A', che_cosa=f'segnale rimescolato, {giri} giri', operazioni=o['operazioni_mediane'], annuo=o['mediana_annuo'], discesa=o['discesa_mediana'], sharpe='', spese='', nota=f"passano {o['passano']} su {giri}")
    print(o)


if __name__ == '__main__':
    {'versioni': fa_versioni, 'rimescolato': fa_rimescolato}[sys.argv[1]]()
