"""Prova 047: dalle candele a un minuto alle operazioni di una coppia. Le letture delle regole sono in AMBIGUITA.md della prova."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
MIN = np.timedelta64(1, "m")
CAL = dati.calendario()


def locale(idx: pd.DatetimeIndex, zona: str) -> pd.DatetimeIndex:
    return idx.tz_localize("UTC").tz_convert(zona).tz_localize(None)


@lru_cache(None)
def riunioni() -> np.ndarray:
    zone = {"BCE": "Europe/Berlin", "FED": "America/New_York", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
            "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    out = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(zone[r.banca]).tz_convert("UTC").tz_localize(None) for r in b.itertuples()]
    return np.sort(np.array(out, dtype="datetime64[m]"))


def notizie(idx: pd.DatetimeIndex) -> np.ndarray:
    ny, lo, fr = locale(idx, "America/New_York"), locale(idx, "Europe/London"), locale(idx, "Europe/Berlin")
    mn, ml, mf = (np.asarray(x.hour * 60 + x.minute) for x in (ny, lo, fr))
    dopo = lambda m, t: (m >= t) & (m <= t + 5)
    f = dopo(mn, 510) | dopo(mn, 600) | dopo(mn, 840) | dopo(ml, 720)
    f |= np.where(np.asarray(lo.year) >= 2020, dopo(ml, 420), dopo(ml, 570))
    f |= np.where(np.asarray(fr < pd.Timestamp("2022-07-01")), dopo(mf, 825), dopo(mf, 855))
    t = idx.values.astype("datetime64[m]"); r = riunioni()
    i = np.searchsorted(r, t - 5 * MIN)
    f |= (i < len(r)) & (r[np.minimum(i, len(r) - 1)] <= t + 5 * MIN)
    return f


class Coppia:
    def __init__(self, coppia: str, anni=None, doppia: float = 1.0):
        d = dati.minuti(coppia, anni)
        idx = pd.DatetimeIndex(d.index).as_unit("ns")
        self.nome, self.t = coppia, idx.values.astype("datetime64[m]")
        self.o, self.h, self.l, self.c = (d[k].to_numpy(float) for k in "ohlc")
        forti = notizie(idx)
        self.d = spese.differenza(coppia, idx, forti) * doppia
        self.s = spese.scarto(coppia) * np.where(forti, 3.0, 1.0)
        self.forti = forti
        self.g = (locale(idx, "America/New_York") + pd.Timedelta(hours=7)).normalize().values.astype("datetime64[D]")
        ng = pd.DataFrame({"g": self.g, "h": self.h, "l": self.l}).groupby("g").agg(h=("h", "max"), l=("l", "min"), n=("h", "size"))
        ng = ng[(pd.DatetimeIndex(ng.index).dayofweek < 5) & (ng["n"] >= 600)]
        self.gA = ng.index.values.astype("datetime64[D]"); self.amp = (ng["h"] - ng["l"]).to_numpy()

    def ora(self, giorno: pd.Timestamp, ore: int, minuti: int = 0) -> int:
        u = (giorno + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
        return int(np.searchsorted(self.t, np.datetime64(u, "m")))

    def giornate(self, calendario=CAL):
        """Per ogni giorno: stato della notte, H, L, A, se passa il filtro di base e quello della mediana, indici delle ore."""
        prima = []
        for g in calendario:
            a, b = self.ora(g, 0), self.ora(g, 8)
            r = {"giorno": g, "stato": "notte incompleta"}
            if b - a >= 300:
                H, L = self.h[a:b].max(), self.l[a:b].min(); W = H - L
                k = int(np.searchsorted(self.gA, np.datetime64(g, "D")))
                ultimi = prima[-20:]; prima.append(W)
                if k >= 20:
                    A = self.amp[k - 20:k].mean()
                    ok = A > 0 and 0.10 <= W / A <= 0.80
                    r = {"giorno": g, "stato": "valido" if ok else "filtro di base", "H": H, "L": L, "W": W, "A": A,
                         "stretta": len(ultimi) >= 15 and W < np.median(ultimi), "mediana_ok": len(ultimi) >= 15,
                         "i0": b, "i1": self.ora(g, 11, 55), "iX": self.ora(g, 16)}
                else:
                    r["stato"] = "ampiezza non calcolabile"
            yield r

    def _buco(self, j: int) -> bool:
        return j > 0 and (self.t[j] - self.t[j - 1]) > 5 * MIN

    def segnale(self, r: dict, versione: str):
        """(indice del minuto di entrata, lato, doppio tocco) oppure una stringa col motivo per cui non si entra."""
        U, D = r["H"] + 0.05 * r["W"], r["L"] - 0.05 * r["W"]
        i0, i1 = r["i0"], r["i1"]
        if versione != "C":
            su, giu = self.h[i0:i1] >= U, self.l[i0:i1] <= D
            tocca = np.flatnonzero(su | giu)
            if not len(tocca): return "nessuna rottura"
            j = i0 + int(tocca[0])
            if self._buco(j): return "buco all'entrata"
            if su[j - i0] and giu[j - i0]: return j, 1, True
            return j, (1 if su[j - i0] else -1), False
        for k in range(16):
            a, b = self.ora(r["giorno"], 8, 15 * k), self.ora(r["giorno"], 8, 15 * (k + 1))
            if b <= a: continue
            ch = self.c[b - 1]
            if ch > U or ch < D:
                if b >= len(self.t) or self._buco(b): return "buco all'entrata"
                return b, (1 if ch > U else -1), False
        return "nessuna rottura"

    def operazione(self, r: dict, versione: str, j: int, lato: int, doppio: bool) -> dict:
        o, h, l, d, s = self.o, self.h, self.l, self.d, self.s
        U, D = r["H"] + 0.05 * r["W"], r["L"] - 0.05 * r["W"]
        iX = min(r["iX"], len(self.t) - 1)
        mercato = versione == "C"
        livello = D if lato == 1 else U
        if lato == 1:
            grezzo_e = o[j] if mercato else max(U, o[j])
            E = grezzo_e * (1 + d[j]) * (1 + s[j]); dist = (E - D) / E
        else:
            grezzo_e = o[j] if mercato else min(D, o[j])
            E = grezzo_e * (1 - s[j]); dist = (U - E) / E
        T = E + lato * 1.5 * abs(E - livello)
        k, X, grezzo_x, motivo = None, None, None, None
        if lato == 1:
            if mercato and o[j] <= D:
                k, grezzo_x, motivo = j, o[j], "protezione"; X = grezzo_x * (1 - s[j])
            elif doppio or l[j] <= D:
                k, grezzo_x, motivo = j, D, "protezione"; X = D * (1 - s[j])
            else:
                stop = l[j + 1:iX] <= D; ob = h[j + 1:iX] >= T * (1 + s[j + 1:iX])
                q = np.flatnonzero(stop | ob)
                if len(q):
                    k = j + 1 + int(q[0])
                    if stop[q[0]]: grezzo_x, motivo = min(D, o[k]), "protezione"; X = grezzo_x * (1 - s[k])
                    else: grezzo_x, motivo, X = T, "obiettivo", T
                else:
                    k, grezzo_x, motivo = iX, o[iX], "tempo"; X = grezzo_x * (1 - s[k])
        else:
            if mercato and o[j] * (1 + d[j]) >= U:
                k, grezzo_x, motivo = j, o[j], "protezione"; X = o[j] * (1 + d[j]) * (1 + s[j])
            elif h[j] * (1 + d[j]) >= U:
                k, grezzo_x, motivo = j, U / (1 + d[j]), "protezione"; X = U * (1 + s[j])
            else:
                fin = slice(j + 1, iX)
                stop = h[fin] * (1 + d[fin]) >= U; ob = l[fin] * (1 + d[fin]) <= T * (1 - s[fin])
                q = np.flatnonzero(stop | ob)
                if len(q):
                    k = j + 1 + int(q[0])
                    if stop[q[0]]:
                        a = max(U, o[k] * (1 + d[k])); grezzo_x, motivo, X = a / (1 + d[k]), "protezione", a * (1 + s[k])
                    else: grezzo_x, motivo, X = T / (1 + d[k]), "obiettivo", T
                else:
                    k, grezzo_x, motivo = iX, o[iX], "tempo"; X = o[iX] * (1 + d[iX]) * (1 + s[iX])
        notti = pd.bdate_range(self.g[j], self.g[k], inclusive="left") if self.g[k] > self.g[j] else []
        notte = float(spese.notte(self.nome, notti, lato).sum()) if len(notti) else 0.0
        netto_prezzi = lato * (X / E - 1); lordo = lato * (grezzo_x / grezzo_e - 1)
        differenza = d[j] if lato == 1 else d[k]
        peso = min(0.0005 / dist, 0.5) if dist > 0 else 0.5
        return {"giorno": r["giorno"], "coppia": self.nome, "versione": versione, "lato": lato, "j": j, "k": k,
                "entrata": self.t[j], "uscita": self.t[k], "motivo": motivo, "doppio_tocco": doppio,
                "netto": netto_prezzi + notte, "lordo": lordo, "differenza": float(differenza), "scarto": float(lordo - netto_prezzi - differenza),
                "notte": notte, "notti": len(notti), "dist": float(dist), "peso": float(peso),
                "E": float(E), "X": float(X), "uscita_dopo": bool(self.t[k] - self.t[j] > 0), "senza_uscita": r["iX"] >= len(self.t)}

    def segni(self, op: dict):
        """Guadagno aperto, minuto per minuto, in frazione della posizione (alla chiusura di ogni minuto, prima dell'uscita)."""
        j, k, lato = op["j"], op["k"], op["lato"]
        m = self.c[j:k] if lato == 1 else self.c[j:k] * (1 + self.d[j:k])
        return self.t[j:k], (lato * (m / op["E"] - 1)).astype("float32")


def tutto(cp: Coppia, versioni=("A", "B", "C"), calendario=CAL, con_segni=()):
    """Operazioni candidate (prima del tetto), conteggi dei giorni e, per le versioni chieste, i guadagni aperti."""
    ops, conti, segni = [], [], {}
    for r in cp.giornate(calendario):
        for v in versioni:
            stato = r["stato"]
            if stato == "valido" and v != "A":
                if not r["mediana_ok"]: stato = "meno di 15 notti per la mediana"
                elif not r["stretta"]: stato = "notte non stretta"
            if stato == "valido":
                sig = cp.segnale(r, v)
                if isinstance(sig, str): stato = sig
                else:
                    op = cp.operazione(r, v, *sig); ops.append(op); stato = "operazione"
                    if v in con_segni: segni[(v, cp.nome, r["giorno"])] = cp.segni(op)
            conti.append((v, cp.nome, r["giorno"].year, stato))
    return pd.DataFrame(ops), pd.DataFrame(conti, columns=["versione", "coppia", "anno", "stato"]), segni
