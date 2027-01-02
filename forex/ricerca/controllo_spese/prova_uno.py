"""La prova 1 (scadenze giapponesi, USDJPY) rifatta con spese diverse: differenza misurata all'ingrosso (per 3 a fine mese) + commissione per giro (mai per 3) + scarti.
Uso: PYTHONPATH=. python3 forex/ricerca/controllo_spese/prova_uno.py"""
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E, spese as S
CAL = dati.calendario(); R = "forex/ricerca/prova_001/"
righe = []
CASI = [("come nelle prove: ricarico 1,0 per 3, scarto 0,2", 1.0, 0.2, True), ("Dukascopy 0,7, scarto 0,2", .7, .2, False), ("Dukascopy 0,7, scarto 0,1", .7, .1, False),
        ("Dukascopy 0,7, niente scarto", .7, 0., False), ("Dukascopy 0,7, scarto 0,2, differenza doppia", .7, .2, None)]
for nome, com, sc, tripla in CASI:
    ser = {}; costo = {}
    for v in "ABC":
        d = pd.read_csv(f"{R}operazioni_{v}.csv", parse_dates=["giorno", "entrata_utc", "uscita_utc"]); acq = d.entrata_utc.where(d.lato > 0, d.uscita_utc)
        g = S.differenza("USDJPY", acq) - S.RICARICO; m = np.where(d.notizia == 1, 3.0, 1.0); k = 2.0 if tripla is None else 1.0
        c = g * m * k + com * 1e-4 * (m if tripla else 1) + sc * 1e-4 * (1 + m); n = d.lordo - c; costo[v] = c.mean() * 1e4
        r = (1 + 5 * n).groupby(d.giorno).prod() - 1; dove = CAL[CAL.searchsorted(r.index)]; ser[v] = ((1 + r).groupby(dove).prod() - 1).reindex(CAL, fill_value=0.0)
    sh = [E.sharpe(x) for x in ser.values()]
    for v, x in ser.items():
        e = E.esame(x, sh); righe.append((nome, v, round(costo[v], 2), round(e["rendimento_annuo"] * 100, 2), round(e["discesa_max"] * 100, 1), round(e["t_robusto"], 2), round(e["probabilita"], 2), e["anni_in_perdita"], round(e["mesi_in_guadagno"])))
t = pd.DataFrame(righe, columns=["spese", "versione", "punti_base_a_giro", "l_anno", "discesa", "t", "probabilita", "anni_in_perdita", "mesi_su_100"]); t.to_csv("forex/ricerca/controllo_spese/prova_uno.csv", index=False); print(t.to_string())
