"""Prova 020: operazioni di ogni coppia (forex/ricerca/prova_020/REGOLE.md, letture in AMBIGUITA.md)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

NY, LON, FRA = "America/New_York", "Europe/London", "Europe/Berlin"
H = pd.Timedelta(hours=1); M = pd.Timedelta(minutes=1); G = pd.Timedelta(days=1)
VERSIONI = {"A": (0.5, "venerdi"), "B": (0.5, "lunedi"), "C": (1.0, "venerdi")}
FINE = pd.Timestamp("2024-12-31")
CAL = dati.calendario()


def notizie(utc: pd.DatetimeIndex) -> np.ndarray:
    u = utc.tz_localize("UTC"); out = np.zeros(len(u), bool)
    for zona, ore in ((NY, ["08:30", "10:00", "14:00"]), (LON, ["07:00", "09:30", "12:00"]), (FRA, ["13:45", "14:15"])):
        t = u.tz_convert(zona); m = t.hour * 60 + t.minute
        for o in ore:
            x = int(o[:2]) * 60 + int(o[3:]); vicino = np.abs(m - x) <= 5
            if o == "07:00": vicino &= t.year >= 2020
            if o == "09:30": vicino &= t.year < 2020
            if o == "13:45": vicino &= t.tz_localize(None) < pd.Timestamp("2022-07-01")
            if o == "14:15": vicino &= t.tz_localize(None) >= pd.Timestamp("2022-07-01")
            out |= np.asarray(vicino)
    return out


class Coppia:
    def __init__(self, c: str):
        d = dati.minuti(c)
        self.c, self.utc = c, d.index
        self.ny = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None)
        assert self.ny.is_monotonic_increasing and self.utc.max() <= FINE + G
        self.o, self.h, self.l, self.k = (d[x].to_numpy() for x in "ohlc")
        self.d0 = spese.differenza(c, d.index)                       # differenza normale
        n = notizie(d.index)
        self.d = np.where(n, 3, 1) * self.d0
        self.s = np.where(n, 3, 1) * spese.scarto(c)
        mm = self.ny.hour * 60 + self.ny.minute
        self.nolimite = np.asarray((mm >= 16 * 60 + 55) & (mm < 18 * 60))
        g = dati.giorni(c)
        pc = g["c"].shift(1)
        tr = pd.concat([g["h"] - g["l"], (g["h"] - pc).abs(), (g["l"] - pc).abs()], axis=1).max(axis=1)
        self.atr = tr.rolling(20, min_periods=20).mean()
        self.cambio = dati.in_dollari(c[3:])

    def i(self, t) -> int:
        return int(self.ny.searchsorted(t))

    def primo(self, da, a):
        i = self.i(da)
        return i if i < len(self.ny) and self.ny[i] < a else None

    def ultimo(self, da, a):
        i = self.i(a) - 1
        return i if i >= 0 and self.ny[i] >= da else None

    def usd(self, giorno) -> float:
        x = self.cambio[:giorno - G]
        return float(x.iloc[-1] if len(x) else self.cambio.iloc[0])


def settimane():
    return pd.date_range("2016-01-03", "2024-12-29", freq="W-SUN")


def segnali(p: Coppia):
    """Una riga per fine settimana: salto in ampiezze medie, stato del segnale e indici dei prezzi."""
    for dom in settimane():
        ven = dom - 2 * G
        festa = (ven.month, ven.day) in ((12, 25), (1, 1))
        iv = p.ultimo(ven - G, ven - G + 16 * H) if festa else p.ultimo(ven + 15 * H, ven + 16 * H)
        idom = p.primo(dom + 18 * H, dom + 19 * H)
        a = p.atr[:ven]
        r = dict(dom=dom, manca="")
        if iv is None: r["manca"] = "venerdi"
        elif idom is None: r["manca"] = "domenica"
        elif not len(a) or np.isnan(a.iloc[-1]): r["manca"] = "ampiezza"
        if r["manca"]: yield r; continue
        V = p.k[iv]; Vm = V * (1 + p.d0[iv] / 2); Dm = p.o[idom] * (1 + p.d0[idom] / 2)
        atr = float(a.iloc[-1]); S = Dm - Vm
        r.update(V=V, atr=atr, forza=abs(S) / atr, verso=int(np.sign(S)))
        lun = dom + G
        i3 = p.ultimo(lun + 2.5 * H, lun + 3 * H); ie = p.primo(lun + 3 * H, lun + 3 * H + 31 * M)
        r["c3"] = None if i3 is None else bool(np.sign(S) * (p.k[i3] * (1 + p.d0[i3] / 2) - Vm) >= abs(S) / 3)
        r["ie"] = ie; r["i3"] = i3; r["iv"] = iv; r["idom"] = idom
        yield r


def operazione(p: Coppia, r: dict, chiusura: str, molt: float = 1.0) -> dict:
    """Un'operazione da entrata a uscita. molt = moltiplicatore della differenza (2 per il conto accanto)."""
    lato = -r["verso"]; ie = r["ie"]; lun = r["dom"] + G
    dif, sc = p.d * molt, p.s
    E = p.o[ie] * (1 + dif[ie]) * (1 + sc[ie]) if lato > 0 else p.o[ie] * (1 - sc[ie])
    L = E - lato * r["atr"]
    T = lun + (4 * G + 16 * H if chiusura == "venerdi" else 16 * H)
    i1 = p.i(T); sl = slice(ie, i1)
    ask = 1 + dif[sl]
    if lato > 0:
        stop = p.l[sl] <= L
        tgt = p.h[sl] >= r["V"] * (1 + sc[sl])
    else:
        stop = p.h[sl] * ask >= L
        tgt = (p.l[sl] * ask <= r["V"] * (1 - sc[sl])) & ~p.nolimite[sl]
    tgt[0] = False
    js = int(np.argmax(stop)) if stop.any() else 10 ** 9
    jt = int(np.argmax(tgt)) if tgt.any() else 10 ** 9
    if js <= jt and js < 10 ** 9:
        x = ie + js; modo = "protezione"
        if lato > 0: prezzo = min(L, p.o[x]) * (1 - sc[x]); grezzo = min(L, p.o[x])
        else:
            a = max(L, p.o[x] * (1 + dif[x])); prezzo = a * (1 + sc[x]); grezzo = a / (1 + dif[x])
        spread_u, slip_u = (0.0 if lato > 0 else dif[x]), sc[x]
    elif jt < 10 ** 9:
        x = ie + jt; modo = "obiettivo"; prezzo = r["V"]
        grezzo = r["V"] if lato > 0 else r["V"] / (1 + dif[x])
        spread_u, slip_u = (0.0 if lato > 0 else dif[x]), 0.0
    else:
        modo = "tempo"
        x = i1 if i1 < len(p.ny) else len(p.ny) - 1
        grezzo = p.o[x] if i1 < len(p.ny) else p.k[x]
        prezzo = grezzo * (1 - sc[x]) if lato > 0 else grezzo * (1 + dif[x]) * (1 + sc[x])
        spread_u, slip_u = (0.0 if lato > 0 else dif[x]), sc[x]
    te, tx = p.ny[ie], p.ny[x]
    notti = CAL[(CAL + 17 * H > te) & (CAL + 17 * H <= tx)] if tx - te < 40 * G else None
    assert notti is not None
    inte = spese.notte(p.c, notti, lato) if len(notti) else np.zeros(0)
    ntr = np.where(notti.dayofweek == (3 if p.c in spese.GIOVEDI else 2), 3, 1)
    extra = -0.20 / 360 * ntr if (p.c[3:] == "TRY" and lato > 0) else np.zeros(len(notti))
    ce = p.usd((te + 7 * H).normalize())
    uscita = (tx + 7 * H).normalize()
    if uscita.dayofweek >= 5: uscita = uscita + G * (7 - uscita.dayofweek)
    j = min(CAL.searchsorted(uscita), len(CAL) - 1)
    giorni, valori, valori_lira = [], [], []
    for n, gg in enumerate(notti):
        if gg >= CAL[j]: break
        m = p.i(gg + 17 * H) - 1
        P = p.k[m] if lato > 0 else p.k[m] * (1 + dif[m])
        v = lato * (P / E - 1) * p.usd(gg) / ce + inte[:n + 1].sum()
        giorni.append(gg); valori.append(v); valori_lira.append(v + extra[:n + 1].sum())
    cu = p.usd(CAL[j])
    netto = lato * (prezzo / E - 1) * cu / ce + inte.sum()
    giorni.append(CAL[j]); valori.append(netto); valori_lira.append(netto + extra.sum())
    return dict(coppia=p.c, dom=r["dom"], lato=lato, forza=r["forza"], ie=ie, x=x, modo=modo, E=E, prezzo=prezzo, livello_stop=L,
                entrata=p.utc[ie], uscita=p.utc[x], notti=int(ntr.sum()), netto=netto, netto_lira=netto + extra.sum(),
                lordo=lato * (grezzo / p.o[ie] - 1) * cu / ce, differenza=float(dif[ie] if lato > 0 else spread_u),
                scarto=float(sc[ie] + slip_u), int_pagati=float(inte[inte < 0].sum()), int_incassati=float(inte[inte > 0].sum()),
                giorni=giorni, valori=valori, valori_lira=valori_lira, cu=cu, ce=ce)


def percorso(p: Coppia, t: dict) -> pd.Series:
    """Valore dell'operazione minuto per minuto (chiusure), per la perdita peggiore dentro il giorno."""
    ie, x = t["ie"], t["x"]; lato = t["lato"]
    P = p.k[ie:x + 1] if lato > 0 else p.k[ie:x + 1] * (1 + p.d[ie:x + 1])
    v = lato * (P / t["E"] - 1) * t["cu"] / t["ce"]
    v[-1] = t["netto"]
    return pd.Series(v, index=p.ny[ie:x + 1])
