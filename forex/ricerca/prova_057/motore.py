"""Prova 057: le operazioni possibili di ogni coppia (senza i limiti del gruppo). Regole in REGOLE.md, letture in AMBIGUITA.md."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path(__file__).parent
LON, NY = "Europe/London", "America/New_York"
MIN = 60_000_000_000
GIORNI = pd.bdate_range("2016-01-01", "2024-12-31")
ZONE = {"BCE": "Europe/Berlin", "BOE": LON, "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


def ns(serie_utc) -> np.ndarray:
    return pd.DatetimeIndex(serie_utc).tz_convert("UTC").tz_localize(None).values.astype("datetime64[ns]").astype(np.int64)


def locale(giorni, ora, minuto, zona) -> np.ndarray:
    return ns((pd.DatetimeIndex(giorni) + pd.Timedelta(hours=ora, minutes=minuto)).tz_localize(zona))


def finestre_forti() -> np.ndarray:
    """Inizi (ns, ora di Greenwich) delle finestre di 5 minuti con la spesa per 3."""
    g = pd.date_range("2016-01-01", "2024-12-31")
    pezzi = [locale(g, 8, 30, NY), locale(g, 10, 0, NY), locale(g, 14, 0, NY), locale(g, 12, 0, LON),
             locale(g[g < "2022-07-01"], 13, 45, "Europe/Berlin"), locale(g[g >= "2022-07-01"], 14, 15, "Europe/Berlin"),
             locale(g[g < "2020-01-01"], 9, 30, LON), locale(g[g >= "2020-01-01"], 7, 0, LON)]
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    for r in b.itertuples():
        pezzi.append(ns(pd.DatetimeIndex([f"{r.data} {r.ora_locale}"]).tz_localize(ZONE[r.banca])))
    return np.unique(np.concatenate(pezzi))


def in_finestra(t: np.ndarray, inizi: np.ndarray) -> np.ndarray:
    i = np.searchsorted(inizi, t, side="right") - 1
    return (i >= 0) & (t - inizi[np.maximum(i, 0)] < 5 * MIN)


class Coppia:
    def __init__(self, nome: str, inizi: np.ndarray):
        d = dati.minuti(nome)
        self.nome = nome
        self.t = d.index.values.astype("datetime64[ns]").astype(np.int64)
        self.o, self.h, self.l, self.c = (d[k].to_numpy(float) for k in "ohlc")
        forti = in_finestra(self.t, inizi)
        self.diff = spese.differenza(nome, d.index, forti)
        self.sc = spese.scarto(nome) * np.where(forti, 3.0, 1.0)
        g = GIORNI
        self.inizio = np.searchsorted(self.t, locale(g - pd.Timedelta(days=1), 17, 0, NY))
        self.t8 = locale(g, 8, 0, LON)
        self.t16 = locale(g, 16, 0, LON)
        self.t17 = locale(g, 17, 0, NY)
        self.i8 = np.searchsorted(self.t, self.t8)
        self.i16 = np.searchsorted(self.t, self.t16)
        n = self.i8 - self.inizio
        self.valido = n >= 60
        self.H = np.full(len(g), np.nan)
        self.B = np.full(len(g), np.nan)
        for k in np.nonzero(self.valido)[0]:
            self.H[k] = self.h[self.inizio[k]:self.i8[k]].max()
            self.B[k] = self.l[self.inizio[k]:self.i8[k]].min()
        self._usd = None

    def livelli(self, versione: str, spostati: bool):
        H = np.where(self.valido, self.H, 1.0)
        B = np.where(self.valido, self.B, 1.0)
        s = np.where(H >= 50, 0.5, np.where(H >= 5, 0.05, 0.005))
        passo = s * (2 if versione == "B" else 1)
        off = s / 2 if spostati else 0.0
        alto = (np.floor((H - off) / passo + 1e-6) + 1) * passo + off
        basso = (np.ceil((B - off) / passo - 1e-6) - 1) * passo + off
        return alto, basso

    def in_dollari(self) -> pd.Series:
        if self._usd is None:
            self._usd = dati.in_dollari(self.nome[3:])
        return self._usd

    def operazioni(self, versione: str, spostati: bool = False, doppia: float = 1.0) -> list:
        alto, basso = self.livelli(versione, spostati)
        t, o, h, l = self.t, self.o, self.h, self.l
        diff = self.diff * doppia
        fuori = []
        for k in np.nonzero(self.valido)[0]:
            a, z = self.i8[k], self.i16[k]
            if z <= a:
                continue
            for lato in (1, -1):
                liv = alto[k] if lato == 1 else basso[k]
                soglia = liv * (1.00002 if lato == 1 else 0.99998)
                tocco = h[a:z] >= soglia if lato == 1 else l[a:z] <= soglia
                if not tocco.any():
                    continue
                e = a + int(tocco.argmax())
                grezzo_e = max(soglia, o[e]) if lato == 1 else min(soglia, o[e])
                prezzo_e = grezzo_e * (1 + diff[e]) * (1 + self.sc[e]) if lato == 1 else grezzo_e * (1 - self.sc[e])
                fine = self.t16[k] if versione == "C" else min(t[e] + 60 * MIN, self.t16[k])
                x = int(np.searchsorted(t, fine))
                x = max(x, e + 1)
                manca = x >= len(t)
                x_prot = min(x, len(t))
                stop = liv * (1 - 0.0015 * lato)
                if lato == 1:
                    colpo = l[e:x_prot] <= stop
                else:
                    colpo = h[e:x_prot] * (1 + diff[e:x_prot]) >= stop
                protetta = bool(colpo.any())
                if protetta:
                    u = e + int(colpo.argmax())
                    if lato == 1:
                        grezzo_u = stop if u == e else min(stop, o[u])
                        prezzo_u = grezzo_u * (1 - self.sc[u])
                    else:
                        grezzo_u = stop / (1 + diff[u]) if u == e else max(stop / (1 + diff[u]), o[u])
                        prezzo_u = grezzo_u * (1 + diff[u]) * (1 + self.sc[u])
                else:
                    u = len(t) - 1 if manca else x
                    grezzo_u = self.c[u] if manca else o[u]
                    prezzo_u = grezzo_u * (1 - self.sc[u]) if lato == 1 else grezzo_u * (1 + diff[u]) * (1 + self.sc[u])
                fuori.append(self._chiudi(k, lato, e, u, protetta, grezzo_e, prezzo_e, grezzo_u, prezzo_u, diff))
        return fuori

    def _chiudi(self, k, lato, e, u, protetta, grezzo_e, prezzo_e, grezzo_u, prezzo_u, diff) -> dict:
        """Guadagni in frazione del valore della posizione, divisi per giorno di scambio."""
        t = self.t
        lordo = lato * (grezzo_u / grezzo_e - 1)
        netto = lato * (prezzo_u / prezzo_e - 1)
        k_u = k
        while k_u + 1 < len(GIORNI) and t[u] >= self.t17[k_u]:
            k_u += 1
        pezzi, inc, pag, lira = [], 0.0, 0.0, 0.0
        if k_u > k:
            usd = self.in_dollari()
            prima = usd.shift(1).reindex(GIORNI, method="ffill").ffill().bfill()
            cambio = float(prima.iloc[k_u] / prima.iloc[k])
            netto *= cambio
            lordo *= cambio
            fatto = 0.0
            for j in range(k, k_u):
                i = int(np.searchsorted(t, self.t17[j])) - 1
                segno = self.c[i] if lato == 1 else self.c[i] * (1 + diff[i])
                valore = lato * (segno / prezzo_e - 1)
                interesse = float(spese.notte(self.nome, [GIORNI[j]], lato)[0])
                inc += max(interesse, 0.0)
                pag += min(interesse, 0.0)
                extra = 0.0
                if self.nome.endswith("TRY") and lato == 1:
                    extra = 0.20 / 360 * (3 if GIORNI[j].dayofweek == (3 if self.nome == "USDTRY" else 2) else 1)
                lira += extra
                pezzi.append((j, valore - fatto + interesse - extra))
                fatto = valore
            pezzi.append((k_u, netto - fatto))
        else:
            pezzi.append((k, netto))
        totale = netto + inc + pag - lira
        return {"coppia": self.nome, "lato": lato, "k": int(k), "k_u": int(k_u), "e": int(t[e]), "u": int(t[u]), "protetta": protetta,
                "lordo": lordo, "netto": totale, "spesa": lordo - netto,
                "differenza": float(diff[e] if lato == 1 else diff[u]), "scarti": float(self.sc[e] + self.sc[u]), "interessi_incassati": inc, "interessi_pagati": pag, "lira": lira,
                "pezzi": pezzi, "ie": e, "iu": u, "prezzo_e": prezzo_e}

    def percorso(self, op: dict, doppia: float = 1.0):
        """Valore della posizione (in frazione) alla chiusura di ogni minuto fra entrata e uscita; all'uscita il risultato finale."""
        e, u, lato = op["ie"], op["iu"], op["lato"]
        c = self.c[e:u] if lato == 1 else self.c[e:u] * (1 + self.diff[e:u] * doppia)
        v = lato * (c / op["prezzo_e"] - 1)
        return np.append(self.t[e:u], self.t[u]), np.append(v, op["netto"])
