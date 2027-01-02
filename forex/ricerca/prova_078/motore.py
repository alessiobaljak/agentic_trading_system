"""Prova 078: operazioni (una coppia alla volta) e conti. Regole in REGOLE.md della stessa cartella, letture in AMBIGUITA.md. Nessun caso casuale: nessun seme.

percorsi() -> per ogni operazione: guadagno per unità di valore, interessi, valore a ogni minuto dall'entrata all'uscita.
simula()   -> un conto: quote, tetto di 5 volte, serie giornaliera, perdita peggiore dentro il giorno."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI, PRINCIPALI

RADICE = Path("/home/user/agentic_trading_system/forex/ricerca")
QUI = RADICE / "prova_078"
DATI = RADICE / "dati" / "p078"
NY = "America/New_York"
VALUTE = ["USD", "EUR", "GBP", "JPY", "AUD", "NZD", "CAD", "CHF"]
COPPIE = PRINCIPALI + INCROCI
VERSIONI = {"A": ("A", 5), "B": ("A", 10), "C": ("C", 10)}
ZERO = np.datetime64("2016-01-01T00:00", "m")
LUNGA = int((np.datetime64("2025-01-02T00:00", "m") - ZERO) / np.timedelta64(1, "m"))
LOCALI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "RBA": "Australia/Sydney", "SNB": "Europe/Zurich",
          "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
CAL = dati.calendario()


def idx(t) -> np.ndarray:
    return ((np.asarray(t, "datetime64[m]") - ZERO) / np.timedelta64(1, "m")).astype(np.int64)


def utc(giorni, ora: str, zona: str) -> np.ndarray:
    t = pd.DatetimeIndex(pd.to_datetime([f"{pd.Timestamp(g).date()} {ora}" for g in giorni])).tz_localize(zona)
    return t.tz_convert("UTC").tz_localize(None).values


CHIUSURE = idx(utc(CAL, "17:00", NY))


def notizie() -> dict:
    """Istanti (indice del minuto) in cui la spesa va per 3: comuni a tutte le coppie e, per valuta, le righe ad alto impatto con l'ora."""
    g = pd.bdate_range("2016-01-01", "2024-12-31")
    fissi = [idx(utc(g, o, NY)) for o in ("08:30", "10:00", "14:00")] + [idx(utc(g[g.year >= 2020], "07:00", "Europe/London")), idx(utc(g[g.year < 2020], "09:30", "Europe/London")),
             idx(utc(g, "12:00", "Europe/London")), idx(utc(g[g < "2022-07-01"], "13:45", "Europe/Berlin")), idx(utc(g[g >= "2022-07-01"], "14:15", "Europe/Berlin"))]
    bc = pd.read_csv(RADICE / "banche_centrali.csv")
    for b, x in bc.groupby("banca"):
        if b in LOCALI: fissi.append(idx([utc([d], o, LOCALI[b])[0] for d, o in zip(x.data, x.ora_locale) if isinstance(o, str)]))
    f = pd.read_csv(DATI / "tmp" / "ff.csv", usecols=["DateTime", "Currency", "Impact"])
    f = f[(f.Impact == "High Impact Expected") & (f.DateTime >= "2016") & (f.DateTime < "2025") & ~f.DateTime.str[11:16].isin(["00:00", "23:59"])]
    t = pd.to_datetime(f.DateTime, utc=True, format="ISO8601").dt.tz_localize(None)
    comuni = np.unique(np.concatenate(fissi))
    return {v: np.union1d(comuni, idx(t[f.Currency == v].values)) for v in VALUTE}


def vicino(ist: np.ndarray, i: int) -> bool:
    k = np.searchsorted(ist, i - 5)
    return bool(k < len(ist) and ist[k] <= i + 5)


def griglia(coppia: str):
    d = dati.minuti(coppia)
    k = idx(d.index.values)
    o = np.full(LUNGA, np.nan); c = np.full(LUNGA, np.nan)
    o[k] = d["o"].to_numpy(); c[k] = d["c"].to_numpy()
    return o, c, k


