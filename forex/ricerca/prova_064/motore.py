"""Prova 64: le operazioni di una coppia (entrata alle 19:00 di New York del giorno prima, uscita all'ora data), spese comprese.
Tutto in frazione del valore della posizione. Nessun prezzo esce da qui."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from forex.ricerca import dati, spese   # noqa: E402

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_064")
NY = "America/New_York"
BANCHE = {"BCE": "Europe/Berlin", "FED": NY, "Fed": NY, "BOE": "Europe/London", "BoE": "Europe/London", "BOJ": "Asia/Tokyo", "BoJ": "Asia/Tokyo",
          "RBA": "Australia/Sydney", "SNB": "Europe/Zurich", "BNS": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "Riksbank": "Europe/Stockholm",
          "NORGES": "Europe/Oslo", "Norges": "Europe/Oslo"}
CINQUE = pd.Timedelta(minutes=5)


def _riunioni() -> np.ndarray:
    d = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv", dtype=str).dropna(subset=["ora_locale"])
    sconosciute = set(d["banca"]) - set(BANCHE)
    assert not sconosciute, sconosciute
    t = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(BANCHE[r.banca]).tz_convert("UTC").tz_localize(None) for r in d.itertuples()]
    return np.sort(np.array(t, dtype="datetime64[ns]"))


RIUNIONI = _riunioni()


def forti(istanti) -> np.ndarray:
    """Vero entro 5 minuti (bordi compresi) da un'ora di dati del README o da una riunione di banca centrale. istanti in ora di Greenwich."""
    t = pd.DatetimeIndex(istanti).as_unit("ns")
    u = t.tz_localize("UTC")
    out = np.zeros(len(t), bool)

    def vicino(fuso, ora, minuto, dove):
        loc = u.tz_convert(fuso)
        minuti = loc.hour * 60 + loc.minute + loc.second / 60
        return (np.abs(minuti - (ora * 60 + minuto)) <= 5) & np.asarray(dove(loc))

    sempre = lambda loc: np.ones(len(loc), bool)
    for o, m in ((8, 30), (10, 0), (14, 0)):
        out |= vicino(NY, o, m, sempre)
    out |= vicino("Europe/London", 7, 0, lambda x: x.year >= 2020)
    out |= vicino("Europe/London", 9, 30, lambda x: x.year < 2020)
    out |= vicino("Europe/London", 12, 0, sempre)
    cambio = pd.Timestamp("2022-07-01")
    out |= vicino("Europe/Berlin", 13, 45, lambda x: x.tz_localize(None) < cambio)
    out |= vicino("Europe/Berlin", 14, 15, lambda x: x.tz_localize(None) >= cambio)
    j = np.searchsorted(RIUNIONI, t.values - np.timedelta64(5, "m"))
    piu_vicina = RIUNIONI[np.minimum(j, len(RIUNIONI) - 1)]
    out |= np.abs(piu_vicina - t.values) <= np.timedelta64(5, "m")
    return out


def utc(giorno: pd.Timestamp, ora: str) -> pd.Timestamp:
    return (giorno + pd.Timedelta(ora)).tz_localize(NY).tz_convert("UTC").tz_localize(None)


