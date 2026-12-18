"""Revisione del 18/12/2026 (regole contro paper e demo), Medio 3 e «cosa regge» 7: quanto cambiano la 56 (V4) e la 96 (V4) sul 2016-2024
se si eseguono come il secondo demo. Codice delle prove importato senza modifiche; solo dati di sviluppo; nessun file scritto.

    python3 stock/revisioni/repro_ritardi_56_96.py

56: stesse decisioni del venerdì (dato fino al giovedì), ordine alla chiusura di 1 o 2 giorni di borsa dopo (FRED pubblica in ritardo).
96: il cambio deciso a T0 eseguito verso la chiusura di T0+1 (il demo ordina alle 15:40) invece che all'apertura di T0+1.
Esito del 18/12: 56 Sharpe oltre i contanti 0,737 -> 0,696 (1 giorno) / 0,695 (2); 96 0,910 -> 0,938 (17 cambi).
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from stock.ricerca import contanti as CT, vault                    # noqa: E402
from stock.ricerca.dati_comuni import DATI                         # noqa: E402
from stock.ricerca.prova_056 import prova as P56, scarica as S56   # noqa: E402
with warnings.catch_warnings():
    from stock.ricerca.prova_096 import prova as P96               # noqa: E402


def sharpe_oltre(x: np.ndarray, c: np.ndarray) -> float:
    d = x - c
    return float(d.mean() / d.std() * np.sqrt(252))


def la_56() -> None:
    spy_df = vault.taglia(pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)).sort_index()
    spy = spy_df["Adj Close"].pct_change().dropna()
    e5 = P56.serie_e5(S56.epu())
    dec = P56.giorni_decisione(pd.DatetimeIndex(spy_df.index))
    sig = {d: P56.segnali(P56.giorno_dati(d), np.log(e5), np.log(P56.v5_vix(S56.vix())), e5) for d in dec}
    ev = P56.eventi(4, dec, sig)
    base = P56.rendimenti(ev, spy)
    salvata = pd.read_csv(P56.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["4"].dropna()
    print("56: parita' con la serie salvata", float((base["netto"] - salvata.reindex(base.index)).abs().max()))
    cal = spy.index
    for k in (0, 1, 2):
        idx = [cal[min(cal.get_loc(d) + k, len(cal) - 1)] for d in ev.index]
        ev2 = pd.Series(ev.values, index=pd.DatetimeIndex(idx))
        ev2 = ev2[~ev2.index.duplicated(keep="last")]
        x = P56.rendimenti(ev2, spy)["netto"]
        x = x[x.index >= base.index[0]]
        c = CT.contanti_giornalieri(x.index).to_numpy(float)
        print(f"56, ordine {k} giorni dopo: Sharpe oltre i contanti {sharpe_oltre(x.to_numpy(), c):.3f}, totale {((1 + x).prod() - 1) * 100:.1f}%")


def la_96() -> None:
    spy, _ = P96.carica()
    cal, adj = spy.index, spy["Adj Close"]
    r = adj.pct_change().to_numpy(float)
    aS = P96.apertura_corretta(spy, "Adj Close")
    per = cal.to_period("M")
    T0 = [int(np.flatnonzero(per == m)[-1]) for m in pd.unique(per) if pd.Period(P96.PRIMO_SEGNALE, "M") <= m <= pd.Period("2024-11", "M")]
    j0 = int(np.flatnonzero(cal >= P96.INIZIO)[0])
    pos = P96.posizioni(cal, {t: P96.segnale_soglia(r, t) for t in T0}, P96.PESO["V4"])[j0:]
    rn = np.column_stack([(aS / adj.shift(1) - 1).to_numpy(), np.zeros(len(cal))])[j0:]
    ri = np.column_stack([(adj / aS - 1).to_numpy(), np.zeros(len(cal))])[j0:]
    c = CT.contanti_giornalieri(cal).to_numpy(float)[j0:]
    x, costo, _ = P96.serie_conto(pos, rn, ri, c, np.zeros(2))
    salvata = pd.read_csv(P96.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V4"].dropna()
    print("96: parita' con la serie salvata", float(np.abs(x - salvata.reindex(cal[j0:]).to_numpy()).max()))
    pv = np.vstack([np.zeros((1, 2)), pos[:-1]])
    cambio = np.abs(pos - pv).sum(axis=1) > 1e-12
    giorno = pos.copy()
    giorno[cambio] = pv[cambio]                                   # giorno T0+1 tutto con il peso vecchio
    xd = (pv * rn).sum(1) + (giorno * ri).sum(1) + (1.0 - (pv.sum(1) + giorno.sum(1)) / 2.0) * c - costo
    for nome, s in (("prova (apertura)", x), ("come il demo (verso la chiusura)", xd)):
        print(f"96, {nome}: Sharpe oltre i contanti {sharpe_oltre(s, c):.3f}, totale {((1 + s).prod() - 1) * 100:.1f}%, cambi {int(cambio.sum())}")


if __name__ == "__main__":
    la_56()
    la_96()
