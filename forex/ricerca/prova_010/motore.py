"""Prova 010: area di rumore in giornata (REGOLE.md, AMBIGUITA.md). Una coppia alla volta; ore in minuti di Greenwich dal 1970."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.vault import controlla_serie

SLOT = 26                        # controlli dalle 08:00 alle 20:30 di Londra
CARE = (("Europe/London", (7 * 60, 9 * 60 + 30)), ("America/New_York", (8 * 60 + 30, 10 * 60, 14 * 60)))


def _min(i):
    return np.asarray(i.tz_convert("UTC").tz_localize(None).values.astype("datetime64[m]").astype("int64"))


def istanti(m):
    return pd.DatetimeIndex(np.asarray(m, dtype="int64").astype("datetime64[m]"))


def prepara(coppia: str) -> dict:
    d = dati.minuti(coppia); controlla_serie(d)
    t = d.index.values.astype("datetime64[m]").astype("int64"); o = d["o"].to_numpy(float); c = d["c"].to_numpy(float)
    cal = dati.calendario(); n = len(cal)
    apre = _min((cal + pd.Timedelta(hours=7)).tz_localize("Europe/London"))
    chiude = _min((cal + pd.Timedelta(hours=16)).tz_localize("America/New_York"))
    T = apre[:, None] + 60 + 30 * np.arange(SLOT)[None, :]
    n_ctrl = (chiude - 30 - apre - 60) // 30 + 1

    def ultimo(x):               # chiusura dell'ultimo minuto iniziato fra x-5 e x-1
        i = np.searchsorted(t, x) - 1; v = (i >= 0) & (t[np.maximum(i, 0)] >= x - 5)
        return np.where(v, c[np.maximum(i, 0)], np.nan)

    i0 = np.searchsorted(t, apre); ok = (i0 < len(t)) & (t[np.minimum(i0, len(t) - 1)] <= apre + 15)
    O = np.where(ok, o[np.minimum(i0, len(t) - 1)], np.nan)
    P = ultimo(T.ravel()).reshape(n, SLOT); C = ultimo(chiude)
    ieri = np.r_[np.nan, C[:-1]]
    sigma = pd.DataFrame(np.abs(P / O[:, None] - 1)).rolling(14, min_periods=10).mean().shift(1).to_numpy()
    somma = np.r_[0.0, np.cumsum(c)]; i1 = np.searchsorted(t, T.ravel()).reshape(n, SLOT)
    quanti = i1 - i0[:, None]
    media = np.where(quanti > 0, (somma[i1] - somma[i0][:, None]) / np.maximum(quanti, 1), np.nan)
    dctrl = spese.differenza(coppia, istanti(T.ravel())).reshape(n, SLOT)
    return {"coppia": coppia, "t": t, "o": o, "c": c, "cal": cal, "T": T, "n_ctrl": n_ctrl, "chiude": chiude,
            "O": O, "ieri": ieri, "P": P, "sigma": sigma, "media": media, "dctrl": dctrl}


def segnali(p: dict, k: float, rientri: bool):
    """Operazioni (lato, minuto entrata, prezzo, minuto uscita, prezzo, per protezione) e conta dei salti."""
    t, o = p["t"], p["o"]; N = len(t); ops = []
    salti = {"giorni_senza_apertura": 0, "giorni_senza_ieri": 0, "controlli_senza_prezzo": 0, "controlli_senza_sigma": 0,
             "entrate_mancate": 0, "uscite_in_ritardo": 0, "uscite_senza_prezzo_dopo": 0}
    alta = np.fmax(p["O"], p["ieri"])[:, None] * (1 + k * p["sigma"])
    bassa = np.fmin(p["O"], p["ieri"])[:, None] * (1 - k * p["sigma"])
    libera = -1

    def esce(T):
        i = np.searchsorted(t, T)
        if i >= N:
            salti["uscite_senza_prezzo_dopo"] += 1; return int(t[-1]), float(p["c"][-1])
        if t[i] >= T + 5: salti["uscite_in_ritardo"] += 1
        return int(t[i]), float(o[i])

    for g in range(len(p["cal"])):
        if np.isnan(p["O"][g]): salti["giorni_senza_apertura"] += 1; continue
        if np.isnan(p["ieri"][g]): salti["giorni_senza_ieri"] += 1; continue
        pos, fatte = None, 0
        for j in range(int(p["n_ctrl"][g])):
            T = int(p["T"][g, j])
            if T < libera: continue
            x, a, b = p["P"][g, j], alta[g, j], bassa[g, j]
            if np.isnan(x): salti["controlli_senza_prezzo"] += 1; continue
            if np.isnan(a): salti["controlli_senza_sigma"] += 1; continue
            chiuso_ora = 0
            if pos is not None:
                m = p["media"][g, j]
                fuori = x < np.fmax(a, m) if pos[0] > 0 else x * (1 + p["dctrl"][g, j]) > np.fmin(b, m)
                if not fuori: continue
                tu, pu = esce(T); ops.append((pos[0], pos[1], pos[2], tu, pu, 1)); chiuso_ora = pos[0]; pos = None; libera = tu
                if not rientri: break
            if fatte and not rientri: break
            lato = 1 if x > a else -1 if x < b else 0
            if lato == 0 or lato == chiuso_ora: continue
            i = np.searchsorted(t, T)
            if i >= N or t[i] >= T + 5: salti["entrate_mancate"] += 1; continue
            pos = (lato, int(t[i]), float(o[i])); fatte += 1
        if pos is not None:
            tu, pu = esce(int(p["chiude"][g])); ops.append((pos[0], pos[1], pos[2], tu, pu, 0)); libera = tu
    return ops, salti


def cara(m) -> np.ndarray:
    u = istanti(m).tz_localize("UTC"); out = np.ones(len(u))
    for citta, ore in CARE:
        l = u.tz_convert(citta); mm = np.asarray(l.hour * 60 + l.minute)
        for x in ore: out[(mm >= x) & (mm < x + 5)] = 3
    return out


def giorno_di_scambio(m):
    return (istanti(m).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def cambio(coppia: str) -> pd.Series:
    """Dollari per unità della seconda valuta, quello del giorno prima."""
    return dati.in_dollari(coppia[3:]).reindex(dati.calendario()).ffill().shift(1).bfill()


def conti(coppia: str, ops: list, cambi: pd.Series) -> pd.DataFrame:
    col = ["lato", "t_in", "p_in", "t_out", "p_out", "protezione"]
    d = pd.DataFrame(ops, columns=col)
    if d.empty:
        return pd.DataFrame(columns=col + ["coppia", "giorno", "entrata", "uscita", "lordo", "interessi", "netto", "netto_doppia", "lira", "cara_in", "cara_out"])
    lato = d["lato"].to_numpy(); s = spese.scarto(coppia)
    din = spese.differenza(coppia, istanti(d.t_in)); dout = spese.differenza(coppia, istanti(d.t_out))
    min_, mout = cara(d.t_in), cara(d.t_out)
    gin, gout = giorno_di_scambio(d.t_in), giorno_di_scambio(d.t_out)
    cal = cambi.index
    k_in = np.minimum(cal.searchsorted(gin), len(cal) - 1); k_out = np.minimum(cal.searchsorted(gout), len(cal) - 1)
    rapporto = cambi.to_numpy()[k_out] / cambi.to_numpy()[k_in]
    inter, lira = np.zeros(len(d)), np.zeros(len(d))
    for i in np.nonzero(np.asarray(gout > gin))[0]:
        notti = pd.date_range(gin[i], gout[i] - pd.Timedelta(days=1))
        inter[i] = spese.notte(coppia, notti, int(lato[i])).sum()
        if coppia[3:] == "TRY" and lato[i] > 0:
            quante = (np.where(notti.dayofweek == 2, 3, 1) * (notti.dayofweek < 5)).sum()
            lira[i] = -0.20 * quante / 360

    def netto(molt):
        a, b = din * molt, dout * molt
        compra_in = d.p_in * (1 + a * min_ + s * min_); vende_in = d.p_in * (1 - s * min_ - a * (min_ - 1))
        compra_out = d.p_out * (1 + b * mout + s * mout); vende_out = d.p_out * (1 - s * mout - b * (mout - 1))
        x_in = np.where(lato > 0, compra_in, vende_in); x_out = np.where(lato > 0, vende_out, compra_out)
        return lato * (x_out / x_in - 1) * rapporto + inter

    d["coppia"] = coppia; d["giorno"] = cal[k_out]; d["entrata"] = istanti(d.t_in); d["uscita"] = istanti(d.t_out)
    d["lordo"] = lato * (d.p_out / d.p_in - 1) * rapporto; d["interessi"] = inter
    d["netto"] = netto(1); d["netto_doppia"] = netto(2); d["lira"] = lira; d["cara_in"] = min_; d["cara_out"] = mout
    return d
