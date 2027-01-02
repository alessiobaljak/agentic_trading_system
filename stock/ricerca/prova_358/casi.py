"""Prova 358: i casi (segnale e filtri 1-8). Nessun rendimento. Uso: python3 casi.py"""
import glob, re
import numpy as np, pandas as pd

S = '/home/user/agentic_trading_system/stock/ricerca/'
R = S + 'dati/'
B = R + 'p358/'
POSITIVE = r'pro[ -]rata|no consideration|without consideration|without (?:the )?payment|in[ -]kind'
NEGATIVE = r'charit|donat|family|estate planning|trust for'
ENTE = r'\bL\.?P\b|\bLP\b|L\.L\.C|\bLLC\b|\bFund\b|Partners|Capital|Venture|Invest|Holdings|Associates|Equity|\bLtd\b|Limited|Management|\bGP\b|\bCo\b|Inc\b'
FONDI = r'\b(?:ETF|ETN|ETP|Fund|Funds|iShares|SPDR|ProShares|Direxion|Municipal|Closed[- ]End)\b'


CHIUSI = {'BCSF'}      # società d'investimento chiusa quotata (AMBIGUITA 23)


def leggi(tipo):
    return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(B + f'j/*_{tipo}.parquet'))], ignore_index=True)


def casi(lettura='codice', nota='testo'):
    """lettura: 'codice' = distribut E (partners|members); 'larga' = uno dei tre. nota: 'testo' = il modulo esce se una nota buona ha parole escluse."""
    t, s, f, o = leggi('trans'), leggi('sub'), leggi('note'), leggi('own')
    x = f.FOOTNOTE_TXT.fillna('').str.lower()
    parole = (x.str.contains('distribut') & x.str.contains(r'partners\b|members\b')) if lettura == 'codice' else x.str.contains(r'distribut|partners\b|members\b')
    buona = parole & x.str.contains(POSITIVE)
    brutta = buona & x.str.contains(NEGATIVE)
    if nota == 'testo':
        ok_note = set(f.ACCESSION_NUMBER[buona]) - set(f.ACCESSION_NUMBER[brutta])
    else:
        ok_note = set(f.ACCESSION_NUMBER[buona & ~brutta])
    testo = f[buona & ~brutta].groupby('ACCESSION_NUMBER').FOOTNOTE_TXT.first()
    ente = set(o.ACCESSION_NUMBER[o.RPTOWNERNAME.fillna('').str.contains(ENTE, case=False, regex=True)])
    chi = o.groupby('ACCESSION_NUMBER').RPTOWNERNAME.first()
    ok = ok_note & ente & set(t.ACCESSION_NUMBER[t.TRANS_ACQUIRED_DISP_CD == 'D'])
    t = t[t.ACCESSION_NUMBER.isin(ok)].merge(s, on='ACCESSION_NUMBER')
    t['quote'] = pd.to_numeric(t.TRANS_SHARES, errors='coerce').fillna(0)
    t['filed'] = pd.to_datetime(t.FILING_DATE, format='%d-%b-%Y')
    t['quando'] = pd.to_datetime(t.TRANS_DATE, format='%d-%b-%Y', errors='coerce')
    t = t[(t.filed - t.quando).dt.days.between(0, 10)]
    t['cik'] = t.ISSUERCIK.astype('int64')
    t = t.sort_values(['filed', 'ACCESSION_NUMBER'])
    chiave = ['cik', 'quando', 'quote', 'TRANS_ACQUIRED_DISP_CD']
    t['k'] = t.groupby(chiave + ['ACCESSION_NUMBER']).cumcount()
    t = t.drop_duplicates(chiave + ['k'])
    t['netto'] = np.where(t.TRANS_ACQUIRED_DISP_CD == 'D', t.quote, -t.quote)
    t['testo'] = t.ACCESSION_NUMBER.map(testo)
    t['chi'] = t.ACCESSION_NUMBER.map(chi)
    g = t.groupby(['cik', 'filed'], as_index=False).agg(netto=('netto', 'sum'), sim=('ISSUERTRADINGSYMBOL', 'first'), emittente=('ISSUERNAME', 'first'), chi=('chi', 'first'), testo=('testo', 'first'),
                                                       quando=('quando', 'min'), acc=('ACCESSION_NUMBER', 'first'))
    g = g[(g.netto > 0) & (g.filed >= '2016-01-01') & (g.filed <= '2024-12-31')].sort_values(['cik', 'filed'])
    tieni, ult = [], {}
    for r in g.itertuples():
        if r.cik not in ult or (r.filed - ult[r.cik]).days > 7:
            tieni.append(r.Index)
            ult[r.cik] = r.filed
    return g.loc[tieni].reset_index(drop=True)


def serie():
    """Barre di tutte le serie con la mediana a 60 sedute (almeno 40) di dollari e azioni scambiate, valida dal giorno della barra."""
    b = pd.read_parquet(R + 'barre_tutte.parquet')
    b = b[(b.data <= '2024-12-31') & (b.dollari > 0) & (b.c_r > 0)].sort_values(['col', 'data']).reset_index(drop=True)
    b['pezzi'] = b.dollari / b.c_r
    m = b.groupby('col', sort=False)[['dollari', 'pezzi']].rolling(60, min_periods=40).median()
    b['med_d'], b['med_p'] = m.dollari.to_numpy(), m.pezzi.to_numpy()
    return b


