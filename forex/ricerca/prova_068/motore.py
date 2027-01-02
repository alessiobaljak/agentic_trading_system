"""Prova 068: segnali ed esecuzioni (regole in REGOLE.md, letture in AMBIGUITA.md). Una coppia alla volta."""
from __future__ import annotations
import numpy as np
import pandas as pd
from numba import njit
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

QUI = "/home/user/agentic_trading_system/forex/ricerca/prova_068/"
TMP = "/home/user/agentic_trading_system/forex/ricerca/dati/p068/"
NY = "America/New_York"
GRUPPO = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in GRUPPO]
VERSIONI = "ABC"
CORSE = {"netto": (1.0, 1.0), "lordo": (0.0, 0.0), "doppia": (2.0, 1.0)}     # moltiplicatore di differenza, di scarto e interessi
SPECIALE = int(pd.Timestamp("2015-01-15").value // 86_400_000_000_000)


def em(i) -> np.ndarray:
    return np.asarray(i, dtype="datetime64[m]").astype(np.int64)


def utc_di(naive: pd.DatetimeIndex, tz: str) -> np.ndarray:
    return em(naive.tz_localize(tz).tz_convert("UTC").tz_localize(None))


def minuti_forti() -> np.ndarray:
    g = pd.date_range("2015-01-01", "2024-12-31")
    ore = [(g, "08:30", NY), (g, "10:00", NY), (g, "14:00", NY), (g[g >= "2020-01-01"], "07:00", "Europe/London"),
           (g[g < "2020-01-01"], "09:30", "Europe/London"), (g, "12:00", "Europe/London"),
           (g[g < "2022-07-01"], "13:45", "Europe/Berlin"), (g[g >= "2022-07-01"], "14:15", "Europe/Berlin")]
    inizi = [utc_di(d + pd.Timedelta(o + ":00"), z) for d, o, z in ore]
    zone = {"BCE": "Europe/Berlin", "FED": NY, "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
            "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    b = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
    for nome, x in b.groupby("banca"):
        k = [v for n, v in zone.items() if n in nome.upper()]
        if nome.upper() in ("ECB",): k = ["Europe/Berlin"]
        if len(k) != 1: raise ValueError(f"banca senza zona: {nome}")
        inizi.append(utc_di(pd.DatetimeIndex(pd.to_datetime(x["data"] + " " + x["ora_locale"])), k[0]))
    return np.unique(np.concatenate(inizi)[:, None] + np.arange(6))


@njit(cache=False)
def segnali(t, tod, sd, ok_giorno, h, l, c, fine_segnali):
    """ok_giorno: giorno ammesso e campo completo. Ritorna (T, giorno, lato, E, C, durata fuori)."""
    n = len(t); out = np.empty((n // 10 + 10, 6)); m = 0
    i = 0
    while i < n:
        g = sd[i]; j = i
        while j < n and sd[j] == g: j += 1
        if ok_giorno[i]:
            H = -1e18; L = 1e18; k = i
            while k < j and tod[k] < 240:
                H = max(H, h[k]); L = min(L, l[k]); k += 1
            stato = 0; E = 0.0; primo = 0
            while k < j and tod[k] < fine_segnali:
                b = tod[k] // 5; T = t[k] - tod[k] % 5 + 5
                hh = h[k]; ll = l[k]; cc = c[k]; k += 1
                while k < j and tod[k] // 5 == b:
                    hh = max(hh, h[k]); ll = min(ll, l[k]); cc = c[k]; k += 1
                if stato == 1: E = max(E, hh)
                elif stato == -1: E = min(E, ll)
                if cc > H:
                    if stato != 1: stato = 1; E = hh; primo = T
                elif cc < L:
                    if stato != -1: stato = -1; E = ll; primo = T
                elif cc > L and cc < H and stato != 0:
                    out[m, 0] = T; out[m, 1] = g; out[m, 2] = -stato; out[m, 3] = E; out[m, 4] = cc; out[m, 5] = T - primo; m += 1
                    stato = 0
        i = j
    return out[:m]


@njit(cache=False)
def esegui(t, o, h, l, d, f, S, chiusura, sc, md, ms):
    """Un'operazione alla volta. Colonne: indice segnale, i, j, prezzo di entrata, prezzo di uscita, motivo (0 protezione, 1 obiettivo, 2 ora, 3 fine dati),
    d al momento in cui si compra, scarto entrata, scarto uscita, subito. conta = (senza prezzo, oltre protezione/obiettivo, occupato)."""
    n = len(t); out = np.empty((len(S), 10)); m = 0; libero = -1.0; conta = np.zeros(3)
    for q in range(len(S)):
        T = S[q, 0]; lato = int(S[q, 2]); E = S[q, 3]; C = S[q, 4]
        if T <= libero: conta[2] += 1; continue
        i = np.searchsorted(t, int(T))
        if i >= n or t[i] - T >= 5: conta[0] += 1; continue
        tg = C + 2 * (C - E) if lato > 0 else C - 2 * (E - C)
        op = o[i]
        if (lato > 0 and (op <= E or op >= tg)) or (lato < 0 and (op >= E or op <= tg)): conta[1] += 1; continue
        s0 = sc * ms * (3.0 if f[i] else 1.0)
        pe = op * (1 + d[i] * md) * (1 + s0) if lato > 0 else op * (1 - s0)
        X = chiusura[q]; j = i; pu = 0.0; motivo = -1; s1 = 0.0; subito = 0.0
        while j < n and t[j] < X:
            s = sc * ms * (3.0 if f[j] else 1.0)
            if lato > 0:
                if o[j] <= E: pu = o[j] * (1 - s); motivo = 0; s1 = s
                elif l[j] <= E: pu = E * (1 - s); motivo = 0; s1 = s
                elif j > i and h[j] >= tg * (1 + s): pu = tg; motivo = 1
            else:
                a = 1 + d[j] * md
                if o[j] * a >= E:
                    pu = o[j] * a * (1 + s); motivo = 0; s1 = s
                    if j == i: subito = 1.0
                elif h[j] * a >= E: pu = E * (1 + s); motivo = 0; s1 = s
                elif j > i and l[j] * a <= tg * (1 - s): pu = tg; motivo = 1
            if motivo >= 0: break
            j += 1
        if motivo < 0:
            if j >= n: j = n - 1; motivo = 3
            else: motivo = 2
            s1 = sc * ms * (3.0 if f[j] else 1.0)
            pu = o[j] * (1 - s1) if lato > 0 else o[j] * (1 + d[j] * md) * (1 + s1)
        dc = d[i] * md if lato > 0 else d[j] * md
        out[m, 0] = q; out[m, 1] = i; out[m, 2] = j; out[m, 3] = pe; out[m, 4] = pu; out[m, 5] = motivo; out[m, 6] = dc; out[m, 7] = s0; out[m, 8] = s1; out[m, 9] = subito; m += 1
        libero = t[j]
    return out[:m], conta


def carica(coppia: str) -> dict:
    x = dati.minuti(coppia, range(2015, 2025)); idx = x.index.as_unit("ns")
    t = em(idx); ny = em(idx.tz_localize("UTC").tz_convert(NY).tz_localize(None))
    f = np.isin(t, minuti_forti())
    return {"t": t, "ny": ny, "o": x["o"].to_numpy(), "h": x["h"].to_numpy(), "l": x["l"].to_numpy(), "c": x["c"].to_numpy(), "f": f,
            "d": spese.differenza(coppia, idx, f), "d0": spese.differenza(coppia, idx)}


def segnali_versione(P: dict, v: str):
    """Ritorna i segnali e (giorni ammessi, giorni con campo completo) del 2016-2024."""
    loc = P["ny"] + (420 if v == "B" else 0); sd = loc // 1440; tod = loc % 1440
    ini, fine = (pd.Timestamp(a).value // 86_400_000_000_000 for a in ("2016-01-01", "2024-12-31"))
    feriale = (sd + 3) % 7 < 5
    ammesso = feriale & (((sd >= ini) & (sd <= fine)) | (sd == SPECIALE))
    giorni, inv = np.unique(sd, return_inverse=True)
    ore = np.zeros((len(giorni), 4)); m = tod < 240
    np.add.at(ore, (inv[m], tod[m] // 60), 1)
    completo = (ore >= 15).all(axis=1)
    h, l, c = P["h"], P["l"], P["c"]
    if v == "B":
        k = 1 + P["d0"] / 2; h, l, c = h * k, l * k, c * k
    S = segnali(P["t"], tod, sd, ammesso & completo[inv], h, l, c, 1380 if v == "B" else 960)
    dentro = (giorni >= ini) & (giorni <= fine) & ((giorni + 3) % 7 < 5)
    return S, (int(dentro.sum()), int((dentro & completo).sum()))


def chiusure(S: np.ndarray) -> np.ndarray:
    g = pd.DatetimeIndex(pd.to_datetime(S[:, 1].astype(np.int64), unit="D"))
    return utc_di(g + pd.Timedelta("16:50:00"), NY)
