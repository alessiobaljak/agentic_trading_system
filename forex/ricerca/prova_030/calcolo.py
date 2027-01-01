"""Prova 030: operazioni, spese e serie giornaliere di una coppia."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.dati import calendario, giorni, in_dollari, minuti
from forex.ricerca.prova_030.segnale import GRUPPO, segnali

QUI = Path(__file__).parent
BANCA = {"BCE": "EUR", "BOE": "GBP", "BOJ": "JPY", "FED": "USD", "NORGES": "NOK", "RBA": "AUD", "RIKSBANK": "SEK", "SNB": "CHF"}
CINQUE = pd.Timedelta(minutes=5)


@lru_cache(None)
def riunioni() -> set:
    d = pd.read_csv(QUI.parent / "banche_centrali.csv")
    return {(BANCA[b], pd.Timestamp(g).date()) for b, g in zip(d["banca"], d["data"])}


def moltiplicatore(coppia: str, istante: pd.Timestamp) -> int:
    """3 vicino alle ore fisse dei dati o nel giorno di una banca centrale di una delle due valute; istante in ora di Greenwich."""
    u = istante.tz_localize("UTC"); londra_ = u.tz_convert("Europe/London")
    if any((v, londra_.date()) in riunioni() for v in (coppia[:3], coppia[3:])): return 3
    ore = [("America/New_York", 8, 30), ("America/New_York", 10, 0), ("America/New_York", 14, 0), ("Europe/London", 12, 0),
           ("Europe/London", 7, 0) if londra_.year >= 2020 else ("Europe/London", 9, 30),
           ("Europe/Berlin", 13, 45) if u < pd.Timestamp("2022-07-01", tz="UTC") else ("Europe/Berlin", 14, 15)]
    for zona, h, m in ore:
        x = u.tz_convert(zona)
        if abs((x.hour * 60 + x.minute) - (h * 60 + m)) <= 5: return 3
    return 1


def londra(giorno: pd.Timestamp, ora: int) -> pd.Timestamp:
    return (giorno + pd.Timedelta(hours=ora)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)


def chiusura_ny(giorno: pd.Timestamp) -> pd.Timestamp:
    return (giorno + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def giorno_di_scambio(t: pd.Timestamp) -> pd.Timestamp:
    return (t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def operazione(coppia, d, giorno_in, giorno_out, lato, fx, chiusure, doppia=1.0):
    """Una posizione di valore 1: None se manca il prezzo di entrata o di uscita. `giorni` = guadagno netto per giorno di scambio."""
    ist = d.index; voluta_in, voluta_out = londra(giorno_in, 8), londra(giorno_out, 16)
    i = ist.searchsorted(voluta_in)
    if i >= len(ist) or ist[i] - voluta_in > CINQUE: return None
    j = ist.searchsorted(voluta_out)
    if j >= len(ist): return None
    t_in, t_out = ist[i], ist[j]; p_in, p_out = float(d["o"].iat[i]), float(d["o"].iat[j])
    diff = float(spese.differenza(coppia, [t_in if lato > 0 else t_out])[0]) * doppia; sc = spese.scarto(coppia)
    m_in, m_out = moltiplicatore(coppia, t_in), moltiplicatore(coppia, t_out)
    if lato > 0:
        solo_e, solo_x = p_in * (1 + diff * m_in), p_out
        e, x = solo_e * (1 + sc * m_in), p_out * (1 - sc * m_out)
    else:
        solo_e, solo_x = p_in, p_out * (1 + diff * m_out)
        e, x = p_in * (1 - sc * m_in), solo_x * (1 + sc * m_out)

    def cambio(g):
        return float(fx[fx.index < g].iloc[-1])
    ultimo = giorno_di_scambio(t_out); fx_in = cambio(giorno_in)
    rapporto = cambio(ultimo) / fx_in
    lordo = lato * (p_out / p_in - 1) * rapporto
    con_diff = lato * (solo_x / solo_e - 1) * rapporto
    prezzo = lato * (x / e - 1) * rapporto
    per_giorno, prima, notti, lira, n_notti = {}, 0.0, 0.0, 0.0, 0
    for g in pd.bdate_range(giorno_di_scambio(t_in), ultimo):
        if not (t_in < chiusura_ny(g) < t_out): continue      # la posizione non è aperta alle 17:00
        c = chiusure[(chiusure.index <= g) & (chiusure.index >= giorno_di_scambio(t_in))]
        valore = lato * (float(c.iloc[-1]) / e - 1) * cambio(g) / fx_in if len(c) else prima
        n = float(spese.notte(coppia, [g], lato)[0]); notti += n; n_notti += 1
        if lato > 0 and coppia in ("USDTRY", "EURTRY"): lira -= 0.20 / 360 * (3 if g.dayofweek == (3 if coppia in spese.GIOVEDI else 2) else 1)
        per_giorno[g] = per_giorno.get(g, 0.0) + valore - prima + n; prima = valore
    per_giorno[ultimo] = per_giorno.get(ultimo, 0.0) + prezzo - prima
    return {"coppia": coppia, "entrata": t_in, "uscita": t_out, "lato": lato, "lordo": lordo, "differenza": lordo - con_diff, "scarto": con_diff - prezzo,
            "notte": notti, "netto": prezzo + notti, "lira": lira, "notti": n_notti, "m_entrata": m_in, "m_uscita": m_out, "e": e, "diff": diff, "giorni": per_giorno}


def sentiero(d, op):
    """Guadagno della posizione (valore 1) minuto per minuto; chi ha venduto è valutato al prezzo d'acquisto."""
    p = d["c"].loc[op["entrata"]:op["uscita"] - pd.Timedelta(minutes=1)]
    v = op["lato"] * (p * (1 if op["lato"] > 0 else 1 + op["diff"]) / op["e"] - 1)
    v.loc[op["uscita"]] = op["netto"]
    return v


def coppia_intera(coppia: str):
    d = minuti(coppia, range(2016, 2025)); s = segnali(coppia); chiusure = giorni(coppia)["c"]
    quota = coppia[3:]; cal = calendario()
    if quota == "USD": fx = pd.Series(1.0, index=pd.bdate_range("2015-12-31", "2024-12-31"))
    else:
        fx = in_dollari(quota); fx = pd.concat([pd.Series(float(fx.iloc[0]), index=[pd.Timestamp("2015-12-31")]), fx])
    ops, serie, saltate, sentieri = [], {}, [], []
    for nome in ("A", "B", "C", "A_doppia"):
        x = pd.Series(0.0, index=cal)
        for r in s.itertuples():
            lato = r.lato3 if nome == "C" else r.lato
            peso = r.quota_B if nome == "B" else 1.0
            if lato == 0 or peso == 0: continue
            op = operazione(coppia, d, r.t3 if nome == "C" else r.t, r.t, int(lato), fx, chiusure, 2.0 if nome == "A_doppia" else 1.0)
            if op is None: saltate.append((nome, coppia, str(r.t.date()))); continue
            for g, v in op["giorni"].items():
                x.iloc[min(cal.searchsorted(g), len(cal) - 1)] += v * peso
            ops.append({"versione": nome, "mese": r.mese, "peso": peso, **{k: v for k, v in op.items() if k not in ("giorni", "e", "diff")}})
            if coppia in GRUPPO and nome in "ABC": sentieri.append((nome, r.mese, peso, sentiero(d, op)))
        serie[nome] = x
    return coppia, pd.DataFrame(ops), serie, saltate, sentieri
