"""Prova 019: dalle regole alle operazioni candidate di una coppia (senza limiti di leva, che si mettono in conti.py)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

DURATE = {"A": 1, "B": 2, "C": 4}
NY, LON, FRA, UTC = "America/New_York", "Europe/London", "Europe/Berlin", "UTC"
H = pd.Timedelta(hours=1)


def notizie(idx: pd.DatetimeIndex) -> np.ndarray:
    u = idx.tz_localize(UTC); out = np.zeros(len(idx), bool)
    for zona, ora, cond in ((NY, 510, None), (NY, 600, None), (NY, 840, None), (LON, 420, "dal2020"), (LON, 570, "prima2020"),
                            (LON, 720, None), (FRA, 825, "prima"), (FRA, 855, "dopo")):
        t = u.tz_convert(zona); m = np.abs(t.hour * 60 + t.minute - ora) <= 5
        if cond == "dal2020": m &= t.year >= 2020
        if cond == "prima2020": m &= t.year < 2020
        if cond in ("prima", "dopo"):
            prima = idx < pd.Timestamp("2022-07-01"); m &= prima if cond == "prima" else ~prima
        out |= np.asarray(m)
    return out


def in_utc(ny_naive: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return ny_naive.tz_localize(NY).tz_convert(UTC).tz_localize(None)


def giorno_di(idx: pd.DatetimeIndex):
    s = idx.tz_localize(UTC).tz_convert(NY).tz_localize(None) + 7 * H
    return s, s.normalize()


def candele(m: pd.DataFrame, n: int) -> pd.DataFrame:
    s, g = giorno_di(m.index)
    c = m.groupby([g, s.hour // n]).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), minuti=("c", "size"))
    c.index.names = ["giorno", "posto"]; c = c.reset_index()
    c["media"] = c.c.rolling(20).mean(); sd = c.c.rolling(20).std(ddof=0)
    c["alta"] = c.media + 2 * sd; c["bassa"] = c.media - 2 * sd
    pc = c.c.shift()
    tr = np.maximum(c.h - c.l, np.maximum((c.h - pc).abs(), (c.l - pc).abs()))
    c["atr"] = tr.rolling(20).mean()
    return c


def senza_tendenza(coppia: str) -> pd.Series:
    g = dati.giorni(coppia); pc = g.c.shift()
    tr = np.maximum(g.h - g.l, np.maximum((g.h - pc).abs(), (g.l - pc).abs()))
    media, atr = g.c.rolling(20).mean(), tr.rolling(20).mean()
    return (media - media.shift(5)).abs() < 0.5 * atr


def segnali(c: pd.DataFrame, n: int, piatto: pd.Series):
    """Candele con segnale (lato +1 compra, -1 vende), il primo per giorno; e il numero di candele sottili nella finestra."""
    fine_h = (c.posto + 1) * n
    finestra = (fine_h >= 10) & (fine_h <= 19) & (c.giorno.dt.dayofweek < 5)
    piena = c.minuti >= 30 * n
    prima = piena.shift(fill_value=False) & (c.giorno.shift() == c.giorno) & (c.posto.shift() == c.posto - 1)
    i = np.searchsorted(piatto.index.values, c.giorno.values, side="left") - 1          # ultimo giorno chiuso PRIMA di quello del segnale
    fermo = np.where(i >= 0, piatto.to_numpy()[np.clip(i, 0, None)], False).astype(bool)
    base = finestra & piena & prima & fermo
    vendi = base & (c.c.shift() > c.alta.shift()) & (c.c < c.alta) & (c.c > c.media)
    compra = base & (c.c.shift() < c.bassa.shift()) & (c.c > c.bassa) & (c.c < c.media)
    s = c[vendi | compra].copy(); s["lato"] = np.where(compra[vendi | compra], 1, -1)
    s["alto2"] = np.maximum(c.h, c.h.shift())[s.index]; s["basso2"] = np.minimum(c.l, c.l.shift())[s.index]
    s["tutti"] = True
    s = s.drop_duplicates("giorno")
    s["fine"] = in_utc(pd.DatetimeIndex(s.giorno - 7 * H + pd.to_timedelta((s.posto + 1) * n, unit="h")))
    return s, int((finestra & ~piena).sum()), int((vendi | compra).sum())


class Coppia:
    def __init__(self, nome: str):
        self.nome = nome; m = dati.minuti(nome); self.m = m; self.t = m.index
        self.o, self.h, self.l, self.c = (m[k].to_numpy(float) for k in "ohlc")
        self.d = spese.differenza(nome, m.index); self.k = np.where(notizie(m.index), 3.0, 1.0)
        self.sc = spese.scarto(nome); self.piatto = senza_tendenza(nome)

    def operazioni(self, n: int, doppia: float = 1.0):
        s, sottili, grezzi = segnali(candele(self.m, n), n, self.piatto)
        t = self.t; d = self.d * self.k * doppia; sc = self.sc * self.k
        conta = {"giorni_con_segnale": len(s), "candele_sottili": sottili, "segnali_grezzi": grezzi, "senza_prezzo": 0, "distanza": 0, "aperte_oltre": 0}
        fine_g = in_utc(pd.DatetimeIndex(s.giorno) + 16 * H)
        ops, cammini = [], []
        for x, t16 in zip(s.itertuples(), fine_g):
            i = t.searchsorted(x.fine)
            if i >= len(t) or t[i] - x.fine > pd.Timedelta(minutes=5): conta["senza_prezzo"] += 1; continue
            lato = int(x.lato); M = x.media
            P = self.o[i] * (1 + d[i]) * (1 + sc[i]) if lato > 0 else self.o[i] * (1 - sc[i])
            if lato * (M - P) / P < 3 * (d[i] + 2 * sc[i]): conta["distanza"] += 1; continue
            L = x.basso2 - 0.25 * x.atr if lato > 0 else x.alto2 + 0.25 * x.atr
            j = t.searchsorted(t16)
            w = slice(i, max(j, i + 1))
            if lato > 0:
                ap, peggio = self.o[w], self.l[w]
                stop = peggio <= L; ob = self.h[w] >= M * (1 + sc[w])
            else:
                q = 1 + d[w]; ap, peggio = self.o[w] * q, self.h[w] * q
                stop = peggio >= L; ob = self.l[w] * q <= M * (1 - sc[w])
            ob[0] = False
            hit = np.flatnonzero(stop | ob)
            if len(hit):
                z = int(hit[0]); k = i + z
                if stop[z]:
                    come = "protezione"; oltre = lato * (ap[z] - L) <= 0; raw = ap[z] if oltre else L
                    if z == 0 and oltre: conta["aperte_oltre"] += 1
                    X = raw * (1 - lato * sc[k])
                else:
                    come = "obiettivo"; raw = X = M
            else:
                come = "fine"
                if j < len(t): k = j; raw = self.o[k] * (1 if lato > 0 else 1 + d[k])
                else: k = len(t) - 1; raw = self.c[k] * (1 if lato > 0 else 1 + d[k])
                X = raw * (1 - lato * sc[k])
            netto = lato * (X / P - 1)
            raw_v = raw if lato > 0 else raw / (1 + d[k])
            lordo = lato * (raw_v / self.o[i] - 1)
            P0 = self.o[i] * (1 + d[i]) if lato > 0 else self.o[i]
            netto0 = lato * (raw / P0 - 1)
            D = x.giorno; s_u, g_u = giorno_di(t[k:k + 1]); G = g_u[0]
            pezzi, notte_tot, notte_alta = [], 0.0, 0.0
            if G > D:                                                     # la posizione passa le 17:00 di New York
                gg = pd.bdate_range(D, G - pd.Timedelta(days=1)); gia = 0.0
                for gi in gg:
                    z = t.searchsorted(in_utc(pd.DatetimeIndex([gi + 17 * H]))[0]) - 1
                    val = lato * (self.c[z] * (1 if lato > 0 else 1 + d[z]) / P - 1)
                    nt = float(spese.notte(self.nome, [gi], lato)[0]); notte_tot += nt
                    if lato > 0 and self.nome.endswith("TRY"):           # venduta la lira: interesse più alto di 20 punti
                        notte_alta += -0.20 / 360 * (3 if gi.dayofweek == (3 if self.nome in spese.GIOVEDI else 2) else 1)
                    pezzi.append((gi, val - gia + nt)); gia = val
                pezzi.append((G, netto - gia))
            else:
                pezzi.append((D, netto))
            netto_tot = netto + notte_tot
            # cammino dentro il giorno: il prezzo peggiore di ogni minuto, poi il risultato chiuso
            z = max(min(k, j - 1), i) - i + 1
            v = lato * (peggio[:z] / P - 1)
            if G == D: v = np.append(v[:k - i], netto); tm = t[i:i + len(v)]
            else: tm = t[i:i + len(v)]
            cammini.append((np.asarray(tm.values, "datetime64[m]").astype(np.int64), v.astype(np.float32)))
            ops.append({"coppia": self.nome, "lato": lato, "giorno": D, "segnale": x.fine, "entrata": t[i], "uscita": t[k], "come": come,
                        "lordo": lordo, "differenza": lordo - netto0, "scarto": netto0 - netto, "notte": notte_tot, "notte_lira_alta": notte_alta,
                        "netto": netto_tot, "notizia_entrata": bool(self.k[i] > 1), "pezzi": pezzi})
        return ops, cammini, conta
