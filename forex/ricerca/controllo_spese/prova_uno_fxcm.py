"""La prova 1 (scadenze giapponesi, USDJPY) con i prezzi veri di vendita e acquisto di un intermediario, FXCM, al minuto esatto degli ordini, 2016-2024. Stesse operazioni,
stessa commissione (0,7 punti base a giro), scarto a parte. Dove a FXCM manca il minuto (o manca la settimana) restano HistData e la tabella delle differenze.
Uso: PYTHONPATH=. python3 forex/ricerca/controllo_spese/prova_uno_fxcm.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame as E, spese as S

CAL = dati.calendario(); R = "forex/ricerca/prova_001/"; QUI = Path(__file__).parent
d = pd.concat([pd.read_csv(f, usecols=["DateTime", "BidOpen", "AskOpen"]) for f in sorted((QUI.parent / "dati/seconda/usdjpy").glob("*.csv.gz"))])
d.index = pd.to_datetime(d.DateTime, format="%m/%d/%Y %H:%M:%S.%f"); d = d[~d.index.duplicated()].sort_index()[:"2024-12-31 23:59"]


def prezzi(t, lato):
    """Prezzo d'apertura del minuto: acquisto se lato>0, vendita se lato<0. NaN se manca."""
    return d["AskOpen" if lato > 0 else "BidOpen"].reindex(t).to_numpy(float)


righe = []; serie = {}
for nome, sc in (("scarto 0,002% a ordine", .2), ("scarto 0,001% a ordine", .1), ("nessuno scarto", 0.)):
    ser = {}; info = {}
    for v in "ABC":
        o = pd.read_csv(f"{R}operazioni_{v}.csv", parse_dates=["giorno", "entrata_utc", "uscita_utc"]); m = np.where(o.notizia == 1, 3.0, 1.0); L = o.lato.to_numpy()
        e = np.where(L > 0, prezzi(o.entrata_utc, 1), prezzi(o.entrata_utc, -1)); u = np.where(L > 0, prezzi(o.uscita_utc, -1), prezzi(o.uscita_utc, 1)); vero = L * (u / e - 1)
        acq = o.entrata_utc.where(o.lato > 0, o.uscita_utc); stima = o.lordo - (S.differenza("USDJPY", acq) - S.RICARICO) * m
        k = np.isfinite(vero); n = np.where(k, vero, stima) - S.RICARICO - sc * 1e-4 * (1 + m)
        a = d.AskOpen.reindex(acq).to_numpy(float) / d.BidOpen.reindex(acq).to_numpy(float) - 1; info[v] = (int(k.sum()), len(k), np.nanmean(a) * 1e4, ((S.differenza("USDJPY", acq) - S.RICARICO) * 1e4).mean(), np.nanmean(vero) * 1e4, np.nanmean(stima) * 1e4)
        r = (1 + 5 * pd.Series(n)).groupby(o.giorno).prod() - 1; dove = CAL[CAL.searchsorted(r.index)]; ser[v] = ((1 + r).groupby(dove).prod() - 1).reindex(CAL, fill_value=0.0)
    sh = [E.sharpe(x) for x in ser.values()]
    for v, x in ser.items():
        q = E.esame(x, sh); righe.append((nome, v, *np.round(info[v], 2), round(q["rendimento_annuo"] * 100, 2), round(q["discesa_max"] * 100, 1), round(q["t_robusto"], 2), round(q["probabilita"], 3), q["anni_in_perdita"],
                                          [round(float((1 + x[x.index.year == y]).prod() - 1) * 100, 1) for y in range(2016, 2025)], round(100 * float(((1 + x).groupby(x.index.to_period("M")).prod() > 1).mean()), 1)))
t = pd.DataFrame(righe, columns=["spese", "versione", "con_fxcm", "operazioni", "differenza_fxcm_pb", "differenza_tabella_pb", "prima_della_commissione_fxcm_pb", "prima_della_commissione_tabella_pb", "l_anno", "discesa", "t", "probabilita", "anni_in_perdita", "per_anno", "mesi_su_100"])
t.to_csv(QUI / "prova_uno_fxcm.csv", index=False); print(t.T.to_string())
