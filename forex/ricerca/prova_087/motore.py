"""Il conto della prova 87: posizioni decise alle 8:05 di Londra, tutte le spese di forex/README.md, un numero per giorno di scambio (17:00 di New York).

conto(voluto, leva, soglia) con `voluto` = tabella giorno -> quote del conto volute per coppia (segno = lato, somma dei valori assoluti tagliata a `leva`).
* Ordini a mercato al primo prezzo fra le 8:05 e le 8:09 di Londra; senza prezzo quel giorno non si compra di più: chi deve ridurre esce al primo prezzo dopo.
* Chi compra paga la differenza intera (i prezzi sono di vendita), chi vende no; tutti pagano lo scarto. Differenza e scarto per 3 nelle ore e riunioni elencate nel README.
* Interessi: `spese.notte` su ogni posizione aperta alle 17:00 di New York. Guadagno convertito in dollari al cambio del momento in cui si conta.
* Le posizioni aperte si valutano ogni giorno alle 17:00 di New York."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_087 import prezzi


def istante(giorni, ora: int = 8, minuto: int = 5) -> pd.DatetimeIndex:
    g = pd.DatetimeIndex(giorni) + pd.Timedelta(hours=ora, minutes=minuto); return g.tz_localize("Europe/London").tz_convert("UTC")


@lru_cache(None)
def _riunioni_vicine(ora: int) -> set:
    """Giorni in cui a quell'ora di Londra, entro 5 minuti, cade una riunione di banca centrale."""
    fusi = {"FED": "America/New_York", "BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney", "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}; out = set()
    for x in ar.riunioni().itertuples():
        t = pd.Timestamp(f"{x.data} {x.ora_locale}").tz_localize(fusi[x.banca]).tz_convert("Europe/London")
        if abs(t.hour * 60 + t.minute - (ora * 60 + 5)) <= 5: out.add(t.tz_localize(None).normalize())
    return out


def forti(giorni, ora: int = 8) -> np.ndarray:
    """Vero dove la spesa va per 3: dati e riunioni entro 5 minuti dalle ore:05 di Londra."""
    u = istante(giorni, ora); k = np.zeros(len(u), bool)
    for fuso, ore in (("America/New_York", ((8, 30), (10, 0), (14, 0))), ("Europe/London", ((12, 0),))):
        l = u.tz_convert(fuso); m = np.asarray(l.hour * 60 + l.minute)
        for h, q in ore: k |= np.abs(m - (h * 60 + q)) <= 5
    l = u.tz_convert("Europe/London"); m = np.asarray(l.hour * 60 + l.minute); k |= np.where(np.asarray(l.year) >= 2020, np.abs(m - 420) <= 5, np.abs(m - 570) <= 5)
    l = u.tz_convert("Europe/Berlin"); m = np.asarray(l.hour * 60 + l.minute); k |= np.where(np.asarray(l) >= pd.Timestamp("2022-07-01", tz="Europe/Berlin"), np.abs(m - 855) <= 5, np.abs(m - 825) <= 5)
    return k | np.isin(pd.DatetimeIndex(giorni), pd.DatetimeIndex(sorted(_riunioni_vicine(ora))))


@lru_cache(None)
def _coppia(c: str, ora: int) -> tuple:
    """(prezzo all'ora, primo prezzo dopo, chiusura) sui giorni di calendario()."""
    g = ar.calendario(); o = prezzi.ore(c); p = o[ora].reindex(g); dopo = o["dopo8"].reindex(g) if ora == 8 else p
    return p.to_numpy(), p.fillna(dopo).to_numpy(), prezzi.chiusure(c).reindex(g).to_numpy()


@lru_cache(None)
def _dollaro_ora(v: str, ora: int) -> tuple:
    """Dollari per unità di valuta all'ora dell'ordine e alla chiusura."""
    if v == "USD": n = len(ar.calendario()); return np.ones(n), np.ones(n)
    s = 1 if v + "USD" in TUTTE else -1; p, q, c = _coppia(v + "USD" if s == 1 else "USD" + v, ora); c = pd.Series(c).ffill().bfill().to_numpy(); return np.where(np.isnan(q), np.r_[c[0], c[:-1]], q) ** s, c ** s


def conto(voluto: pd.DataFrame, leva: float = 5.0, soglia: float = 0.0, ora: int = 8, per_differenza: float = 1.0, turca: float = 0.0, senza_spese: bool = False) -> dict:
    """Restituisce serie netta, parti del guadagno per coppia, spese, operazioni. Le quote sono frazioni del conto di quel momento."""
    g = ar.calendario(); co = [c for c in voluto.columns]; W = voluto.reindex(g); n, m = len(g), len(co)
    P, Q, C, DQo, DQc, DB, diff, nc, nv = (np.zeros((n, m)) for _ in range(9)); f3 = forti(g, ora); sc = np.array([spese.scarto(c) for c in co]); u = istante(g, ora)
    for j, c in enumerate(co):
        P[:, j], Q[:, j], C[:, j] = _coppia(c, ora); DQo[:, j], DQc[:, j] = _dollaro_ora(c[3:], ora); C[:, j] = pd.Series(C[:, j]).ffill().bfill().to_numpy()
        diff[:, j] = spese.differenza(c, u, f3) + (per_differenza - 1) * (spese.differenza(c, u, f3) - spese.RICARICO); tr = turca if "TRY" in c else 0.0
        nc[:, j] = spese.notte(c, g, 1) - (tr / 360 if c[3:] == "TRY" else 0); nv[:, j] = spese.notte(c, g, -1)
    w = W.to_numpy(float); q = np.zeros(m); entrata = np.zeros(m); E = 1.0; serie, lordo, sp, inte_p, inte_i = np.zeros(n), np.zeros((n, m)), np.zeros((n, m)), np.zeros((n, m)), np.zeros((n, m)); aperto = np.full(m, np.nan); op = []; maxl = maxa = 0.0
    prima = C[0].copy()          # prezzo a cui le posizioni sono valutate
    for t in range(n):
        E0 = E; tot = 0.0
        # q = unità di prima valuta per unità di conto iniziale; valore in dollari = q * prezzo * dollari della seconda
        pq = np.where(np.isnan(Q[t]), prima, Q[t]); g1 = q * (pq - prima) * DQo[t]; lordo[t] += g1; tot += g1.sum()
        if not np.isnan(w[t]).all():
            vw = np.nan_to_num(w[t]); s = np.abs(vw).sum(); vw = vw * 0.999 * leva / s if s > 0.999 * leva else vw
            unit = pq * DQo[t]; nuovo = vw * (E + tot) / unit; ora_val = q * unit / (E + tot)
            cambia = (np.abs(vw - ora_val) > soglia) | ((vw == 0) & (q != 0)) | (np.sign(vw) * np.sign(q) < 0)
            if np.abs(np.where(cambia, vw, ora_val)).sum() > leva and (np.abs(np.where(cambia, vw, ora_val)) > np.abs(ora_val)).any(): cambia = np.ones(m, bool)      # mai sopra la leva quando si apre: si portano tutte al voluto
            riduce = (np.abs(nuovo) < np.abs(q)) & (np.sign(nuovo) * np.sign(q) >= 0); manca = np.isnan(P[t])
            obiettivo = np.where(cambia, nuovo, q); obiettivo = np.where(manca & ~riduce & cambia, np.where(np.sign(nuovo) * np.sign(q) < 0, 0.0, q), obiettivo); obiettivo = np.where(np.isnan(Q[t]), q, obiettivo)
            d = obiettivo - q; val = np.abs(d) * unit; s3 = np.where(f3[t], 3.0, 1.0); costo = np.where(d > 0, val * diff[t], 0) + val * sc * s3
            if senza_spese: costo = costo * 0
            sp[t] += costo; tot -= costo.sum(); prima_q, q = q, obiettivo
            val_ap = np.abs(q * unit).sum() / (E + tot); maxl = max(maxl, val_ap)
            if (np.abs(obiettivo) > np.abs(prima_q)).any(): maxa = max(maxa, val_ap)
            for j in np.nonzero(d)[0]: op.append((g[t], co[j], float(d[j] * unit[j] / (E + tot)), float(q[j] * unit[j] / (E + tot)), float(costo[j] / (E + tot))))
        g2 = q * (C[t] - pq) * DQc[t] + 0.0; lordo[t] += g2; tot += g2.sum(); prima = C[t]
        val = np.abs(q * C[t] * DQc[t]); nt = np.where(q > 0, nc[t], nv[t]) * val * (0 if senza_spese else 1); inte_p[t] = np.minimum(nt, 0); inte_i[t] = np.maximum(nt, 0); tot += nt.sum()
        E = E0 + tot; serie[t] = E / E0 - 1; lordo[t] /= E0; sp[t] /= E0; inte_p[t] /= E0; inte_i[t] /= E0
    F = lambda a: pd.DataFrame(a, index=g, columns=co)
    return {"serie": pd.Series(serie, index=g), "lordo": F(lordo), "spese": F(sp), "interessi_pagati": F(inte_p), "interessi_incassati": F(inte_i), "operazioni": pd.DataFrame(op, columns=["giorno", "coppia", "cambio_quota", "quota_dopo", "spesa"]), "leva_massima": maxl, "leva_massima_quando_apre": maxa}
