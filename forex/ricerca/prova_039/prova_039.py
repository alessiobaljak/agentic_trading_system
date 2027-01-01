"""Prova 039: il vuoto di tre candele e il ritorno a metà fascia. Regole: REGOLE.md; letture: AMBIGUITA.md.

python3 -m forex.ricerca.prova_039.prova_039 casi [coppie...]    primo passo: ogni segnale con il suo ordine, coppia per coppia
python3 -m forex.ricerca.prova_039.prova_039 conto               secondo passo: i conti, le serie e le tabelle"""
from __future__ import annotations
import heapq
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import EMERGENTI, INCROCI, PRINCIPALI, TUTTE
from forex.ricerca.esame import esame, sharpe

QUI = Path(__file__).parent
CASA = Path(__file__).parents[1] / "dati" / "p039"
NY = "America/New_York"
GRUPPO = PRINCIPALI + INCROCI
SECONDO = [c for c in TUTTE if c not in GRUPPO]
VERSIONI = ["A", "B", "C"]
COSTI = [1, 2]
QUOTA, TETTO = 0.2, 25
BANCHE = {"BCE": ("EUR", "Europe/Berlin"), "BOE": ("GBP", "Europe/London"), "BOJ": ("JPY", "Asia/Tokyo"), "FED": ("USD", NY),
          "RBA": ("AUD", "Australia/Sydney"), "SNB": ("CHF", "Europe/Zurich"), "RIKSBANK": ("SEK", "Europe/Stockholm"), "NORGES": ("NOK", "Europe/Oslo")}
SETTE = pd.Timedelta(hours=7)
LUNEDI = pd.Timestamp("2015-01-05")


def minuti_interi(istanti) -> np.ndarray:
    return np.asarray(istanti, dtype="datetime64[m]").astype(np.int64)


def utc(locali, fuso: str) -> np.ndarray:
    i = pd.DatetimeIndex(locali).tz_localize(fuso, nonexistent="shift_forward", ambiguous=True)
    return minuti_interi(i.tz_convert("UTC").tz_localize(None))


def eventi_fissi() -> list:
    g = pd.date_range("2016-01-01", "2025-01-02")
    ore = lambda giorni, h, m: giorni + pd.Timedelta(hours=h, minutes=m)
    return [utc(ore(g, 8, 30), NY), utc(ore(g, 10, 0), NY), utc(ore(g, 14, 0), NY),
            utc(ore(g[g.year >= 2020], 7, 0), "Europe/London"), utc(ore(g[g.year < 2020], 9, 30), "Europe/London"), utc(ore(g, 12, 0), "Europe/London"),
            utc(ore(g[g < "2022-07-01"], 13, 45), "Europe/Berlin"), utc(ore(g[g >= "2022-07-01"], 14, 15), "Europe/Berlin")]


def eventi_banche(coppia: str) -> list:
    b = pd.read_csv(Path(__file__).parents[1] / "banche_centrali.csv")
    out = []
    for banca, g in b.groupby("banca"):
        valuta, fuso = BANCHE[banca]
        if valuta in (coppia[:3], coppia[3:]):
            out.append(utc(pd.to_datetime(g["data"] + " " + g["ora_locale"]), fuso))
    return out


def finestre(t: np.ndarray, eventi: list) -> np.ndarray:
    e = np.sort(np.concatenate(eventi))
    i = np.searchsorted(e, t - 5)
    return (i < len(e)) & (e[np.minimum(i, len(e) - 1)] <= t + 5)


def carica(coppia: str) -> dict:
    m = dati.minuti(coppia)
    idx = m.index
    ny = idx.tz_localize("UTC").tz_convert(NY).tz_localize(None)
    t = minuti_interi(idx)
    tre = finestre(t, eventi_fissi() + eventi_banche(coppia))
    minuto_ny = ny.hour * 60 + ny.minute
    return {"coppia": coppia, "t": t, "o": m["o"].to_numpy(float), "h": m["h"].to_numpy(float), "l": m["l"].to_numpy(float), "c": m["c"].to_numpy(float),
            "d": spese.differenza(coppia, idx) * np.where(tre, 3.0, 1.0), "s": spese.scarto(coppia) * np.where(tre, 3.0, 1.0),
            "compra_ok": ~((minuto_ny >= 16 * 60 + 55) & (minuto_ny < 18 * 60)), "spostato": ny + SETTE}