def giorno_di_scambio(t_utc: pd.Timestamp) -> pd.Timestamp:
    g = (t_utc.tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    while g.dayofweek > 4:
        g += pd.Timedelta(days=1)
    return g


class Coppia:
    def __init__(self, nome: str, anni=None):
        self.nome = nome
        d = dati.minuti(nome, anni)
        self.t = d.index.as_unit("ns").values
        self.o = d["o"].to_numpy(float)
        self.c = d["c"].to_numpy(float)
        self.lato = 1 if nome.endswith("USD") else -1
        self.s = spese.scarto(nome)

    def _primo(self, quando: pd.Timestamp) -> int:
        return int(np.searchsorted(self.t, np.datetime64(quando.as_unit("ns").value, "ns")))

    def _guad(self, e_eff, x_eff, e_mezzo, x_mezzo):
        """e, x effettivi (con le spese); e_mezzo, x_mezzo servono a riportare in dollari le coppie col dollaro davanti."""
        if self.nome.endswith("USD"):
            return dati.guadagno(self.nome, e_eff, x_eff, self.lato)
        return dati.guadagno(self.nome, e_eff, x_eff, self.lato, 1 / e_mezzo, 1 / np.asarray(x_mezzo))

    def operazioni(self, giorni: list, ora_uscita: str, percorso: bool = False):
        """Una riga per giorno; le righe saltate hanno netto vuoto. percorso=True: valore a ogni minuto dall'entrata (frazione della posizione)."""
        righe, strade = [], []
        s = self.s
        lungo = self.lato == 1
        for D in giorni:
            t_in, t_out = utc(D - pd.Timedelta(days=1), "19h"), utc(D, ora_uscita)
            passi = int((t_out - t_in) / pd.Timedelta(minutes=1)) + 1
            i = self._primo(t_in)
            if i >= len(self.t) or self.t[i] > np.datetime64((t_in + CINQUE).value, "ns"):
                righe.append({"giorno": D, "coppia": self.nome, "lato": self.lato})
                strade.append(np.zeros(passi))
                continue
            j = self._primo(t_out)
            if j >= len(self.t):      # i dati finiscono prima dell'ora di uscita (ultimo giorno del 2024): si esce all'ultimo prezzo che c'è
                assert D >= pd.Timestamp("2024-12-31"), (self.nome, D)
                j = len(self.t) - 1
            assert j > i, (self.nome, D)
            te, tx = pd.Timestamp(self.t[i]), pd.Timestamp(self.t[j])
            e, x = self.o[i], self.o[j]
            fe, fx = forti([te])[0], forti([tx])[0]
            d = float(spese.differenza(self.nome, [te if lungo else tx], [fe if lungo else fx])[0])
            se, sx = s * (3 if fe else 1), s * (3 if fx else 1)

            def conto(dd, a, b, prezzo_out=x):
                if lungo:
                    return self._guad(e * (1 + dd) * (1 + a), prezzo_out * (1 - b), e, prezzo_out)
                return self._guad(e * (1 - a), prezzo_out * (1 + dd) * (1 + b), e, prezzo_out)

            lordo = float(conto(0.0, 0.0, 0.0))
            con_d = float(conto(d, 0.0, 0.0))
            mercato = float(conto(d, se, sx))
            doppia = float(conto(2 * d, se, sx))
            # notti: ogni chiusura delle 17:00 di New York passata fra il giorno D e il giorno di uscita
            fuori = giorno_di_scambio(tx)
            pagata = incassata = 0.0
            if fuori > D:
                tenute = pd.bdate_range(D, fuori - pd.Timedelta(days=1))
                v = spese.notte(self.nome, tenute, self.lato)
                pagata, incassata = float(-v[v < 0].sum()), float(v[v > 0].sum())
            netto = mercato - pagata + incassata
            alle17 = netto
            if fuori > D:
                k = self._primo(utc(D, "17h")) - 1
                p = self.c[k]
                alle17 = float(self._guad(e * (1 + d) * (1 + se), p, e, p) if lungo else self._guad(e * (1 - se), p * (1 + d), e, p))
                v0 = float(spese.notte(self.nome, [D], self.lato)[0])
                alle17 += v0
            righe.append({"giorno": D, "coppia": self.nome, "lato": self.lato, "entrata_utc": te, "uscita_utc": tx, "giorno_uscita": fuori,
                          "lordo": lordo, "spesa_differenza": lordo - con_d, "spesa_scarto": con_d - mercato, "notte_pagata": pagata,
                          "notte_incassata": incassata, "netto": netto, "netto_doppia": doppia - pagata + incassata, "netto_alle17": alle17,
                          "forte_entrata": bool(fe), "forte_uscita": bool(fx)})
            if percorso:
                fine = self._primo(t_out)
                p = self.c[i:fine]
                if lungo:
                    val = self._guad(e * (1 + d) * (1 + se), p * (1 - s), e, p)
                else:
                    val = self._guad(e * (1 - se), p * (1 + d) * (1 + s), e, p)
                posto = ((self.t[i:fine] - np.datetime64(t_in.value, "ns")) / np.timedelta64(1, "m")).astype(int)
                strada = np.full(passi, np.nan)
                strada[posto] = val
                strada = pd.Series(strada).ffill().fillna(0.0).to_numpy().copy()
                strada[-1] = netto
                strade.append(strada)
        colonne = ["giorno", "coppia", "lato", "entrata_utc", "uscita_utc", "giorno_uscita", "lordo", "spesa_differenza", "spesa_scarto",
                   "notte_pagata", "notte_incassata", "netto", "netto_doppia", "netto_alle17", "forte_entrata", "forte_uscita"]
        return pd.DataFrame(righe).reindex(columns=colonne), strade


def serie(op: pd.DataFrame, quota: float, cal: pd.DatetimeIndex, colonna: str = "netto") -> pd.Series:
    """Guadagno netto del conto giorno per giorno; un giorno fuori calendario va al giorno dopo; chi passa le 17:00 è valutato quella sera."""
    x = np.zeros(len(cal))

    def metti(g, v):
        k = cal.searchsorted(g)
        assert k < len(cal), g
        x[k] += quota * v

    for r in op.dropna(subset=["netto"]).itertuples():
        tot = getattr(r, colonna)
        if r.giorno_uscita > r.giorno:
            metti(r.giorno, r.netto_alle17)
            metti(r.giorno_uscita, tot - r.netto_alle17)
        else:
            metti(r.giorno, tot)
    return pd.Series(x, index=cal, name="netto")
