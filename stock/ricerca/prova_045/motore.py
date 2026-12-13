"""Motore della prova 45 (ribilanciamento dei fondi bilanciati). Regole: REGOLE.md; letture: VERIFICA.md.
Tutto in giorni di borsa; capitale 1; rendimenti totali (AdjClose); costi come da REGOLE.md."""
from __future__ import annotations

import numpy as np
import pandas as pd

COSTO_LATO = 0.0002          # 0,02% per lato
SEC = 20.60 / 1e6            # 20,60 $ per milione venduto
PRESTITO = 0.003             # 0,3% l'anno (anche IEF corto: lettura prudente, VERIFICA 9)
FINESTRE = {"A": (-3, 0), "B": (0, 2)}
INIZIO_OPERAZIONI = pd.Timestamp("2003-01-03")


def indici_mensili(date: pd.DatetimeIndex) -> list[int]:
    """Indice dell'ultimo giorno di borsa di ogni mese. Il mese in corso a fine dati non conta se non è finito."""
    s = pd.Series(np.arange(len(date)), index=date)
    ultimi = s.groupby([date.year, date.month]).max()
    out = [(int(i), m) for (a, m), i in ultimi.items()]
    if out and out[-1][0] == len(date) - 1:
        prossimo = date[-1] + pd.offsets.BDay(1)
        if prossimo.month == date[-1].month:
            out.pop()
    return out


def deriva(spy: np.ndarray, ief: np.ndarray, i_base: int, i_meno4: int) -> float:
    """D = rendimento totale SPY - rendimento totale IEF dalla chiusura del giorno 0 del periodo precedente alla chiusura del giorno -4."""
    return float((spy[i_meno4] / spy[i_base] - 1) - (ief[i_meno4] / ief[i_base] - 1))


def eventi(date, spy, ief, calendario: str, inizio: pd.Timestamp = INIZIO_OPERAZIONI) -> list[dict]:
    """Un evento per ogni periodo: indice del giorno 0, base (giorno 0 del periodo precedente), D."""
    mesi = indici_mensili(date)
    passo = 1 if calendario == "mensile" else 3
    ev = []
    for k, (i0, m) in enumerate(mesi):
        if calendario == "trimestrale" and m % 3 != 0:
            continue
        if date[i0] < inizio or k - passo < 0:
            continue
        base = mesi[k - passo][0]
        if i0 - 4 <= base:
            continue
        ev.append({"i0": i0, "base": base, "D": deriva(spy, ief, base, i0 - 4)})
    return ev


def gambe(forma: int, segno: int) -> list[tuple[str, float]]:
    """segno +1 = azioni sopra peso (D>0): venduto SPY. Ritorna [(gamba, peso con segno)]."""
    if forma == 1:
        return [("SPY", -1.0 * segno)]
    return [("SPY", -0.5 * segno), ("IEF", 0.5 * segno)]


def valuta(date, r_spy, r_ief, ev: list[dict], finestra: str, forma: int, segno_fisso: int | None = None):
    """Serie giornaliera netta e lorda sui giorni `date`, e una riga per evento. segno_fisso: +1 = come D>0 (corto SPY), -1 = lungo SPY (ricostruzione, direzione fissa)."""
    n = len(date)
    netta, lorda = np.zeros(n), np.zeros(n)
    righe = []
    a, b = FINESTRE[finestra]
    cambi_anno: dict[int, int] = {}
    for e in ev:
        i0 = e["i0"]
        ie, ix = i0 + a, i0 + b
        if ix >= n or ie < 1:
            continue
        D = e["D"]
        if segno_fisso is None:
            if D == 0:
                continue
            segno = 1 if D > 0 else -1
        else:
            segno = segno_fisso
        pesi = gambe(forma, segno)
        gl = 0.0
        costo_in = costo_out = prestito = 0.0
        for nome, w in pesi:
            r = r_spy if nome == "SPY" else r_ief
            lordo_giorni = w * r[ie + 1: ix + 1]
            lorda[ie + 1: ix + 1] += lordo_giorni
            netta[ie + 1: ix + 1] += lordo_giorni
            gl += float(lordo_giorni.sum())
            aw = abs(w)
            costo_in += aw * COSTO_LATO + (aw * SEC if w < 0 else 0.0)          # entrata: se corta, si vende
            costo_out += aw * COSTO_LATO + (aw * SEC if w > 0 else 0.0)         # uscita: se lunga, si vende
            if w < 0:
                prestito += aw * PRESTITO * (date[ix] - date[ie]).days / 365.0
        netta[ie] -= costo_in
        netta[ix] -= costo_out + prestito
        anno = date[ix].year
        cambi_anno[anno] = cambi_anno.get(anno, 0) + 2
        costo = costo_in + costo_out + prestito
        righe.append({"data0": str(date[i0].date()), "entrata": str(date[ie].date()), "uscita": str(date[ix].date()), "D": D, "segno": segno,
                      "lordo_bp": gl * 1e4, "costo_bp": costo * 1e4, "netto_bp": (gl - costo) * 1e4})
    return {"netta": netta, "lorda": lorda, "eventi": righe, "cambi_anno": cambi_anno}
