"""Motore della prova 038: candele delle materie prime e delle coppie, segnali, entrate, protezioni, uscite, spese. Solo 2016-2024."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from forex.ricerca import dati, spese
from forex.ricerca.prova_038.scarica_materie import DOVE

NY = "America/New_York"
MINUTO = 60_000_000_000
PETROLIO = "USDCAD EURCAD GBPCAD CADCHF CADJPY USDNOK EURNOK".split()
ORO = "AUDUSD EURAUD GBPAUD AUDCHF AUDJPY NZDUSD EURNZD GBPNZD NZDCHF NZDJPY".split()
GRUPPO = PETROLIO + ORO
ACCANTO = ["USDMXN", "USDZAR", "ZARJPY"]
TUTTE = GRUPPO + ACCANTO
LEGATE = ("CAD", "NOK", "AUD", "NZD", "MXN", "ZAR")
MATERIA = {c: ("BCOUSD" if c in PETROLIO + ["USDMXN"] else "XAUUSD") for c in TUTTE}
VERSO = {c: (1 if c[:3] in LEGATE else -1) for c in TUTTE}
PRIMA_ORA = {"BCOUSD": 4, "XAUUSD": 1}        # prima casella oraria (0 = 17-18 di New York) controllata per le candele mancanti
BANCHE = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo",
          "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
CAL = dati.calendario()
ORE4 = {2: 5, 3: 9, 4: 13}                     # blocco di 4 ore -> ora di New York in cui finisce


def scambio(indice: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Ora di New York spostata di 7 ore: la data è il giorno di scambio, l'ora 0 è 17-18 di New York."""
    return indice.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)


def tabelle(d: pd.DataFrame) -> dict:
    """Per giorno di scambio (righe = calendario) e casella oraria: chiusura delle candele valide di 1 e 4 ore."""
    s = scambio(d.index)
    g = d.groupby([s.normalize(), s.hour]).agg(c=("c", "last"), n=("c", "size"))
    g = g.reindex(pd.MultiIndex.from_product([CAL, range(24)]))
    buona = (g.n >= 15).to_numpy().reshape(len(CAL), 24)
    c = g.c.to_numpy(float).reshape(len(CAL), 24)
    b4 = buona.reshape(len(CAL), 6, 4).all(axis=2)
    return {"c1": np.where(buona, c, np.nan), "c4": np.where(b4, c[:, 3::4], np.nan), "ok1": buona, "ok4": b4}


def rendimenti(c: np.ndarray):
    """Rendimento di ogni candela sulla precedente e deviazione standard della stessa ora nei 60 giorni prima (almeno 40)."""
    r = np.full(c.shape, np.nan)
    r[:, 1:] = np.log(c[:, 1:] / c[:, :-1])
    s = pd.DataFrame(r).rolling(60, min_periods=40).std().shift(1).to_numpy()
    return r, s


