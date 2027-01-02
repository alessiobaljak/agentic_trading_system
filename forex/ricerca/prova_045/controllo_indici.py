"""Controlli sui dati degli indici: giorni di fine settimana, buchi, salti, salti che tornano indietro, chiusure vecchie a fine mese, valori ripetuti."""
from pathlib import Path
import numpy as np, pandas as pd

D = Path(__file__).resolve().parents[1] / "dati" / "p045" / "indici"
righe = []
for f in sorted(D.glob("*.csv")):
    v = f.stem
    s = pd.read_csv(f, parse_dates=["giorno"]).set_index("giorno")["chiusura"]
    r = s.pct_change()
    torna = ((r.abs() > .08) & (r.shift(-1).abs() > .08) & (np.sign(r) != np.sign(r.shift(-1))))
    mesi = pd.date_range("2014-12-31", "2024-12-31", freq="ME")
    mesi = mesi[mesi >= s.index[0]]
    vecchia = [(m - s[:m].index[-1]).days for m in mesi]
    uguali = int((s.diff() == 0).sum())
    buco = s.index.to_series().diff().dt.days.max()
    righe.append(dict(valuta=v, righe=len(s), fine_settimana=int((s.index.dayofweek > 4).sum()), buco_max=int(buco), salto_max=float(r.abs().max()),
                      salti_10=int((r.abs() > .10).sum()), salti_che_tornano=int(torna.sum()), eta_max_fine_mese=max(vecchia),
                      mesi_oltre_5_giorni=sum(e > 5 for e in vecchia), chiusure_ripetute=uguali))
t = pd.DataFrame(righe)
t.to_csv(Path(__file__).with_name("controllo_indici.csv"), index=False)
print(t.round(3).to_string(index=False))
