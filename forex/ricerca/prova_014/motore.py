"""Prova 014: operazioni candidate di una coppia (regole in REGOLE.md, letture in AMBIGUITA.md)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

NY, LON, FRA = "America/New_York", "Europe/London", "Europe/Berlin"
NOTIZIE = [(NY, "08:30"), (NY, "10:00"), (NY, "14:00"), (LON, "07:00"), (LON, "09:30"), (FRA, "13:45"), (FRA, "14:15")]
VERSIONI = {"A": (6, "bordo"), "B": (6, "meta"), "C": (3, "bordo")}   # (giorni prima da battere, protezione)


def utc(giorni: pd.DatetimeIndex, ora: str, fuso: str) -> np.ndarray:
    return (giorni + pd.Timedelta(ora + ":00")).tz_localize(fuso).tz_convert("UTC").tz_localize(None).to_numpy()


def giorno_di_scambio(istanti) -> pd.DatetimeIndex:
    g = (pd.DatetimeIndex(istanti).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    return g + pd.to_timedelta(np.where(g.dayofweek == 5, 2, np.where(g.dayofweek == 6, 1, 0)), unit="D")


def vicino_a_notizia(t: np.datetime64) -> bool:
    ts = pd.Timestamp(t).tz_localize("UTC")
    for fuso, ora in NOTIZIE:
        loc = ts.tz_convert(fuso).tz_localize(None)
        if abs((loc - (loc.normalize() + pd.Timedelta(ora + ":00"))).total_seconds()) <= 300: return True
    return False


def operazioni(coppia: str, versioni=tuple(VERSIONI)) -> tuple[list, list]:
    m = dati.minuti(coppia); g = dati.giorni(coppia); s = spese.scarto(coppia)
    t = m.index.to_numpy(); o, h, l = (m[x].to_numpy() for x in "ohl")
    diff = spese.differenza(coppia, m.index); ah, ao = h * (1 + diff), o * (1 + diff)
    amp = (g["h"] - g["l"])
    oggi = pd.bdate_range("2016-01-01", "2024-12-31")
    ieri = g.index.searchsorted(oggi) - 1
    inizio, fine, esce = utc(oggi, "07:00", LON), utc(oggi, "12:00", NY), utc(oggi, "16:00", NY)
    i0, i1, ix = t.searchsorted(inizio), t.searchsorted(fine), t.searchsorted(esce)
    ops, conta = [], []
    for v in versioni:
        n, prot = VERSIONI[v]
        stretto = (amp < amp.shift(1).rolling(n).min()).to_numpy()
        c = dict(coppia=coppia, versione=v, segnali=0, ieri_magro=0, manca_prezzo=0, gia_fuori=0, non_toccato=0, riempiti=0)
        for k, d in enumerate(oggi):
            j = ieri[k]
            if j < 0 or not stretto[j]: continue
            c["segnali"] += 1; c["ieri_magro"] += int(g["minuti"].iat[j] < 1000)
            a, b = i0[k], i1[k]
            if a >= b or t[a] - inizio[k] > np.timedelta64(5, "m"): c["manca_prezzo"] += 1; continue
            H, L = g["h"].iat[j], g["l"].iat[j]; d0 = diff[a]; alto, basso = H * (1 + d0), L
            if ao[a] >= alto or o[a] <= basso: c["gia_fuori"] += 1; continue
            su, giu = np.flatnonzero(ah[a:b] >= alto), np.flatnonzero(l[a:b] <= basso)
            if not len(su) and not len(giu): c["non_toccato"] += 1; continue
            p, q = (su[0] if len(su) else 10**9), (giu[0] if len(giu) else 10**9)
            if p != q: lato = 1 if p < q else -1
            else: lato = 1 if alto - ao[a + p] <= o[a + p] - basso else -1
            e = a + min(p, q); c["riempiti"] += 1
            # entrata
            if lato == 1:
                salto = ao[e] >= alto
                px_in = (ao[e] if salto else alto) * (1 + s); grezzo_in = o[e] if salto else H
            else:
                salto = o[e] <= basso
                px_in = (o[e] if salto else basso) * (1 - s); grezzo_in = o[e] if salto else L
            # uscita: protezione o orario
            x = ix[k]; fine_tratto = min(x, len(t))
            meta = (H + L) / 2
            if lato == 1:
                stop = basso if prot == "bordo" else meta
                tocco = np.flatnonzero(l[e:fine_tratto] <= stop)
            else:
                stop = alto if prot == "bordo" else meta * (1 + d0)
                tocco = np.flatnonzero(ah[e:fine_tratto] >= stop)
            if len(tocco):
                u = e + tocco[0]; motivo = "protezione"; dopo = u > e
                if lato == 1:
                    oltre = dopo and o[u] <= stop
                    px_out = (o[u] if oltre else stop) * (1 - s)
                    grezzo_out = o[u] if oltre else stop
                else:
                    oltre = dopo and ao[u] >= stop
                    px_out = (ao[u] if oltre else stop) * (1 + s)
                    grezzo_out = o[u] if oltre else (H if prot == "bordo" else meta)
            else:
                u = min(x, len(t) - 1); motivo = "orario"; grezzo_out = o[u]
                px_out = o[u] * (1 - s) if lato == 1 else ao[u] * (1 + s)
            d_paga = d0 if lato == 1 and not salto else (diff[e] if lato == 1 else diff[u])
            nin, nout = vicino_a_notizia(t[e]), vicino_a_notizia(t[u])
            ops.append(dict(coppia=coppia, versione=v, lato=lato, entrata=t[e], uscita=t[u], motivo=motivo, salto=bool(salto),
                            px_in=px_in, px_out=px_out, grezzo_in=grezzo_in, grezzo_out=grezzo_out, differenza=d_paga,
                            notizie=(2 * diff[e] + 2 * s) * nin + (2 * diff[u] + 2 * s) * nout,
                            diff_notizie=2 * diff[e] * nin + 2 * diff[u] * nout, scarto=2 * s))
        conta.append(c)
    return ops, conta


def valuta_in_giorni(coppia: str, ops: list) -> list:
    """Aggiunge a ogni operazione i pezzi giornalieri (giorno, netto), lordo, netto e interessi, in frazione del valore della posizione."""
    g = dati.giorni(coppia); q = coppia[3:]
    cambio = dati.in_dollari(q).dropna()
    def prima(d): return float(cambio.iloc[max(cambio.index.searchsorted(d) - 1, 0)])
    if not ops: return ops
    de = giorno_di_scambio([r["entrata"] for r in ops]); du = giorno_di_scambio([r["uscita"] for r in ops])
    for r, a, b in zip(ops, de, du):
        lato = r["lato"]; ce = prima(a); meta = r["notizie"] / 2
        notti = g.index[(g.index >= a) & (g.index < b)]
        inte = spese.notte(coppia, notti, lato) if len(notti) else np.zeros(0)
        punti = [(d, float(g["c"].loc[d])) for d in notti]
        pezzi, gia = [], 0.0
        for (d, px), i in zip(punti, inte):
            val = lato * (px / r["px_in"] - 1) * prima(d) / ce
            pezzi.append([d, val - gia + float(i)]); gia = val
        cu = prima(b); tot = float(dati.guadagno(coppia, r["px_in"], r["px_out"], lato, ce, cu))
        pezzi.append([b, tot - gia])
        pezzi[0][1] -= meta; pezzi[-1][1] -= meta
        r["pezzi"] = [(d, float(x)) for d, x in pezzi]
        r["lordo"] = float(dati.guadagno(coppia, r["grezzo_in"], r["grezzo_out"], lato, ce, cu))
        r["interessi_pagati"] = float(-inte[inte < 0].sum()); r["interessi_incassati"] = float(inte[inte > 0].sum())
        r["notti"] = int(len(notti))
        r["netto"] = float(sum(x for _, x in r["pezzi"]))
    return ops
