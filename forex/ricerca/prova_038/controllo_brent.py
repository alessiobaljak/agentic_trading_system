"""Controllo dei minuti del Brent (BCOUSD) usati al posto del WTI: giorni, pausa, minuto più agitato del mercoledì mattina (le scorte americane escono alle 10:30
di New York) e concordanza con il WTI negli anni in cui c'è. Nessuna coppia di valute, nessun rendimento della strategia.
Uso: PYTHONPATH=. python3 forex/ricerca/prova_038/controllo_brent.py"""
import numpy as np
import pandas as pd
from forex.ricerca.prova_038.scarica_materie import DOVE, minuti_materia

righe = []
for a in range(2016, 2025):
    minuti_materia("BCOUSD", a); b = pd.read_parquet(DOVE / f"BCOUSD_{a}.parquet"); ny = b.index.tz_localize("UTC").tz_convert("America/New_York")
    amp = np.log(b.h / b.l).to_numpy(); m = np.asarray(ny.hour * 60 + ny.minute); giorni = int((pd.Series(ny.date).value_counts() >= 60).sum())
    w = DOVE / f"WTIUSD_{a}.parquet"; c = None
    if w.exists():
        x = pd.concat([np.log(b.c).diff(), np.log(pd.read_parquet(w).c).diff()], axis=1, sort=True).dropna().resample("5min").sum(); c = round(float(np.corrcoef(x.iloc[:, 0], x.iloc[:, 1])[0, 1]), 2)
    for nome, mesi in (("inverno", [12, 1, 2]), ("estate", [5, 6, 7, 8]), ("marzo dal 9", [3])):
        k = np.asarray(ny.month.isin(mesi) & (ny.dayofweek == 2)) & (m >= 480) & (m <= 720)
        if nome == "marzo dal 9": k &= np.asarray(ny.day >= 9)
        s = pd.Series(amp[k]).groupby(m[k]).mean(); p = int(s.idxmax()); h = pd.Series(m[np.asarray(ny.month.isin(mesi) & (ny.dayofweek < 4))] // 60).value_counts()
        righe.append((a, nome, giorni, f"{p // 60}:{p % 60:02d}", " ".join(str(i) for i in range(24) if h.get(i, 0) < h.median() / 3), c))
d = pd.DataFrame(righe, columns=["anno", "stagione", "giorni", "minuto_piu_agitato_mercoledi", "ore_di_pausa_new_york", "concordanza_con_wti"])
d.to_csv("forex/ricerca/prova_038/controllo_brent.csv", index=False); print(d.to_string())
