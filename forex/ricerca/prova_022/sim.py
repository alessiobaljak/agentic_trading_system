"""Le operazioni di una coppia, minuto per minuto, con tutte le spese."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_022.comune import *

BANCHE = {"FED": "America/New_York", "BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
          "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}


def _eventi():
    g = pd.date_range("2016-01-01", "2024-12-31")
    fisso = lambda giorni, ora, zona: (giorni + pd.Timedelta(ora + ":00")).tz_localize(zona).tz_convert("UTC").tz_localize(None)
    e = [fisso(g, o, "America/New_York") for o in ("08:30", "10:00", "14:00")]
    e += [fisso(g[g.year >= 2020], "07:00", "Europe/London"), fisso(g[g.year < 2020], "09:30", "Europe/London"), fisso(g, "12:00", "Europe/London")]
    e += [fisso(g[g < "2022-07-01"], "13:45", "Europe/Berlin"), fisso(g[g >= "2022-07-01"], "14:15", "Europe/Berlin")]
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    for banca, x in b.groupby("banca"):
        t = pd.to_datetime(x["data"] + " " + x["ora_locale"])
        e.append(pd.DatetimeIndex(t).tz_localize(BANCHE[banca]).tz_convert("UTC").tz_localize(None))
    return np.unique(np.concatenate([x.as_unit("s").asi8 for x in e]))


EVENTI = _eventi()


def notizie(utc):
    i = np.searchsorted(EVENTI, utc - 300)
    return (i < len(EVENTI)) & (EVENTI[np.minimum(i, len(EVENTI) - 1)] <= utc + 300)


class Coppia:
    def __init__(self, nome):
        m = dati.minuti(nome)
        self.nome, self.s = nome, spese.scarto(nome)
        self.utc, self.tt = tempi(m.index)
        self.o, self.h, self.l, self.c = (m[x].to_numpy(np.float64) for x in "ohlc")
        self.d = spese.differenza(nome, m.index)
        self.f = np.where(notizie(self.utc), 3.0, 1.0)

    def simula(self, slot, dur, lato, passo, K=1.0, percorsi=True):
        """Una riga per candidato; entrata = primo minuto nei primi 5, uscita = primo minuto dalla fine della candela, protezione a 3 passi."""
        o, h, l, c, d, f, s, tt = self.o, self.h, self.l, self.c, self.d, self.f, self.s, self.tt
        inizio = slot * dur * 3600
        fine = inizio + dur * 3600 - np.where((dur == 4) & (slot % 6 == 5), 600, 0)
        ie, ix = np.searchsorted(tt, inizio), np.searchsorted(tt, fine)
        righe, mappa = [], []
        for n in range(len(slot)):
            e, x, L = int(ie[n]), int(ix[n]), int(lato[n])
            assert e < len(tt) and tt[e] < inizio[n] + 300
            ultimo = x >= len(tt)
            bid_e = o[e]
            if L > 0:
                Ein = bid_e * (1 + d[e] * f[e] * K) * (1 + s * f[e])
                liv = Ein - 3 * passo[n]
                tocco = np.flatnonzero(l[e:x] <= liv)
            else:
                Ein = bid_e * (1 - s * f[e])
                liv = Ein + 3 * passo[n]
                alto = h[e:x] * (1 + d[e:x] * f[e:x] * K)
                tocco = np.flatnonzero(alto >= liv)
            stop = len(tocco) > 0
            if stop:
                j = e + int(tocco[0])
                if L > 0:
                    bid_x = o[j] if o[j] <= liv else liv
                else:
                    bid_x = o[j] if o[j] * (1 + d[j] * f[j] * K) >= liv else liv / (1 + d[j] * f[j] * K)
            elif ultimo:
                j, bid_x = len(tt) - 1, c[-1]
            else:
                j, bid_x = x, o[x]
            if L > 0:
                Out = bid_x * (1 - s * f[j])
                netto = Out / Ein - 1
                diff = d[e] * f[e] * K
            else:
                Out = bid_x * (1 + d[j] * f[j] * K) * (1 + s * f[j])
                netto = 1 - Out / Ein
                diff = d[j] * f[j] * K
            g0, g1 = int(tt[e] // GIORNO), int(tt[j] // GIORNO)
            parti, pos, neg, prima = [], 0.0, 0.0, 0.0
            if g1 > g0:
                notti = [g for g in range(g0, g1) if (g + 3) % 7 < 5]
                ints = spese.notte(self.nome, np.array(notti).astype("datetime64[D]"), L)
                cum = 0.0
                for g, z in zip(notti, ints):
                    cum += z
                    pos, neg = pos + max(z, 0), neg + min(z, 0)
                    q = np.searchsorted(tt, (g + 1) * GIORNO) - 1
                    val = (c[q] * (1 - s) / Ein - 1 if L > 0 else 1 - c[q] * (1 + d[q]) * (1 + s) / Ein) + cum
                    parti.append((g, val - prima))
                    prima = val
                netto += cum
            parti.append((g1, netto - prima))
            righe.append((self.utc[e], self.utc[j], L * (bid_x / bid_e - 1), netto, diff, s * (f[e] + f[j]), pos, neg, stop, tt[e] - inizio[n],
                          0 if stop else tt[j] - fine[n], parti))
            if percorsi:
                if L > 0:
                    v = l[e:j] * (1 - s * f[e:j]) / Ein - 1
                else:
                    v = 1 - h[e:j] * (1 + d[e:j] * f[e:j] * K) * (1 + s * f[e:j]) / Ein
                passi = np.diff(np.r_[0.0, v, netto]).astype(np.float32)
                mappa.append((self.utc[e:j + 1].copy(), passi))
        t = pd.DataFrame(righe, columns=["e_utc", "x_utc", "lordo", "netto", "differenza", "scarto", "int_incassati", "int_pagati", "protezione",
                                         "ritardo_entrata", "ritardo_uscita", "parti"])
        if percorsi:
            t["percorso"] = pd.Series(mappa, index=t.index, dtype=object)
        return t