def cambi() -> dict:
    """Dollari per unità di ogni valuta, a ogni minuto: l'ultimo prezzo di chiusura fino a quel minuto compreso."""
    out = {"USD": None}
    for v in VALUTE[1:]:
        dritta = v + "USD" in COPPIE
        _, c, _ = griglia(v + "USD" if dritta else "USD" + v)
        s = pd.Series(c).ffill().bfill().to_numpy()
        out[v] = (s if dritta else 1 / s).astype(np.float32)
    return out


def elenco_operazioni(versione: str) -> pd.DataFrame:
    nome, n = VERSIONI[versione]
    casi = pd.read_csv(DATI / f"casi_{nome}.csv", parse_dates=["D"])
    righe = []
    for caso, k in casi.sort_values(["D", "valuta"]).reset_index(drop=True).iterrows():
        d = np.datetime64(k.D.date())
        ent, usc = np.busday_offset(d, -n, roll="forward"), np.busday_offset(d, -1, roll="forward")
        te, tx = utc([ent], "11:00", NY)[0], utc([usc], "11:00", NY)[0]
        for altra in VALUTE:
            if altra == k.valuta: continue
            base = k.valuta + altra in COPPIE
            coppia = k.valuta + altra if base else altra + k.valuta
            righe.append((caso, k.valuta, k.D, coppia, int(k.verso if base else -k.verso), pd.Timestamp(ent), pd.Timestamp(usc), int(idx(te)), int(idx(tx))))
    return pd.DataFrame(righe, columns=["caso", "banca", "D", "coppia", "lato", "g_entrata", "g_uscita", "i_te", "i_tx"])


def notti_di(coppia: str, g: pd.Timestamp, lato: int):
    """(interesse netto, parte del margine) di una notte per unità di valore."""
    netto = float(spese.notte(coppia, [g], lato)[0])
    quante = 3 if g.dayofweek == (3 if coppia in spese.GIOVEDI else 2) else 1
    return netto, -spese.MARGINE_BASE * quante / 360


def una(r, o, c, esistenti, cx, ist):
    """Una operazione. None se si salta (con il motivo)."""
    if r.g_entrata < CAL[0]: return None, "prima del 2016"
    k = np.searchsorted(esistenti, r.i_te)
    if k >= len(esistenti) or esistenti[k] > r.i_te + 5: return None, "manca il prezzo di entrata"
    ie = int(esistenti[k])
    k = np.searchsorted(esistenti, r.i_tx)
    if k >= len(esistenti): return None, "manca il prezzo di uscita"
    ix = int(esistenti[k])
    p0, p1, lato, coppia = o[ie], o[ix], r.lato, r.coppia
    quota = coppia[3:]
    cam = (lambda i: 1.0) if quota == "USD" else (lambda i: float(cx[quota][i]))
    ce, cu = cam(ie - 1), cam(ix - 1)
    fe, fx = vicino(ist, ie), vicino(ist, ix)
    compra = ie if lato > 0 else ix
    d = float(spese.differenza(coppia, [ZERO + np.timedelta64(compra, "m")], forti=[fe or fx])[0])
    s = spese.scarto(coppia); se, sx = s * (3 if fe else 1), s * (3 if fx else 1)
    lordo = lato * (p1 / p0 - 1) * cu / ce
    prima, dopo = np.searchsorted(CHIUSURE, ie), np.searchsorted(CHIUSURE, ix)                     # giorni di scambio di entrata e uscita
    tratto = pd.Series(c[ie:ix + 1]).ffill().bfill().to_numpy()
    tasso = np.ones(ix - ie + 1) if quota == "USD" else cx[quota][ie:ix + 1] / ce
    interesse = np.zeros(ix - ie + 1); differenziale = []; margine = 0.0
    for j in range(prima, dopo):
        netto, m = notti_di(coppia, CAL[j], lato)
        differenziale.append(netto - m); margine += m
        interesse[max(int(CHIUSURE[j]) - ie - 1, 0):] += netto                                    # conta dalla chiusura di quel giorno
    out = {"ie": ie, "ix": ix, "forti": int(fe) + int(fx), "slittata": int(ix > r.i_tx + 5), "notti": dopo - prima, "lordo": lordo,
           "interessi_incassati": sum(x for x in differenziale if x > 0), "interessi_pagati": sum(x for x in differenziale if x < 0), "margine": margine,
           "primo": prima, "ultimo": dopo}
    for nome, m in (("", 1), ("2", 2)):
        if lato > 0: ee, xe, segna = p0 * (1 + m * (d + se)), p1 * (1 - m * sx), tratto
        else: ee, xe, segna = p0 * (1 - m * se), p1 * (1 + m * (d + sx)), tratto * (1 + m * d)
        valore = lato * (segna / ee - 1) * tasso
        finale = lato * (xe / ee - 1) * cu / ce
        valore[-1] = finale
        out["prezzo" + nome] = finale
        out["via" + nome] = (valore + interesse).astype(np.float32)
    out["differenza"] = d * cu / ce
    out["scarto"] = lordo - out["prezzo"] - out["differenza"]
    out["netto"] = out["prezzo"] + sum(differenziale) + margine
    out["netto2"] = out["prezzo2"] + sum(differenziale) + margine
    return out, ""


