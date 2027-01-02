"""Dalle posizioni dei segnali al conto (sezioni 3, 6, 7): tetti, soglia, ordini alle 10:30 di New York, spese, interessi, conto alle 17:00."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_085.segnali import RICERCA, VAL, calendario

NY = "America/New_York"
COPPIE14 = [c + "USD" if c + "USD" in TUTTE else "USD" + c for c in VAL]
DRITTA = np.array([p.endswith("USD") for p in COPPIE14])          # vero: comprare la valuta = comprare la coppia
START = 10000.0
RIUNIONI = None


def istanti(gg: pd.DatetimeIndex, ore: int, minuti: int) -> np.ndarray:
    t = (gg + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
    return t.values.astype("datetime64[ns]")


def forti(t: np.ndarray) -> np.ndarray:
    """Le finestre di 5 minuti con la spesa per 3 (README) e le riunioni delle banche centrali."""
    global RIUNIONI
    u = pd.DatetimeIndex(t).tz_localize("UTC")
    ny, lon, fr = u.tz_convert(NY), u.tz_convert("Europe/London"), u.tz_convert("Europe/Berlin")

    def dentro(z, ora, minuto):
        d = (z.hour * 60 + z.minute) - (ora * 60 + minuto)
        return (d >= 0) & (d < 5)

    bce_ora = np.where(fr.tz_localize(None) < pd.Timestamp("2022-07-01"), dentro(fr, 13, 45), dentro(fr, 14, 15))
    londra = dentro(lon, 12, 0) | np.where(lon.year >= 2020, dentro(lon, 7, 0), dentro(lon, 9, 30))
    v = dentro(ny, 8, 30) | dentro(ny, 10, 0) | dentro(ny, 14, 0) | londra | bce_ora
    if RIUNIONI is None:
        b = pd.read_csv(RICERCA / "banche_centrali.csv")
        fuso = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo", "RBA": "Australia/Sydney",
                "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}
        RIUNIONI = np.sort(np.array([pd.Timestamp(f"{g} {o}").tz_localize(fuso[k]).tz_convert("UTC").tz_localize(None).to_datetime64() for k, g, o in zip(b["banca"], b["data"], b["ora_locale"])]))
    j = np.searchsorted(RIUNIONI, t.astype(RIUNIONI.dtype), "right") - 1
    vicina = (j >= 0) & ((t - RIUNIONI[np.maximum(j, 0)]) < np.timedelta64(5, "m"))
    return v | vicina


class Prezzi:
    """Per una coppia: primo prezzo dalle 10:30, ultimo prima delle 10:30 e delle 17:00, spese dell'ordine."""

    def __init__(self, coppia: str, gg: pd.DatetimeIndex, anni, con_spese_da="2016-01-01"):
        m = dati.minuti(coppia, anni)
        t = m.index.values.astype("datetime64[ns]")
        o, c = m["o"].to_numpy(), m["c"].to_numpy()
        dec, sera = istanti(gg, 10, 30), istanti(gg, 17, 0)
        i = np.minimum(np.searchsorted(t, dec, "left"), len(t) - 1)
        self.tau, self.px = t[i], o[i]
        self.prima = c[np.maximum(np.searchsorted(t, dec, "left") - 1, 0)]
        self.sera = c[np.searchsorted(t, sera, "left") - 1]
        self.subito = (self.tau - dec) <= np.timedelta64(5, "m")
        self.diff, self.slip = np.zeros(len(gg)), np.zeros(len(gg))
        ok = gg >= pd.Timestamp(con_spese_da)
        f = forti(self.tau[ok])
        self.diff[ok] = spese.differenza(coppia, self.tau[ok], f)
        self.slip[ok] = spese.scarto(coppia) * np.where(f, 3.0, 1.0)
        self.notte = {lato: np.where(ok, 0.0, 0.0) for lato in (1, -1)}
        for lato in (1, -1):
            self.notte[lato][ok] = spese.notte(coppia, gg[ok], lato)
        m_ = max(spese.MARGINE.get(coppia[:3], spese.MARGINE_BASE), spese.MARGINE.get(coppia[3:], spese.MARGINE_BASE))
        gio = 3 if coppia in spese.GIOVEDI else 2
        self.margine = m_ / 360 * np.where(gg.dayofweek == gio, 3, 1)
        self.dopo_sera = self.tau >= sera
        self.prima_di_domani = np.r_[self.tau[:-1] < dec[1:], True]


class Mondo:
    """I prezzi delle 14 coppie col dollaro, messi in dollari per unità di valuta."""

    def __init__(self):
        gg = calendario()
        self.gg = gg
        p = [Prezzi(c, gg, range(2013, 2025)) for c in COPPIE14]
        st = lambda n: np.column_stack([getattr(x, n) for x in p])
        inv = lambda a: np.where(DRITTA, a, 1 / a)
        self.tau, self.subito, self.diff, self.slip = st("tau"), st("subito"), st("diff"), st("slip")
        self.dopo_sera, self.prima_di_domani = st("dopo_sera"), st("prima_di_domani")
        px = st("px")
        self.s = inv(px)
        self.s_dec = np.where(self.subito, self.s, inv(st("prima")))
        self.s_sera = inv(st("sera"))
        # comprare la valuta: coppia dritta = si compra la coppia; coppia girata = si vende la coppia
        self.compra = np.where(DRITTA, px * (1 + self.diff) * (1 + self.slip), 1 / (px * (1 - self.slip)))
        self.vendi = np.where(DRITTA, px * (1 - self.slip), 1 / (px * (1 + self.diff) * (1 + self.slip)))
        lun = np.column_stack([x.notte[1] for x in p])
        cor = np.column_stack([x.notte[-1] for x in p])
        self.n_lunga = np.where(DRITTA, lun, cor)             # valuta comprata
        self.n_corta = np.where(DRITTA, cor, lun)             # valuta venduta
        self.margine = np.column_stack([x.margine for x in p])
        self.dal = int(np.searchsorted(gg.values, np.datetime64("2016-01-01")))