def candele(q: dict, passo: int) -> pd.DataFrame:
    """Candele di 1 o 4 ore dalle 17:00 di New York; l'indice è l'inizio in ora di New York spostata di 7 ore. Solo le valide."""
    m = pd.DataFrame({k: q[k] for k in "ohlc"}, index=q["spostato"])
    ora = m.groupby(m.index.floor("h")).agg({"o": "first", "h": "max", "l": "min", "c": "last"})
    ora["n"] = m.groupby(m.index.floor("h")).size()
    ora["buone"] = (ora["n"] >= 15).astype(int)
    if passo == 1:
        return ora[ora["buone"] == 1]
    k = ora.groupby(ora.index.floor(f"{passo}h")).agg({"o": "first", "h": "max", "l": "min", "c": "last", "buone": "sum"})
    return k[k["buone"] == passo]


def casella(spostato, passo: int) -> np.ndarray:
    """Numero della candela nelle settimane di mercato (il fine settimana non si conta)."""
    i = pd.DatetimeIndex(spostato)
    giorni = np.asarray((i.normalize() - LUNEDI).days)
    return (giorni // 7) * 5 * (24 // passo) + np.minimum(giorni % 7, 5) * (24 // passo) + np.where(giorni % 7 < 5, np.asarray(i.hour) // passo, 0)


def fine_casella(k: np.ndarray, passo: int) -> np.ndarray:
    n = 24 // passo
    sett, resto = np.divmod(np.asarray(k), 5 * n)
    inizio = LUNEDI + pd.to_timedelta(sett * 7 + resto // n, unit="D") + pd.to_timedelta((resto % n) * passo, unit="h")
    return utc(inizio + pd.Timedelta(hours=passo) - SETTE, NY)


def segnali(k: pd.DataFrame, passo: int) -> pd.DataFrame:
    h, lo, o, c = (k[x].to_numpy(float) for x in ("h", "l", "o", "c"))
    ampiezza = pd.Series(h - lo)
    media = ampiezza.rolling(20).mean().shift(1).to_numpy()
    tendenza = pd.Series(c).rolling(120).mean().to_numpy()
    inizio = k.index
    righe = []
    vicina = np.asarray((inizio[1:] - inizio[:-1]) == pd.Timedelta(hours=passo))
    for i in range(20, len(k) - 1):
        m = media[i]
        if not (vicina[i - 1] and vicina[i]) or h[i] - lo[i] < 1.5 * m:
            continue
        su = lo[i + 1] - h[i - 1] >= 0.25 * m and c[i] > o[i]
        giu = lo[i - 1] - h[i + 1] >= 0.25 * m and c[i] < o[i]
        if not (su or giu):
            continue
        lato = 1 if su else -1
        livello = (h[i - 1] + lo[i + 1]) / 2 if su else (h[i + 1] + lo[i - 1]) / 2
        protezione = lo[i - 1] - 0.1 * m if su else h[i - 1] + 0.1 * m
        media120 = tendenza[i + 1]
        concorde = bool(not np.isnan(media120) and lato * (c[i + 1] - media120) > 0)
        righe.append((inizio[i + 1], lato, livello, protezione, livello + 2 * (livello - protezione), concorde))
    return pd.DataFrame(righe, columns=["inizio3", "lato", "livello", "protezione", "obiettivo", "concorde"])


def primo(maschera: np.ndarray) -> int:
    if not len(maschera):
        return -1
    j = int(maschera.argmax())
    return j if maschera[j] else -1


def simula(q: dict, molt: int, lato: int, livello: float, prot: float, obiettivo: float, fine: int, scade: int, uscita) -> dict:
    """Un ordine dal segnale all'uscita. uscita = istante fisso, oppure funzione del minuto di entrata."""
    t, o, h, lo, s = q["t"], q["o"], q["h"], q["l"], q["s"]
    i0 = int(np.searchsorted(t, fine + 5))
    if i0 >= len(t) or t[i0] > fine + 30 or t[i0] >= scade:
        return {"stato": "senza prezzo", "libera": fine}
    d0 = q["d"][i0] * molt
    apre = o[i0] * (1 + d0) if lato == 1 else o[i0]
    if lato * (apre - livello) <= 0 or (o[i0] >= obiettivo if lato == 1 else o[i0] * (1 + d0) <= obiettivo):
        return {"stato": "già oltre", "libera": fine}
    i1 = int(np.searchsorted(t, scade))
    fetta = slice(i0, i1)
    d = q["d"][fetta] * molt
    if lato == 1:
        pieno = (lo[fetta] * (1 + d) <= livello * (1 - s[fetta])) & q["compra_ok"][fetta]
        tolto = h[fetta] >= obiettivo
    else:
        pieno = h[fetta] >= livello * (1 + s[fetta])
        tolto = lo[fetta] * (1 + d) <= obiettivo
    jp, jt = primo(pieno), primo(tolto)
    if jt >= 0 and (jp < 0 or jt < jp):
        return {"stato": "tolto", "libera": int(t[i0 + jt])}
    if jp >= 0 and jt == jp:
        apertura = o[i0 + jp] >= obiettivo if lato == 1 else o[i0 + jp] * (1 + d[jp]) <= obiettivo
        if apertura:
            return {"stato": "tolto", "libera": int(t[i0 + jp])}
    if jp < 0:
        return {"stato": "scaduto", "libera": scade}
    e = i0 + jp
    limite = int(uscita(e)) if callable(uscita) else uscita
    x = int(np.searchsorted(t, limite))
    fetta = slice(e, x)
    d = q["d"][fetta] * molt
    if lato == 1:
        stop = lo[fetta] <= prot
        meta = h[fetta] >= obiettivo * (1 + s[fetta])
    else:
        stop = h[fetta] * (1 + d) >= prot
        meta = (lo[fetta] * (1 + d) <= obiettivo * (1 - s[fetta])) & q["compra_ok"][fetta]
    if len(meta):
        meta[0] = False
    js, jm = primo(stop), primo(meta)
    if js >= 0 and (jm < 0 or js <= jm):
        j, esito = e + js, "protezione"
    elif jm >= 0:
        j, esito = e + jm, "obiettivo"
    elif x < len(t):
        j, esito = x, "tempo"
    else:
        j, esito = len(t) - 1, "fine dati"
    dj = q["d"][j] * molt
    if esito == "protezione":
        grezzo = min(prot, o[j]) if lato == 1 else max(prot, o[j] * (1 + dj))
        pagato = grezzo * (1 - lato * s[j])
    elif esito == "obiettivo":
        grezzo = pagato = obiettivo
    else:
        base = o[j] if esito == "tempo" else q["c"][j]
        grezzo = base if lato == 1 else base * (1 + dj)
        pagato = grezzo * (1 - lato * s[j])
        if esito == "tempo" and (base <= prot if lato == 1 else grezzo >= prot):
            esito = "protezione"
    netto = lato * (pagato / livello - 1)
    # prima delle spese: le stesse operazioni sui prezzi di vendita, senza differenza né scarto
    if lato == 1:
        prima = grezzo * (1 + q["d"][e] * molt) / livello - 1
        differenza = q["d"][e] * molt
    else:
        prima = 1 - grezzo / (1 + dj) / livello
        differenza = dj
    return {"stato": "eseguito", "libera": int(t[j]), "entrata": int(t[e]), "uscita": int(t[j]), "livello": livello, "netto_prezzo": netto,
            "lordo": prima, "differenza": differenza, "esito": esito}


@lru_cache(None)
def giorni_notte() -> pd.DatetimeIndex:
    g = pd.bdate_range("2015-12-31", "2025-01-10")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def giorno_spostato(minuto) -> pd.DatetimeIndex:
    """Giorno di scambio (finisce alle 17:00 di New York) di un istante in minuti di Greenwich."""
    i = pd.DatetimeIndex(np.asarray(minuto, dtype="datetime64[m]")).tz_localize("UTC").tz_convert(NY).tz_localize(None)
    return (i + SETTE).normalize()


def notti(coppia: str, righe: pd.DataFrame) -> pd.DataFrame:
    incassati, pagati, lira, elenco = [], [], [], []
    inizio, fine = giorno_spostato(righe["entrata"]), giorno_spostato(righe["uscita"])
    calendario = giorni_notte()
    for a, b, lato in zip(inizio, fine, righe["lato"]):
        g = calendario[(calendario >= a) & (calendario < b)] if b > a else calendario[:0]
        if not len(g):
            incassati.append(0.0); pagati.append(0.0); lira.append(0.0); elenco.append(())
            continue
        v = spese.notte(coppia, g, int(lato))
        incassati.append(float(v[v > 0].sum())); pagati.append(float(v[v < 0].sum()))
        vende_lire = coppia.endswith("TRY") and lato == 1
        quante = np.where(g.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
        lira.append(float(-0.20 / 360 * quante.sum()) if vende_lire else 0.0)
        elenco.append(tuple((x.value, float(y)) for x, y in zip(g, v)))
    return righe.assign(notte_incassata=incassati, notte_pagata=pagati, lira_in_piu=lira, notti=elenco)


def casi(coppia: str) -> str:
    q = carica(coppia)
    uscite = []
    for versione, passo in (("A", 1), ("B", 4)):
        sg = segnali(candele(q, passo), passo)
        fine = utc(pd.DatetimeIndex(sg["inizio3"]) + pd.Timedelta(hours=passo) - SETTE, NY)
        ora_ny = (pd.DatetimeIndex(sg["inizio3"]) + pd.Timedelta(hours=passo) - SETTE).hour
        if passo == 1:
            tieni = (ora_ny >= 3) & (ora_ny <= 12)
            sg, fine = sg[tieni].reset_index(drop=True), fine[tieni]
            giorno = pd.DatetimeIndex(sg["inizio3"]).normalize()
            scade = utc(giorno + pd.Timedelta(hours=14), NY)
            chiude = utc(giorno + pd.Timedelta(hours=15, minutes=50), NY)
        else:
            scade = fine_casella(casella(sg["inizio3"], passo) + 6, passo)
        minuto_casella = casella(q["spostato"], passo) if passo == 4 else None
        for molt in COSTI:
            righe = []
            for i, r in enumerate(sg.itertuples(index=False)):
                if passo == 1:
                    uscita = int(chiude[i])
                else:
                    uscita = lambda e: fine_casella([minuto_casella[e] + 30], 4)[0]
                x = simula(q, molt, r.lato, r.livello, r.protezione, r.obiettivo, int(fine[i]), int(scade[i]), uscita)
                x.update(fine=int(fine[i]), lato=int(r.lato), concorde=r.concorde)
                righe.append(x)
            tab = pd.DataFrame(righe)
            eseguiti = notti(coppia, tab[tab["stato"] == "eseguito"])
            tab = tab.join(eseguiti[["notte_incassata", "notte_pagata", "lira_in_piu", "notti"]])
            uscite.append(tab.assign(versione=versione, molt=molt, coppia=coppia))
    pd.concat(uscite, ignore_index=True).to_pickle(CASA / f"casi_{coppia}.pkl")
    return coppia


def conto_coppie(tab: pd.DataFrame, coppie: list, tetto: int | None) -> tuple[pd.DataFrame, int]:
    """Una cosa alla volta per coppia e al massimo `tetto` posizioni. tab ha una riga per segnale, di una versione e di un costo."""
    tab = tab[tab["coppia"].isin(coppie)].sort_values(["fine", "coppia"]).reset_index(drop=True)
    ordine = {c: i for i, c in enumerate(sorted(coppie))}
    coda = [(int(f), 0, ordine[c], i) for i, (f, c) in enumerate(zip(tab["fine"], tab["coppia"]))]
    heapq.heapify(coda)
    stato, libera, entrata, uscita, coppia = (tab[x].to_numpy() for x in ("stato", "libera", "entrata", "uscita", "coppia"))
    occupata, aperte, presi, rifiutati = {}, [], [], 0
    while coda:
        ora, tipo, _, i = heapq.heappop(coda)
        c = coppia[i]
        if tipo == 0:
            if occupata.get(c, 0) > ora or stato[i] in ("senza prezzo", "già oltre"):
                continue
            occupata[c] = libera[i]
            if stato[i] == "eseguito":
                heapq.heappush(coda, (int(entrata[i]), 1, ordine[c], i))
        else:
            aperte = [u for u in aperte if u >= ora]
            if tetto is not None and len(aperte) >= tetto:
                rifiutati += 1
                occupata[c] = ora
                continue
            aperte.append(uscita[i])
            presi.append(i)
    return tab.loc[presi].reset_index(drop=True), rifiutati


def cambi(cal: pd.DatetimeIndex) -> dict:
    """Dollari per unità della seconda valuta, quelli del giorno prima."""
    out = {}
    for v in sorted({c[3:] for c in TUTTE}):
        out[v] = dati.in_dollari(v).reindex(cal, method="ffill").shift(1).bfill().to_numpy(float)
    return out


def posizione_giorno(giorni: pd.DatetimeIndex, cal: pd.DatetimeIndex) -> np.ndarray:
    return np.minimum(cal.searchsorted(giorni), len(cal) - 1)


def percorsi(coppia: str) -> pd.DataFrame:
    """Per le operazioni prese (di ogni conto): valore a ogni fine giorno, guadagno in dollari e, per la versione con costo 1, minuto per minuto."""
    q = carica(coppia)
    ops = pd.read_pickle(CASA / f"presi_{coppia}.pkl")
    cal = dati.calendario()
    cambio = np.load(CASA / "cambi.npz")[coppia[3:]]
    chiusure = utc(cal + pd.Timedelta(hours=17), NY)
    t, c = q["t"], q["c"]
    giorni_in = posizione_giorno(giorno_spostato(ops["entrata"]), cal)
    giorni_out = posizione_giorno(giorno_spostato(ops["uscita"]), cal)
    netto, lordo, valori = [], [], []
    for r, a, b in zip(ops.itertuples(index=False), giorni_in, giorni_out):
        rapporto = cambio[b] / cambio[a]
        netto.append(r.netto_prezzo * rapporto)
        lordo.append(r.lordo * rapporto)
        segni = []
        for g in range(a, b):
            j = int(np.searchsorted(t, chiusure[g])) - 1
            prezzo = c[j] * (1 + q["d"][j] * r.molt) if r.lato == -1 else c[j]
            segni.append((g, r.lato * (prezzo / r.livello - 1) * cambio[g] / cambio[a]))
        segni.append((b, r.netto_prezzo * rapporto))
        valori.append(tuple(segni))
    return ops.assign(netto_cambio=netto, lordo_cambio=lordo, segni=valori)


def serie_di(ops: pd.DataFrame, cal: pd.DatetimeIndex, quota: float, lira: bool = False) -> pd.Series:
    x = np.zeros(len(cal))
    for segni, notti_op, extra, b in zip(ops["segni"], ops["notti"], ops["lira_in_piu"], ops["uscita"]):
        prima = 0.0
        for g, u in segni:
            x[g] += quota * (u - prima)
            prima = u
        for giorno, v in notti_op:
            x[min(cal.searchsorted(pd.Timestamp(giorno)), len(cal) - 1)] += quota * v
        if lira and extra:
            x[segni[-1][0]] += quota * extra
    return pd.Series(x, index=cal)


@lru_cache(None)
def valori_minuto(coppia: str) -> tuple:
    m = dati.minuti(coppia)
    t, c = minuti_interi(m.index), m["c"].to_numpy(np.float32)
    # per chi ha venduto il valore è al prezzo di acquisto, con la differenza normale di quell'ora
    return t, c, (c * (1 + spese.differenza(coppia, m.index))).astype(np.float32)


def dentro_il_giorno(ops: pd.DataFrame, quota: float) -> float:
    """La perdita peggiore dentro un giorno, minuto per minuto, contro il valore delle 17:00 del giorno prima."""
    t0 = int(minuti_interi(np.datetime64("2016-01-01")))
    salti = np.zeros(int(minuti_interi(np.datetime64("2025-01-15"))) - t0)
    for coppia, g in ops.groupby("coppia"):
        t, c, acquisto = valori_minuto(coppia)
        for r in g.itertuples(index=False):
            a, b = int(np.searchsorted(t, r.entrata)), int(np.searchsorted(t, r.uscita))
            prezzo = (c if r.lato == 1 else acquisto)[a:b + 1].astype(float)
            u = quota * r.lato * (prezzo / r.livello - 1)
            u[-1] = quota * r.netto_cambio
            np.add.at(salti, t[a:b + 1] - t0, np.diff(u, prepend=0.0))
            for giorno, v in r.notti:
                istante = utc([pd.Timestamp(giorno) + pd.Timedelta(hours=17)], NY)[0]
                salti[istante - t0] += quota * v
    conto = np.cumsum(salti)
    confini = utc(pd.bdate_range("2015-12-31", "2025-01-10") + pd.Timedelta(hours=17), NY) - t0
    confini = np.clip(confini, 0, len(conto) - 1)
    return float(min(conto[a + 1:b + 1].min() - conto[a] for a, b in zip(confini[:-1], confini[1:]) if b > a))


def esposizione(ops: pd.DataFrame, quota: float) -> tuple[str, float]:
    eventi = []
    for r in ops.itertuples(index=False):
        for valuta, segno in ((r.coppia[:3], r.lato), (r.coppia[3:], -r.lato)):
            eventi += [(r.entrata, 0, valuta, segno * quota), (r.uscita + 1, -1, valuta, -segno * quota)]
    somma, peggio = {}, ("", 0.0)
    for _, _, valuta, v in sorted(eventi):
        somma[valuta] = somma.get(valuta, 0.0) + v
        if abs(somma[valuta]) > peggio[1] + 1e-9:
            peggio = (valuta, abs(somma[valuta]))
    return peggio