def percorsi() -> dict:
    ops = {v: elenco_operazioni(v) for v in VERSIONI}
    cx, ist = cambi(), notizie()
    ris = {v: [None] * len(ops[v]) for v in VERSIONI}
    salti = []
    for coppia in COPPIE:
        o, c, esistenti = griglia(coppia)
        qui = np.union1d(ist[coppia[:3]], ist[coppia[3:]])
        for v, t in ops.items():
            for i in np.flatnonzero(t.coppia.to_numpy() == coppia):
                out, motivo = una(t.iloc[i], o, c, esistenti, cx, qui)
                if out is None: salti.append((v, coppia, str(t.D.iloc[i].date()), motivo))
                else: ris[v][i] = t.iloc[i].to_dict() | out
    return {v: [x for x in ris[v] if x is not None] for v in VERSIONI}, salti


def simula(ops: list, per_caso: float = 2.0, quota: float = 1 / 7, doppie: bool = False):
    """Conto da 10.000 $. Restituisce serie giornaliera, perdita peggiore dentro il giorno, leva massima e quota di conto di ogni operazione."""
    via = "via2" if doppie else "via"
    per_giorno_e, per_giorno_x = {}, {}
    for i, r in enumerate(ops):
        per_giorno_e.setdefault(r["primo"], []).append(i)
    conto, aperte, serie = 10000.0, {}, np.zeros(len(CAL))
    dentro, leva, pesi = np.zeros(len(CAL)), 0.0, np.zeros(len(ops))
    for j in range(len(CAL)):
        nuove = per_giorno_e.get(j, [])
        if nuove:
            inizio = min(ops[i]["i_te"] for i in nuove)
            occupato = sum(n for i, (n, _) in aperte.items() if ops[i]["ix"] > inizio) / conto
            casi = sorted({ops[i]["caso"] for i in nuove})
            taglia_caso = min(per_caso, max(5.0 - occupato, 0.0) / len(casi))
            for i in nuove:
                aperte[i] = (conto * taglia_caso * quota, 0.0); pesi[i] = taglia_caso * quota
            leva = max(leva, occupato + sum(aperte[i][0] for i in nuove) / conto)
        if not aperte: continue
        inizio_g, fine = (CHIUSURE[j - 1] if j else 0), CHIUSURE[j]
        curva = np.zeros(int(fine - inizio_g), dtype=float); pnl = 0.0
        for i in list(aperte):
            n, prima = aperte[i]; r = ops[i]; p = r[via]
            ultimo = r["ultimo"] <= j
            a = max(int(inizio_g), r["ie"]); b = min(int(fine), r["ix"] + 1)
            tratto = np.zeros(len(curva))
            if b > a: tratto[a - int(inizio_g):b - int(inizio_g)] = p[a - r["ie"]:b - r["ie"]] - prima
            if b < fine: tratto[max(b - int(inizio_g), 0):] = p[-1] - prima
            ora = float(p[-1]) if ultimo else float(p[int(fine) - 1 - r["ie"]])
            pnl += n * (ora - prima); curva += n * tratto
            if ultimo: del aperte[i]
            else: aperte[i] = (n, ora)
        serie[j] = pnl / conto
        dentro[j] = min(float(curva.min()) / conto, serie[j], 0.0)
        conto += pnl
    return pd.Series(serie, index=CAL), pd.Series(dentro, index=CAL), leva, pesi