def nomi_fondo():
    n = pd.read_csv(R + 'titoli_alpaca.csv', keep_default_na=False).drop_duplicates('simbolo')
    return set(n.simbolo[n.nome.str.contains(FONDI, case=False, regex=True)])


def attacca(e, b, L):
    """Filtri 6-8: la serie con la mediana dei dollari più alta fra quelle della società."""
    L = L[L.cik.isin(e.cik)]
    d = b[b.col.isin(L.col)]
    per = {k: (v.data.to_numpy(), v[['med_d', 'med_p', 'c_r']].to_numpy()) for k, v in d.groupby('col', sort=False)}
    nome = d.groupby('col', sort=False).simbolo.first().to_dict()
    gruppi = {k: v for k, v in L.groupby('cik')}
    out = []
    for r in e.itertuples():
        m, best = gruppi.get(r.cik), None
        if m is None:
            out.append((None, None, np.nan, np.nan, np.nan))
            continue
        for col in m.col[(m.da <= r.filed) & (m.a >= r.filed)].unique():
            if col not in per:
                continue
            g, v = per[col]
            i = np.searchsorted(g, np.datetime64(r.filed, 'ns')) - 1
            if i < 0 or (r.filed - pd.Timestamp(g[i])).days > 10 or not v[i, 0] > 0:
                continue
            if best is None or v[i, 0] > best[2]:
                best = (col, nome[col], v[i, 0], v[i, 1], v[i, 2])
        out.append(best or (None, None, np.nan, np.nan, np.nan))
    o = pd.DataFrame(out, columns=['col', 'simbolo', 'dollari', 'pezzi', 'prezzo'])
    return pd.concat([e.reset_index(drop=True), o], axis=1)


def filtra(e):
    e = e.assign(rapporto=e.netto / e.pezzi)
    return e[(e.prezzo >= 5) & (e.dollari >= 2e6) & (e.rapporto >= 1)]


def giorni():
    d = pd.to_datetime(pd.read_csv(R + 'yahoo_SPY.csv').Date)
    return d[(d >= '2016-01-01') & (d <= '2024-12-31')].to_numpy()


def aperture(f, b, tenuta, posti):
    """Quante posizioni si aprono (posti, una per società, regola 201, barra il giorno d'entrata). Usa solo prezzi già noti: nessun rendimento della posizione."""
    g = giorni()
    d = b[b.col.isin(f.col)]
    per = {k: (v.data.to_numpy(), v.c_a.to_numpy()) for k, v in d.groupby('col', sort=False)}
    f = f.assign(e=np.searchsorted(g, f.filed.to_numpy(), side='right')).sort_values(['e', 'rapporto'], ascending=[True, False])
    aperte, ap, occ, salt = {}, {}, np.zeros(len(g)), {'posti': 0, 'aperta': 0, '201': 0, 'senza barra': 0, 'fine dati': 0}
    for r in f.itertuples():
        if r.e >= len(g):
            salt['fine dati'] += 1
            continue
        aperte = {k: u for k, u in aperte.items() if u > r.e}
        if r.cik in aperte:
            salt['aperta'] += 1
            continue
        if len(aperte) >= posti:
            salt['posti'] += 1
            continue
        date, c = per[r.col]
        i = np.searchsorted(date, g[r.e])
        if i >= len(date) or date[i] != g[r.e]:
            salt['senza barra'] += 1
            continue
        if i >= 2 and c[i - 1] / c[i - 2] - 1 <= -0.10:
            salt['201'] += 1
            continue
        fine = r.e + tenuta
        if date[-1] < g[min(fine - 1, len(g) - 1)]:
            fine = np.searchsorted(g, date[-1]) + 1
        aperte[r.cik] = fine
        occ[r.e:fine] += 1
        y = int(str(g[r.e])[:4])
        ap[y] = ap.get(y, 0) + 1
    anni = pd.Series(occ, index=pd.DatetimeIndex(g))
    return ap, anni.groupby(anni.index.year).mean().round(1).to_dict(), salt


if __name__ == '__main__':
    b = serie()
    L = pd.read_parquet(R + 'legame_tutte.parquet')
    anni = lambda d: d.filed.dt.year.value_counts().sort_index().to_dict()
    for lettura, nota in (('larga', 'testo'), ('codice', 'codice'), ('codice', 'testo')):
        e = casi(lettura, nota)
        tutti = attacca(e, b, L)
        f = filtra(tutti)
        print(lettura, nota, 'casi', len(e), '| con serie', int(tutti.col.notna().sum()), '| con tutti i filtri', len(f), anni(f))
    fondo = f.simbolo.isin(nomi_fondo() | CHIUSI) |f.emittente.str.contains(FONDI, case=False, regex=True)
    print('fondi esclusi:', sorted(set(zip(f[fondo].simbolo, f[fondo].emittente))))
    f = f[~fondo].sort_values(['filed', 'rapporto'])
    print('CASI', len(f), anni(f), 'società', f.cik.nunique())
    print('prezzo > 500:', int((f.prezzo > 500).sum()), '| sotto 5 milioni al giorno:', round(float((f.dollari < 5e6).mean()), 2))
    for nome, (tenuta, posti) in {'A': (63, 20), 'B': (20, 10)}.items():
        ap, occ, saltati = aperture(f, b, tenuta, posti)
        print(nome, 'aperture', sum(ap.values()), ap, 'posti medi', occ, 'saltati', saltati)
    f.to_csv(B + 'casi.csv', index=False)
    b.to_parquet(B + 'tmp/serie.parquet', index=False)
