"""Conta i casi: distribuzioni di azioni ai soci dai moduli 4 (codice J). Nessun rendimento."""
import re, sys, zipfile
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/agentic_trading_system')

D = '/home/user/agentic_trading_system/stock/ricerca/dati/p358/tmp/zip/'
T = '/home/user/agentic_trading_system/stock/ricerca/dati/p358/tmp/'
R = '/home/user/agentic_trading_system/stock/ricerca/dati/'


def leggi(q, nome, colonne):
    with zipfile.ZipFile(D + q + '.zip') as z:
        with z.open(nome) as f:
            return pd.read_csv(f, sep='\t', dtype=str, usecols=colonne, quoting=3, on_bad_lines='skip')


def casi(q):
    s = leggi(q, 'SUBMISSION.tsv', ['ACCESSION_NUMBER', 'FILING_DATE', 'DOCUMENT_TYPE', 'ISSUERCIK', 'ISSUERTRADINGSYMBOL'])
    s = s[s.DOCUMENT_TYPE == '4']
    t = leggi(q, 'NONDERIV_TRANS.tsv', ['ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES', 'TRANS_ACQUIRED_DISP_CD'])
    t = t[(t.TRANS_CODE == 'J') & t.ACCESSION_NUMBER.isin(s.ACCESSION_NUMBER)]
    f = leggi(q, 'FOOTNOTES.tsv', ['ACCESSION_NUMBER', 'FOOTNOTE_TXT'])
    f = f[f.ACCESSION_NUMBER.isin(t.ACCESSION_NUMBER)].copy()
    x = f.FOOTNOTE_TXT.fillna('').str.lower()
    buona = (~x.str.contains(r'charit|donat|family|estate planning|trust for') & x.str.contains('distribut') & x.str.contains(r'partners\b|members\b') &
             x.str.contains(r'pro[ -]rata|no consideration|without consideration|without (?:the )?payment|in[ -]kind'))
    testo = f[buona].groupby('ACCESSION_NUMBER').FOOTNOTE_TXT.first()
    o = leggi(q, 'REPORTINGOWNER.tsv', ['ACCESSION_NUMBER', 'RPTOWNERNAME', 'RPTOWNER_RELATIONSHIP'])
    ente = o.RPTOWNERNAME.fillna('').str.contains(
        r'\bL\.?P\b|\bLP\b|L\.L\.C|\bLLC\b|\bFund\b|Partners|Capital|Venture|Invest|Holdings|Associates|Equity|\bLtd\b|Limited|Management|\bGP\b|\bCo\b|Inc\b', case=False, regex=True)
    ente = set(o[ente].ACCESSION_NUMBER)
    chi = o.groupby('ACCESSION_NUMBER').RPTOWNERNAME.first()
    ok = set(testo.index) & ente & set(t[t.TRANS_ACQUIRED_DISP_CD == 'D'].ACCESSION_NUMBER)
    t = t[t.ACCESSION_NUMBER.isin(ok)].merge(s, on='ACCESSION_NUMBER')
    t['testo'] = t.ACCESSION_NUMBER.map(testo)
    t['chi'] = t.ACCESSION_NUMBER.map(chi)
    return t


t = pd.concat([casi(q) for q in sys.argv[1:]], ignore_index=True)
t['quote'] = pd.to_numeric(t.TRANS_SHARES, errors='coerce').fillna(0)
t['filed'] = pd.to_datetime(t.FILING_DATE, format='%d-%b-%Y')
t['quando'] = pd.to_datetime(t.TRANS_DATE, format='%d-%b-%Y', errors='coerce')
t = t[(t.filed - t.quando).dt.days.between(0, 10)]
t['cik'] = t.ISSUERCIK.astype('int64')
# righe uguali in moduli diversi (più dichiaranti) contano una volta
t = t.drop_duplicates(['cik', 'quando', 'quote', 'TRANS_ACQUIRED_DISP_CD'])
t['netto'] = np.where(t.TRANS_ACQUIRED_DISP_CD == 'D', t.quote, -t.quote)
g = t.groupby(['cik', 'filed'], as_index=False).agg(netto=('netto', 'sum'), sim=('ISSUERTRADINGSYMBOL', 'first'), chi=('chi', 'first'), testo=('testo', 'first'), quando=('quando', 'min'), acc=('ACCESSION_NUMBER', 'first'))
print('moduli-giorno', len(g), g.filed.dt.year.value_counts().sort_index().to_dict(), 'società', g.cik.nunique())
g = g[g.netto > 0]
# un caso per società ogni 5 sedute (7 giorni di calendario dal primo)
g = g.sort_values(['cik', 'filed'])
tieni, ult = [], {}
for i, r in g.iterrows():
    if r.cik not in ult or (r.filed - ult[r.cik]).days > 7:
        tieni.append(i)
        ult[r.cik] = r.filed
e = g.loc[tieni].copy()
print('casi distinti', len(e), e.filed.dt.year.value_counts().sort_index().to_dict())

b = pd.read_parquet(R + 'barre_tutte.parquet', columns=['col', 'data', 'c_r', 'dollari'], filters=[('data', '>=', pd.Timestamp('2016-01-01')), ('data', '<=', pd.Timestamp('2024-12-31'))])
L = pd.read_parquet(R + 'legame_tutte.parquet')
L = L[L.cik.isin(e.cik)]
per = {k: v.sort_values('data') for k, v in b[b.col.isin(L.col)].groupby('col')}
out = []
for r in e.itertuples():
    m = L[(L.cik == r.cik) & (L.da <= r.filed) & (L.a >= r.filed)]
    best = None
    for col in m.col.unique():
        v = per.get(col)
        if v is None:
            continue
        v = v[(v.data < r.filed) & (v.dollari > 0)].tail(60)
        if len(v) < 40 or (r.filed - v.data.iloc[-1]).days > 10:
            continue
        d = v.dollari.median()
        if best is None or d > best[0]:
            best = (d, v.c_r.iloc[-1], (v.dollari / v.c_r).median(), col, v.data.iloc[-1])
    if best:
        out.append((r.Index, *best))
o = pd.DataFrame(out, columns=['i', 'dollari', 'prezzo', 'pezzi', 'col', 'ieri']).set_index('i')
e = e.join(o)
print('con serie di prezzi e 40 sedute prima:', e.col.notna().sum(), e[e.col.notna()].filed.dt.year.value_counts().sort_index().to_dict())
e['rapporto'] = e.netto / e.pezzi
f = e[(e.prezzo >= 5) & (e.dollari >= 2e6)]
print('prezzo >= 5 e 2 milioni al giorno:', len(f), f.filed.dt.year.value_counts().sort_index().to_dict())
print('rapporto quote distribuite / scambi di un giorno, quantili:', f.rapporto.quantile([.1, .25, .5, .75, .9]).round(2).to_dict())
for s in (0.10, 0.25, 0.5, 1.0):
    k = f[f.rapporto >= s]
    print('rapporto >=', s, ':', len(k), k.filed.dt.year.value_counts().sort_index().to_dict(), 'società', k.cik.nunique())
e.to_csv(T + 'casi_finale.csv', index=False)
