"""Conteggio con tutti i filtri delle regole, per 2016, 2019, 2021, 2023. Nessun rendimento."""
import re, runpy, sys, io, contextlib
import numpy as np, pandas as pd
sys.path.insert(0, '/home/user/agentic_trading_system')
sys.path.insert(0, '/home/user/agentic_trading_system/stock/ricerca/dati/p358/tmp')

T = '/home/user/agentic_trading_system/stock/ricerca/dati/p358/tmp/'
s = open(T + 'conta.py').read()
s = s.replace("& t.ACCESSION_NUMBER", "& t.ACCESSION_NUMBER")
s = s.replace("buona = (", "buona = (~x.str.contains(r'charit|donat|family|estate planning|trust for') & ")
s = s.replace("pd.Timestamp('2018-06-01')", "pd.Timestamp('2016-01-01')").replace("pd.Timestamp('2021-12-31')", "pd.Timestamp('2024-12-31')")
s = s.replace("casi.csv", "casi_finale.csv")
open(T + 'conta2.py', 'w').write(s)
qs = [f'{a}q{i}' for a in (2016, 2019, 2021, 2023) for i in range(1, 5)]
sys.argv = ['conta2.py'] + qs
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(T + 'conta2.py')
e = g['e']
f = e[(e.prezzo >= 5) & (e.dollari >= 2e6) & (e.rapporto >= 1.0)].sort_values('filed')
print('casi con tutti i filtri:', f.filed.dt.year.value_counts().sort_index().to_dict(), 'società', f.groupby(f.filed.dt.year).cik.nunique().to_dict())
print('per mese 2016:', f[f.filed.dt.year == 2016].filed.dt.month.value_counts().sort_index().to_dict())
print('prezzo > 500:', int((f.prezzo > 500).sum()), '| > 250:', int((f.prezzo > 250).sum()), '| quota sotto 20 $ al giorno-milioni:', round(float((f.dollari < 5e6).mean()), 2))
for tenuta, posti in ((63, 20), (20, 10)):
    # posti occupati: una posizione per società, le eccedenti si saltano
    cal = pd.bdate_range('2016-01-01', '2024-03-31')
    aperte, presi, occ = {}, {}, {}
    salt = 0
    for giorno, v in f.groupby('filed'):
        i = cal.searchsorted(giorno, side='right')
        aperte = {k: u for k, u in aperte.items() if u > i}
        for r in v.sort_values('rapporto', ascending=False).itertuples():
            if r.cik in aperte:
                continue
            if len(aperte) >= posti:
                salt += 1
                continue
            aperte[r.cik] = i + tenuta
            presi.setdefault(giorno.year, []).append(i)
    print(f'tenuta {tenuta}, {posti} posti: aperture', {k: len(v) for k, v in presi.items()}, 'saltate per posti pieni', salt,
          '| posti medi occupati', {k: round(len(v) * tenuta / 252, 1) for k, v in presi.items()})