@lru_cache(None)
def materia(simbolo: str) -> dict:
    d = pd.concat([pd.read_parquet(DOVE / f"{simbolo}_{a}.parquet") for a in range(2016, 2025)]).astype(float)
    d = d[d.index < pd.Timestamp("2025-01-01")]
    brutte = d.index[d.l < 1]
    pulito = dati.pulisci(d[d.l >= 1])
    t = tabelle(pulito)
    if len(brutte):
        s = scambio(brutte)
        i, j = CAL.get_indexer(s.normalize()), np.asarray(s.hour)
        i, j = i[i >= 0], j[i >= 0]
        t["ok1"][i, j] = False
        t["c1"][i, j] = np.nan
        t["ok4"][i, j // 4] = False
        t["c4"][i, j // 4] = np.nan
    manca1 = ~t["ok1"]
    manca1[:, :PRIMA_ORA[simbolo]] = False
    manca4 = ~t["ok4"]
    manca4[:, 0] = False
    r1, s1 = rendimenti(t["c1"])
    r4, s4 = rendimenti(t["c4"])
    return {"r1": r1, "s1": s1, "r4": r4, "s4": s4, "manca1": np.logical_or.accumulate(manca1, axis=1),
            "manca4": np.logical_or.accumulate(manca4, axis=1), "tolti": len(d) - len(pulito), "sotto_uno": len(brutte)}


@lru_cache(None)
def eventi() -> np.ndarray:
    b = pd.read_csv(spese.QUI / "banche_centrali.csv")
    t = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(BANCHE[r.banca]).tz_convert("UTC").tz_localize(None) for r in b.itertuples()]
    return np.sort(np.array(t, dtype="datetime64[m]").astype(np.int64))


def finestre(indice: pd.DatetimeIndex) -> np.ndarray:
    """3 entro 5 minuti da un'ora dei dati o da una riunione di banca centrale, 1 altrove."""
    u = indice.tz_localize("UTC")

    def locale(zona):
        x = u.tz_convert(zona)
        return np.asarray(x.hour * 60 + x.minute), x

    def vicino(m, w):
        return np.abs(m - w) <= 5

    m, _ = locale(NY)
    f = vicino(m, 510) | vicino(m, 600) | vicino(m, 840)
    m, x = locale("Europe/London")
    anno = np.asarray(x.year)
    f |= (vicino(m, 420) & (anno >= 2020)) | (vicino(m, 570) & (anno < 2020)) | vicino(m, 720)
    m, x = locale("Europe/Berlin")
    prima = np.asarray(x.tz_localize(None) < pd.Timestamp("2022-07-01"))
    f |= (vicino(m, 825) & prima) | (vicino(m, 855) & ~prima)
    e = eventi()
    t = np.asarray(indice.values.astype("datetime64[m]")).astype(np.int64)
    k = np.searchsorted(e, t)
    f |= (np.abs(t - e[np.clip(k, 0, len(e) - 1)]) <= 5) | (np.abs(t - e[np.clip(k - 1, 0, len(e) - 1)]) <= 5)
    return np.where(f, 3.0, 1.0)


def carica_coppia(coppia: str) -> dict:
    d = dati.minuti(coppia)
    idx = d.index
    mult = finestre(idx)
    s = scambio(idx)
    ny = s - pd.Timedelta(hours=7)
    t = tabelle(d)
    r1, s1 = rendimenti(t["c1"])
    r4, s4 = rendimenti(t["c4"])
    return {"coppia": coppia, "t": idx.values.astype("datetime64[ns]").astype(np.int64), "o": d.o.to_numpy(float), "h": d.h.to_numpy(float),
            "l": d.l.to_numpy(float), "c": d.c.to_numpy(float), "s": spese.differenza(coppia, idx) * mult, "k": spese.scarto(coppia) * mult,
            "giorno": s.normalize().values.astype("datetime64[D]"), "minuto": np.asarray(ny.hour * 60 + ny.minute),
            "r1": r1, "s1": s1, "r4": r4, "s4": s4}


def segnali(p: dict, versione: str) -> list:
    """versione: A, B, C, controllo. Lista di (giorno i, ora di New York di fine candela, verso, sigma della coppia)."""
    m = materia(MATERIA[p["coppia"]])
    if versione == "B":
        caselle, r, s, manca, soglia = list(ORE4), m["r4"], m["s4"], m["manca4"], 1.5
        rc, sc = p["r4"], p["s4"]
    else:
        caselle, r, s, manca, soglia = list(range(9, 19)), m["r1"], m["s1"], m["manca1"], 2.0
        rc, sc = p["r1"], p["s1"]
    with np.errstate(invalid="ignore", divide="ignore"):
        scossa = (np.abs(r / s) >= soglia) & ~manca
        verso = np.where(scossa, np.sign(r), 0.0)
        if versione == "controllo":
            verso = np.vstack([np.zeros((1, verso.shape[1])), verso[:-1]])
        buono = (verso != 0) & (sc > 0)
        if versione != "C":
            buono &= np.abs(rc / sc) < 1
    out = []
    for i in np.nonzero(buono[:, caselle].any(axis=1))[0]:
        j = next(j for j in caselle if buono[i, j])
        ora = ORE4[j] if versione == "B" else j - 6
        out.append((int(i), ora, int(verso[i, j]) * VERSO[p["coppia"]], float(sc[i, j])))
    return out


def istante(giorno: pd.Timestamp, ora: int, minuto: int = 0) -> int:
    return (giorno + pd.Timedelta(hours=ora, minutes=minuto)).tz_localize(NY).tz_convert("UTC").value


def operazione(p: dict, i: int, ora: int, lato: int, sigma: float, versione: str, doppia: float = 1.0) -> dict | None:
    t, o = p["t"], p["o"]
    g = CAL[i]
    fine = istante(g, ora)
    a = int(np.searchsorted(t, fine + 6 * MINUTO))
    if a >= len(t) or t[a] > fine + 30 * MINUTO:
        return None
    ultima = istante(g, 15, 50)
    meta = ultima if versione == "B" else min(int(t[a]) + 240 * MINUTO, ultima)
    z = int(np.searchsorted(t, meta))
    if z >= len(t):
        return None
    s = p["s"][a:z + 1] * doppia
    k = p["k"][a:z + 1]
    n = z - a
    if lato > 0:
        paga = o[a] * (1 + s[0]) * (1 + k[0])
        livello = paga * (1 - 3 * sigma)
        tocco = np.nonzero(p["l"][a:z] <= livello)[0]
    else:
        incassa = o[a] * (1 - k[0])
        livello = incassa * (1 + 3 * sigma)
        tocco = np.nonzero(p["h"][a:z] * (1 + s[:n]) >= livello)[0]
    protetta = len(tocco) > 0
    u = int(tocco[0]) if protetta else n
    x = o[a + u]
    if lato > 0:
        esce = min(livello, x) if protetta else x
        netto = esce * (1 - k[u]) / paga - 1
        senza_scarto = esce / (o[a] * (1 + s[0])) - 1
        lordo = esce / o[a] - 1
        peggio = p["l"][a:a + u] / paga - 1
    else:
        ask = max(livello, x * (1 + s[u])) if protetta else x * (1 + s[u])
        netto = 1 - ask * (1 + k[u]) / incassa
        senza_scarto = 1 - ask / o[a]
        lordo = 1 - ask / (1 + s[u]) / o[a]
        peggio = 1 - p["h"][a:a + u] * (1 + s[:u]) / incassa
    j = a + u
    entra, esce_g = p["giorno"][a], p["giorno"][j]
    notte, cambio, notti = 0.0, 1.0, []
    if esce_g > entra:
        notti = pd.bdate_range(entra, pd.Timestamp(esce_g) - pd.Timedelta(days=1))
        notte = float(spese.notte(p["coppia"], notti, lato).sum()) if len(notti) else 0.0
        valuta = p["coppia"][3:]
        if valuta != "USD":
            q = dati.in_dollari(valuta)
            cambio = float(q[q.index < pd.Timestamp(esce_g)].iloc[-1] / q[q.index < pd.Timestamp(entra)].iloc[-1])
    return {"a": a, "z": j, "coppia": p["coppia"], "lato": lato, "sigma": sigma, "ora": ora, "candela": g, "entrata": int(t[a]),
            "uscita": int(t[j]), "protetta": protetta, "lordo": lordo * cambio, "differenza": (lordo - senza_scarto) * cambio,
            "scarto": (senza_scarto - netto) * cambio, "notte": notte, "netto": netto * cambio + notte, "cambio": cambio, "notti": notti,
            "peggio": peggio, "giorno": entra, "giorno_uscita": esce_g}


def giornata(giorno) -> int:
    """Casella del calendario; un giorno fuori calendario passa al successivo."""
    return min(int(CAL.searchsorted(pd.Timestamp(giorno))), len(CAL) - 1)


def per_giorni(p: dict, x: dict) -> list:
    """Per ogni giorno di vita dell'operazione: (casella del calendario, guadagno del giorno, minuti dalle 17, valore peggiore al minuto).
    Le posizioni ancora aperte alle 17:00 di New York sono valutate all'ultimo prezzo del giorno."""
    a, z, lato = x["a"], x["z"], x["lato"]
    da_17 = (p["minuto"] [a:z + 1] - 17 * 60) % 1440
    if x["giorno"] == x["giorno_uscita"]:
        return [(giornata(x["giorno"]), x["netto"], da_17[:-1], x["peggio"], da_17[-1])]
    giorni = p["giorno"][a:z + 1]
    entra = p["o"][a] * (1 + p["s"][a]) if lato > 0 else p["o"][a]
    notti = {np.datetime64(d.date()): float(spese.notte(x["coppia"], [d], lato)[0]) for d in x["notti"]}
    out, fatto = [], 0.0
    for d in np.unique(giorni):
        qui = np.nonzero(giorni == d)[0]
        if d == x["giorno_uscita"]:
            valore = x["netto"]
        else:
            b = a + qui[-1]
            segna = p["c"][b] if lato > 0 else p["c"][b] * (1 + p["s"][b])
            valore = lato * (segna / entra - 1) + sum(v for e, v in notti.items() if e <= d)
        dentro = qui[qui < z - a]
        prezzo = p["l"][a + dentro] if lato > 0 else p["h"][a + dentro] * (1 + p["s"][a + dentro])
        peggio = lato * (prezzo / entra - 1) - fatto
        out.append((giornata(d), valore - fatto, da_17[dentro], peggio, da_17[qui[-1]]))
        fatto = valore
    return out
