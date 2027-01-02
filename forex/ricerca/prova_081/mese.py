"""Prova 081: il ciclo del mese come punteggio giornaliero fra -1 e +1 (più = compra le valute europee contro dollaro). Tutto deciso con dati già noti quel giorno."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import segnali as sg
from forex.ricerca.prova_081.lab import G10, prezzi

CAL = ar.calendario()


def posto(cal=CAL):
    """Posto di ogni giorno rispetto all'ultimo giorno di scambio del suo mese (0, -1, ...) e numero del giorno dall'inizio (1, 2, ...). L'ultimo giorno del mese si conosce
    dal calendario: lunedì-venerdì senza Natale e Capodanno. Si costruisce su un calendario che va oltre la fine dei dati, così l'ultimo mese non è un caso a parte."""
    lungo = pd.bdate_range(cal[0], cal[-1] + pd.Timedelta(days=40)); lungo = lungo[~(((lungo.month == 12) & (lungo.day == 25)) | ((lungo.month == 1) & (lungo.day == 1)))]
    m = pd.Series(lungo.to_period("M"), index=lungo); return -m.groupby(m).cumcount(ascending=False).reindex(cal), (m.groupby(m).cumcount() + 1).reindex(cal)


def del_mese(s: pd.Series, k: pd.Series) -> tuple:
    """Movimento dall'ultimo giorno del mese prima fino a oggi, e movimento intero del mese prima (da fine mese a fine mese)."""
    s = s.reindex(CAL).ffill(); fine = s.where(k == 0); base = fine.shift(1).ffill(); oggi = s - base; intero = (fine - fine.shift(1).ffill().where(k == 0)).ffill()
    return oggi, intero


def punteggi(ora: int = 11, prima=(-2, 0), dopo=(0, 6), sb: float = .01, sd: float = .01, borsa: pd.Series | None = None, mix: float = .5) -> tuple:
    k, n = posto(); dol = -prezzi(ora)[G10].mean(axis=1); spx = sg.materie("SPXUSD", ora) if borsa is None else borsa; f = lambda x, s: np.sign(x) if s == 0 else (x / s).clip(-1, 1)
    b, B = del_mese(spx, k); d, D = del_mese(dol, k); B, D = B.where(k != 0, b), D.where(k != 0, d)
    # k=0: l'ultimo giorno; i giorni dopo (n = 1, 2, ...) usano il mese intero appena chiuso
    p1 = f(b, sb).where((k >= prima[0]) & (k < prima[1]), 0.0); dd = ((k == 0) & (dopo[0] <= 0)) | ((n >= max(dopo[0], 1)) & (n < dopo[1]) & (k < prima[0]))
    p2 = (-f(B, sb)).where(dd, 0.0), f(D, sd).where(dd, 0.0); return p1.fillna(0.0), (mix * p2[0] + (1 - mix) * p2[1]).fillna(0.0)
