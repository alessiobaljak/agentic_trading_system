"""Prova 018: candele del mattino e operazioni possibili di una coppia (ogni giorno, i due lati, differenza normale e doppia)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

LAVORO = Path(__file__).parents[1] / "dati" / "p018"
NY, DURATE = "America/New_York", (1, 2, 4)
NOTIZIE = {NY: (510, 600, 840), "Europe/London": (420, 720), "Europe/Berlin": (855,)}
GIORNI_SEGNALE = pd.bdate_range("2016-01-01", "2024-12-31")
COLONNE = "giorno lato doppia entrata uscita stop lordo diff_a diff_b scarto interessi lira netto primo giorno_uscita".split()


def utc(giorni: pd.DatetimeIndex, ora: int, minuto: int = 0) -> np.ndarray:
    t = (giorni + pd.Timedelta(hours=ora, minutes=minuto)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
    return t.values.astype("datetime64[ns]")


def indice(d: pd.DataFrame) -> np.ndarray:
    return d.index.values.astype("datetime64[ns]")


def candele(c: str) -> pd.DataFrame:
    d = dati.minuti(c); t, o, cl = indice(d), d["o"].to_numpy(), d["c"].to_numpy()
    b = np.searchsorted(t, utc(GIORNI_SEGNALE, 5)); out = {}
    for n in DURATE:
        a = np.searchsorted(t, utc(GIORNI_SEGNALE, 5 - n)); ok = b - a >= 15 * n
        m = pd.Series(cl[b[ok] - 1] / o[a[ok]] - 1, index=GIORNI_SEGNALE[ok])
        media = m.abs().rolling(20).mean().shift(1)
        out[f"z{n}"] = (m / media.where(media > 0)).reindex(GIORNI_SEGNALE)
    return pd.DataFrame(out)


def notizie(indice_utc: pd.DatetimeIndex) -> np.ndarray:
    u = indice_utc.tz_localize("UTC"); f = np.zeros(len(u), bool)
    for fuso, orari in NOTIZIE.items():
        l = u.tz_convert(fuso); m = l.hour.to_numpy() * 60 + l.minute.to_numpy()
        for x in orari: f |= np.abs(m - x) <= 5
    return f & (u.tz_convert(NY).dayofweek.to_numpy() < 5)


def ampiezza(c: str) -> pd.Series:
    g = dati.giorni(c); p = g["c"].shift(1)
    tr = pd.concat([g["h"] - g["l"], (g["h"] - p).abs(), (g["l"] - p).abs()], axis=1).max(axis=1)
    tr[p.isna()] = np.nan
    return tr.rolling(14).mean()


def simula(c: str) -> pd.DataFrame:
    d = dati.minuti(c); t = indice(d); o, h, l, cl = (d[k].to_numpy() for k in "ohlc")
    nw = notizie(d.index); tre = np.where(nw, 3.0, 1.0); base = spese.differenza(c, d.index) * tre
    sc, atr = spese.scarto(c), ampiezza(c); q = c[3:]; fx = dati.in_dollari(q)
    g = GIORNI_SEGNALE
    i0 = np.searchsorted(t, utc(g, 5)); lim = utc(g, 5, 30); j0 = np.searchsorted(t, utc(g, 16)); k17 = np.searchsorted(t, utc(g, 17)) - 1
    ia = np.searchsorted(atr.index.values, g.values) - 1
    fi = np.searchsorted(fx.index.values, g.values) - 1
    righe = []
    for n, giorno in enumerate(g):
        i, j = i0[n], j0[n]
        if i >= len(t) or t[i] > lim[n] or j >= len(t) or ia[n] < 0: continue
        dist = atr.iat[ia[n]]
        if not np.isfinite(dist): continue
        for doppia in (1, 2):
            dif = base[i:j + 1] * doppia
            for lato in (1, -1):
                pin = o[i]; k = None
                if lato == 1:
                    liv = pin * (1 + dif[0]) - dist
                    tocco = np.flatnonzero(l[i:j] <= liv)
                    if len(tocco): k = i + tocco[0]; pout = o[k] if o[k] <= liv else liv
                else:
                    liv = pin + dist; f = 1 + dif[:j - i]
                    tocco = np.flatnonzero(h[i:j] * f >= liv)
                    if len(tocco): k = i + tocco[0]; pout = o[k] if o[k] * f[k - i] >= liv else liv / f[k - i]
                stop = k is not None
                if not stop: k, pout = j, o[j]
                din, dout = dif[0], base[k] * doppia
                uscita_ny = pd.Timestamp(t[k]).tz_localize("UTC").tz_convert(NY).tz_localize(None)
                g_uscita = (uscita_ny + pd.Timedelta(hours=7)).normalize()
                notti = pd.bdate_range(giorno, g_uscita - pd.Timedelta(days=1)) if g_uscita > giorno else pd.DatetimeIndex([])
                cin = fx.iat[max(fi[n], 0)]; cout = fx.iat[max(np.searchsorted(fx.index.values, np.datetime64(g_uscita), "right") - 1, 0)]
                lordo = float(dati.guadagno(c, pin, pout, lato, cin, cout)); val = pout / pin * cout / cin
                a = (din + dout * val) / 2; b = din if lato == 1 else dout * val
                s_in, s_out = sc * tre[i], sc * tre[k] * val
                per_notte = spese.notte(c, notti, lato) if len(notti) else np.array([])
                inte = float(per_notte.sum())
                lira = 0.0
                if q == "TRY" and lato == 1 and len(notti):
                    lira = -0.20 / 360 * float(np.sum(np.where(notti.dayofweek == (3 if c == "USDTRY" else 2), 3, 1)))
                netto = lordo - max(a, b) - s_in - s_out + inte
                primo = netto
                if g_uscita > giorno:
                    m = cl[k17[n]] if k17[n] >= i else pin
                    primo = float(dati.guadagno(c, pin, m, lato, cin, cin)) - din / 2 - s_in + (float(per_notte[0]) if len(per_notte) else 0.0)
                righe.append((giorno, lato, doppia, t[i], t[k], stop, lordo, a, b, s_in + s_out, inte, lira, netto, primo, g_uscita))
    r = pd.DataFrame(righe, columns=COLONNE); r["spesa_diff"] = r[["diff_a", "diff_b"]].max(axis=1)
    return r


def lavora(args):
    fase, c = args
    (candele if fase == "candele" else simula)(c).to_parquet(LAVORO / f"{fase}_{c}.parquet")
    return c


if __name__ == "__main__":
    from multiprocessing import Pool
    LAVORO.mkdir(parents=True, exist_ok=True)
    fase = sys.argv[1]; coppie = sys.argv[2:] or TUTTE
    with Pool(2) as p: p.map(lavora, [(fase, c) for c in coppie], chunksize=1)
    print("fatto", fase, len(coppie))