def tetti(x: np.ndarray, S: np.ndarray) -> np.ndarray:
    x = np.clip(x, -1.5, 1.5)
    v = np.sqrt(np.einsum("ti,tij,tj->t", x, S, x))
    x = x * np.where(v > 0.20, 0.20 / np.maximum(v, 1e-12), 1.0)[:, None]
    g = np.abs(x).sum(1)
    return x * np.where(g > 5, 5 / np.maximum(g, 1e-12), 1.0)[:, None]


def obiettivi(P: np.ndarray, S: np.ndarray, w: np.ndarray, solo=None) -> np.ndarray:
    """w: 21 quote fisse, o una riga per giorno (giorni, 21)."""
    somma = np.einsum("ktc,k->tc", P, w) if w.ndim == 1 else np.einsum("ktc,tk->tc", P, w)
    if solo is not None:
        somma = somma * solo
    return tetti(somma, S)


def conto(m: Mondo, X: np.ndarray, diff_per=1.0, spese_si=True, arrotonda=False, registro=False, inizio=None, soglia=0.10):
    """X[giorni, 14] = obiettivi in quote del conto, per tutti i giorni dal 2013. Il conto parte il primo giorno del 2016."""
    t0 = m.dal if inizio is None else inizio
    n = len(m.gg) - t0
    q, cassa = np.zeros(14), np.zeros(14)
    valore = np.zeros(14)
    netto = np.zeros(n)
    pnl, costo, incassi, pagati = (np.zeros((n, 14)) for _ in range(4))
    q_sera, cassa_sera, leva, quote = np.zeros((n, 14)), np.zeros((n, 14)), np.zeros(n), np.zeros((n, 14))
    ordini, saltati, rimandati = [], np.zeros(n, int), np.zeros(n, int)
    ieri = START
    if diff_per != 1.0 or not spese_si:
        f = diff_per if spese_si else 0.0
        sl = m.slip if spese_si else np.zeros_like(m.slip)
        px = np.where(DRITTA, m.s, 1 / m.s)
        compra = np.where(DRITTA, px * (1 + f * m.diff) * (1 + sl), 1 / (px * (1 - sl)))
        vendi = np.where(DRITTA, px * (1 - sl), 1 / (px * (1 + f * m.diff) * (1 + sl)))
    else:
        compra, vendi = m.compra, m.vendi

    def esegui(j, t, dq, riga):
        """Cambia di dq unità la valuta j al prezzo dell'ordine deciso il giorno t; la spesa va nella riga del conto indicata."""
        prezzo = compra[t, j] if dq > 0 else vendi[t, j]
        cassa[j] -= dq * prezzo
        q[j] += dq
        if abs(q[j]) < 1e-7:
            q[j] = 0.0
        costo[riga, j] += dq * (prezzo - m.s[t, j])
        if registro:
            ordini.append((t, j, dq, prezzo, q[j] - dq, q[j]))

    dopo = []
    for k in range(n):
        t = t0 + k
        for j, dq in dopo:                          # ordini del giorno prima eseguiti dopo le 17:00: la notte è già contata
            esegui(j, t - 1, dq, k)
        s = m.s_dec[t]
        E = START + cassa.sum() + q @ s
        h = q * s / E
        x = np.where(np.abs(X[t]) < 1e-9, 0.0, X[t])
        da_fare = (np.abs(x - h) > soglia) | ((q != 0) & ((x == 0) | (x * h < 0)))
        dopo = []
        for j in np.flatnonzero(da_fare):
            nuovo = x[j] * E / s[j]
            if arrotonda:
                nuovo = np.round(nuovo / 1000) * 1000 if DRITTA[j] else np.round(nuovo * s[j] / 1000) * 1000 / s[j]
            if nuovo == q[j]:
                continue
            if not m.subito[t, j]:
                rimandati[k] += 1
                riduce = abs(nuovo) < abs(q[j]) and nuovo * q[j] >= 0
                gira = nuovo * q[j] < 0
                if gira:
                    nuovo = 0.0
                    saltati[k] += 1
                elif not riduce:
                    saltati[k] += 1
                    continue
                if not m.prima_di_domani[t, j]:
                    continue
                if m.dopo_sera[t, j]:
                    dopo.append((j, nuovo - q[j]))
                    continue
            esegui(j, t, nuovo - q[j], k)
        s = m.s_sera[t]
        tasso = np.where(q > 0, m.n_lunga[t], m.n_corta[t]) if spese_si else np.zeros(14)
        interesse = tasso * np.abs(q * s)
        cassa += interesse
        incassi[k], pagati[k] = np.maximum(interesse, 0), np.minimum(interesse, 0)
        ora = cassa + q * s
        pnl[k] = ora - valore
        valore = ora
        Es = START + ora.sum()
        netto[k] = Es / ieri - 1
        pnl[k] /= ieri
        costo[k] /= ieri
        incassi[k] /= ieri
        pagati[k] /= ieri
        ieri = Es
        q_sera[k], cassa_sera[k] = q, cassa
        quote[k] = q * s / Es
        leva[k] = np.abs(quote[k]).sum()
    indice = m.gg[t0:]
    return {"netto": pd.Series(netto, indice), "pnl": pnl, "costo": costo, "incassi": incassi, "pagati": pagati, "leva": leva, "quote": quote,
            "q": q_sera, "cassa": cassa_sera, "ordini": ordini, "saltati": pd.Series(saltati, indice), "rimandati": pd.Series(rimandati, indice), "t0": t0}
