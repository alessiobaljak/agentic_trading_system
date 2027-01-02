"""Prova 51: operazioni, serie giornaliere, letture ed esame (regole in forex/ricerca/prova_051/, letture in AMBIGUITA.md).
Uso: PYTHONPATH=. python3 forex/ricerca/prova_051/calcola.py"""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese, esame as es
from forex.ricerca.prova_051.scarica_indice import minuti_indice
from forex.ricerca.prova_051.conta import GRUPPO, scosse

QUI = Path(__file__).parent
NY = "America/New_York"
ALTRE = ["SGDJPY", "ZARJPY", "CHFJPY"]
TUTTE15 = GRUPPO + ALTRE
FUSI = {"RBA": "Australia/Sydney", "BOE": "Europe/London", "BCE": "Europe/Berlin", "BOJ": "Asia/Tokyo", "FED": NY,
        "NORGES": "Europe/Oslo", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
VERSIONI = ["A", "B", "C"]


def a_utc(locali) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(locali).tz_localize(NY).tz_convert("UTC").tz_localize(None).as_unit("ns")


def blocchi(d: pd.DataFrame) -> pd.DataFrame:
    """Mossa di ogni blocco di 15 minuti 9:30-15:00 di New York (righe = giorni feriali, colonne = blocco), NaN sotto 12 minuti."""
    ny = d.index.tz_localize("UTC").tz_convert(NY)
    m = np.asarray(ny.hour * 60 + ny.minute)
    k = (m >= 570) & (m < 900) & np.asarray(ny.dayofweek < 5)
    b = d[k].astype(float).groupby([ny[k].tz_localize(None).normalize(), (m[k] - 570) // 15]).agg({"o": "first", "c": "last", "h": "count"})
    b = b[b.h >= 12]
    return (b.c / b.o - 1).unstack().reindex(columns=range(22))


def segnali(anni) -> tuple:
    """Prima scossa di ogni giorno e l'elenco dei giorni dell'indice."""
    r = blocchi(pd.concat([minuti_indice(a) for a in anni]))
    tipico = r.abs().rolling(20, min_periods=15).median().shift(1)
    forte = (r.abs() >= 4.0 * tipico) & (r != 0)
    forte = forte[forte.any(axis=1)]
    primo = forte.idxmax(axis=1)
    s = pd.DataFrame({"giorno": primo.index, "blocco": primo.values.astype(int)})
    s["verso"] = [int(np.sign(r.at[g, b])) for g, b in zip(s.giorno, s.blocco)]
    s["T"] = a_utc(s.giorno + pd.to_timedelta(570 + 15 * (s.blocco + 1), unit="min"))
    return s, r.index


def riunioni() -> np.ndarray:
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    t = [pd.Timestamp(f"{x.data} {x.ora_locale}").tz_localize(FUSI[x.banca]).tz_convert("UTC").tz_localize(None) for x in b.itertuples()]
    return np.sort(pd.DatetimeIndex(t).as_unit("ns").asi8)


def forti(t: pd.DatetimeIndex, cb: np.ndarray) -> np.ndarray:
    ny = t.tz_localize("UTC").tz_convert(NY)
    m = np.asarray(ny.hour * 60 + ny.minute)
    v = t.asi8
    i = np.searchsorted(cb, v)
    prima = np.abs(v - cb[np.clip(i - 1, 0, len(cb) - 1)])
    dopo = np.abs(cb[np.clip(i, 0, len(cb) - 1)] - v)
    return ((m >= 600) & (m <= 605)) | ((m >= 840) & (m <= 845)) | (np.minimum(prima, dopo) <= 5 * 60 * 10**9)


def operazioni(coppia: str, s: pd.DataFrame, giorni: pd.Index, anni, cb: np.ndarray, doppia: float = 1.0) -> tuple:
    """Tutte le operazioni di una coppia, per A, B e C (C = A filtrata). Rende: tabella, percorsi al minuto, saltate."""
    d = dati.minuti(coppia, anni)
    d.index = d.index.as_unit("ns")
    t = d.index.asi8
    o, h, low, c = (d[x].to_numpy(float) for x in "ohlc")
    r = blocchi(d).reindex(giorni)
    mediana = r.abs().rolling(20, min_periods=15).median().shift(1)
    righe, saltate = [], []
    for e in s.itertuples():
        T = e.T.value
        i = np.searchsorted(t, T)
        mossa = r.at[e.giorno, e.blocco]
        soglia = mediana.at[e.giorno, e.blocco]
        ritardo = bool(np.isfinite(mossa) and np.isfinite(soglia) and e.verso * mossa < soglia)
        for v in ("A", "B"):
            if i >= len(t) or t[i] > T + 5 * 60 * 10**9:
                saltate.append((v, coppia, e.giorno, "entrata"))
                continue
            X = T + 3600 * 10**9 if v == "A" else a_utc([e.giorno + pd.Timedelta(hours=16)]).asi8[0]
            j = np.searchsorted(t, X)
            if j >= len(t):
                saltate.append((v, coppia, e.giorno, "uscita"))
                continue
            righe.append((v, e.giorno, int(e.verso), i, j, t[i], t[j], ritardo))
    x = pd.DataFrame(righe, columns=["versione", "giorno", "lato", "i", "j", "ti", "tj", "ritardo"])
    ti, tj = pd.DatetimeIndex(x.ti.to_numpy(dtype="datetime64[ns]")), pd.DatetimeIndex(x.tj.to_numpy(dtype="datetime64[ns]"))
    lato = x.lato.to_numpy()
    fi, fj = forti(ti, cb), forti(tj, cb)
    compra = pd.DatetimeIndex(np.where(lato > 0, ti.values, tj.values))
    forte_compra = np.where(lato > 0, fi, fj)
    dd = spese.differenza(coppia, compra, forte_compra) * doppia
    s0 = spese.scarto(coppia)
    si, sj = s0 * np.where(fi, 3, 1), s0 * np.where(fj, 3, 1)
    pi, pj = o[x.i.to_numpy()], o[x.j.to_numpy()]
    entra = np.where(lato > 0, pi * (1 + dd) * (1 + si), pi * (1 - si))
    esce = np.where(lato > 0, pj * (1 - sj), pj * (1 + dd) * (1 + sj))
    x["lordo"] = lato * (pj / pi - 1)
    x["netto_prezzo"] = lato * (esce / entra - 1)
    x["differenza"] = dd
    x["scarto"] = si + sj
    incassati, pagati, percorsi, peggiore, segni, cambi = [], [], [], [], [], []
    seconda = coppia[3:]
    usd = None
    for n, q in enumerate(x.itertuples()):
        g = q.giorno
        fine = a_utc([g + pd.Timedelta(hours=17)]).asi8[0]
        marca = (lambda p, q=q, n=n: q.lato * ((p if q.lato > 0 else p * (1 + dd[n])) / entra[n] - 1))
        inc = pag = 0.0
        fattore = 1.0
        tappe = []
        if q.tj >= fine:
            uscita_g = (pd.Timestamp(q.tj).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
            notti = pd.bdate_range(g, uscita_g - pd.Timedelta(days=1))
            if len(notti):
                if usd is None:
                    usd = dati.in_dollari(seconda)
                cambio = lambda day: float(usd[usd.index < day].iloc[-1])
                fattore = cambio(uscita_g) / cambio(g)
                val = spese.notte(coppia, notti, int(q.lato))
                inc, pag = float(val[val > 0].sum()), float(val[val < 0].sum())
                for nt, v_n in zip(notti, val):
                    k = np.searchsorted(t, a_utc([nt + pd.Timedelta(hours=17)]).asi8[0]) - 1
                    tappe.append((nt, float(marca(c[k])), float(v_n)))
        netto = x.netto_prezzo.iat[n] * fattore
        incassati.append(inc)
        pagati.append(pag)
        cambi.append(fattore)
        segni.append(tappe)
        # percorso al minuto dalle 9:30 alle 17:00 di New York (450 minuti), chiusure; dopo l'uscita resta il netto
        base = a_utc([g + pd.Timedelta(hours=9, minutes=30)]).asi8[0]
        via = np.full(450, np.nan)
        pos = ((t[q.i:q.j] - base) // (60 * 10**9)).astype(int)
        dentro = (pos >= 0) & (pos < 450)
        via[pos[dentro]] = marca(c[q.i:q.j][dentro])
        u = (q.tj - base) // (60 * 10**9)
        if u < 450:
            via[u:] = netto + inc + pag
        primo = (q.ti - base) // (60 * 10**9)
        via[:primo] = 0.0
        percorsi.append(pd.Series(via).ffill().fillna(0.0).to_numpy(np.float32))
        estremo = low[q.i:q.j].min() if q.lato > 0 else h[q.i:q.j].max()
        peggiore.append(min(float(marca(estremo)), netto, 0.0))
    x["netto"] = x.netto_prezzo * np.asarray(cambi) + np.asarray(incassati) + np.asarray(pagati)
    x["notte_incassata"], x["notte_pagata"] = incassati, pagati
    x["peggiore"] = peggiore
    x["tappe"] = segni
    x["coppia"] = coppia
    x["entrata_utc"], x["uscita_utc"] = ti, tj
    return x, np.array(percorsi, dtype=np.float32), saltate


def serie(x: pd.DataFrame, cal: pd.DatetimeIndex) -> pd.Series:
    """Netto giornaliero a 1 volta il conto per una coppia e una versione (posizioni aperte valutate alle 17:00)."""
    out = np.zeros(len(cal))
    def metti(g, v):
        out[min(cal.searchsorted(g), len(cal) - 1)] += v
    for q in x.itertuples():
        prima = 0.0
        for g, marca, notte in q.tappe:
            metti(g, marca - prima + notte)
            prima = marca
        metti((q.uscita_utc.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
              if q.tappe else q.giorno, q.netto - prima - sum(n for _, _, n in q.tappe))
    return pd.Series(out, index=cal)
