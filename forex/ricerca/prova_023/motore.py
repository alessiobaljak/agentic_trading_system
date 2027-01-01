"""Prova 023: il conto simulato. Quantità di valuta tenute fra un martedì e l'altro, spese e interessi di forex/ricerca/spese.py."""
from functools import lru_cache
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import PRINCIPALI, INCROCI
from forex.ricerca.prova_023 import segnali

GRUPPO = PRINCIPALI + INCROCI
CONTO = 10_000.0
CAL = dati.calendario()


def utc(g, ora: str, fuso: str) -> pd.Timestamp:
    return pd.Timestamp(f"{pd.Timestamp(g).date()} {ora}").tz_localize(fuso).tz_convert("UTC").tz_localize(None)


CHIUSURE = pd.DatetimeIndex([utc(g, "17:00", "America/New_York") for g in CAL])


def per_tre(t: pd.Timestamp) -> int:
    u = t.tz_localize("UTC"); ny, lo, fr = (u.tz_convert(z) for z in ("America/New_York", "Europe/London", "Europe/Berlin"))
    m = lambda x: x.hour * 60 + x.minute
    ore = [(ny, 8, 30), (ny, 10, 0), (ny, 14, 0), (lo, 12, 0), (lo, 7, 0) if lo.year >= 2020 else (lo, 9, 30),
           (fr, 13, 45) if fr.tz_localize(None) <= pd.Timestamp("2022-06-30 23:59") else (fr, 14, 15)]
    return 3 if any(abs(m(x) - (h * 60 + mm)) <= 5 for x, h, mm in ore) else 1


class Coppia:
    def __init__(self, c: str):
        d = dati.minuti(c)
        self.nome, self.t = c, d.index.values
        self.o, self.c = d["o"].to_numpy(), d["c"].to_numpy()
        i = np.searchsorted(self.t, CHIUSURE.values) - 1            # ultimo minuto che comincia prima delle 17:00 di New York
        self.segno = np.where(i >= 0, self.c[np.maximum(i, 0)], np.nan)
        self.ora_segno = self.t[np.maximum(i, 0)]
        q = c[3:]
        f = pd.Series(1.0, index=CAL) if q == "USD" else dati.in_dollari(q).reindex(CAL, method="ffill")
        self.cambio = f.shift(1).bfill().to_numpy()                 # il cambio del giorno prima
        self.notte = {s: spese.notte(c, CAL, s) for s in (1, -1)}

    def primo(self, quando: pd.Timestamp, entro_minuti=None):
        """(istante, prezzo di apertura) del primo minuto da `quando`; None se manca entro il limite o se la serie è finita."""
        i = np.searchsorted(self.t, quando.to_datetime64())
        if i >= len(self.t):
            return None
        t = pd.Timestamp(self.t[i])
        if entro_minuti is not None and t > quando + pd.Timedelta(minutes=entro_minuti):
            return None
        return t, float(self.o[i])


@lru_cache(None)
def coppia(c: str) -> Coppia:
    return Coppia(c)


def giorno_di(t: pd.Timestamp) -> int:
    return int(np.searchsorted(CHIUSURE.values, t.to_datetime64(), side="right"))


def eventi(coppie: list, sig: pd.DataFrame, solo_sola: bool, fine=None) -> dict:
    """Ordini per giorno di calendario: {indice del giorno: [(coppia, istante, prezzo, lato, peso, quota prima valuta)]} e quanti mancano."""
    out, saltati = {}, []
    for g in sig.index:
        if fine is not None and g > fine:
            break
        s = sig.loc[g]
        punti = {c: int(s[c[:3]] - s[c[3:]]) for c in coppie}
        tot = sum(abs(v) for v in punti.values())
        quando, pausa = utc(g, "08:00", "Europe/London"), segnali.in_pausa(g)
        for c in coppie:
            v = punti[c]
            peso = 0.0 if v == 0 else (1.0 if solo_sola else min(1.0, 3.0 * abs(v) / tot))
            a, b = abs(int(s[c[:3]])), abs(int(s[c[3:]]))
            x = coppia(c).primo(quando, None if pausa else 5)
            if x is None:
                saltati.append((g, c, peso)); continue
            i = giorno_di(x[0])
            if i < len(CAL):
                out.setdefault(i, []).append((c, x[0], x[1], int(np.sign(v)), peso, a / (a + b) if a + b else 0.5))
    return out, saltati


VOCI = ["lordo", "differenza", "scarto", "interessi_pagati", "interessi_incassati"]


def conto(coppie: list, sig: pd.DataFrame, solo_sola=False, molt_diff=1.0, dentro=False, fine=None, registro=None):
    """Simula. Torna serie netta, voci in frazione per giorno, contributo per coppia, per valuta, operazioni, controlli."""
    ev, saltati = eventi(coppie, sig, solo_sola, fine)
    cp = {c: coppia(c) for c in coppie}
    unita, segno, quota, op = dict.fromkeys(coppie, 0.0), {}, dict.fromkeys(coppie, 0.5), {}
    netto, voci = np.zeros(len(CAL)), np.zeros((len(CAL), 5))
    per_c = {c: np.zeros((len(CAL), 5)) for c in coppie}
    per_v, operazioni = {}, []
    info = {"leva_max": 0.0, "netta_max": {}, "dentro": 0.0, "dentro_giorno": None, "segni_vecchi": 0, "saltati": saltati}
    equity = CONTO
    ultimo = len(CAL) - 1 if fine is None else min(len(CAL) - 1, int(CAL.searchsorted(fine)))

    def chiudi(c, quando):
        o = op.pop(c)
        o["chiusura"] = quando
        o["netto"] = sum(o[k] for k in VOCI)
        operazioni.append(o)

    def aggiungi(i, c, k, usd):
        per_c[c][i, k] += usd / E0
        q = quota[c]
        for val, f in ((c[:3], q), (c[3:], 1 - q)):
            per_v[val] = per_v.get(val, 0.0) + f * usd / E0
        if c in op:
            op[c][VOCI[k]] += usd / op[c]["_conto"]

    def scambio(i, c, quando, prezzo, voluta, peso, q):
        """Porta la quantità da quella tenuta a `voluta`; paga scarto su tutto e differenza su quello che si compra."""
        x, vecchia = cp[c], unita[c]
        fx, m = x.cambio[i], per_tre(quando)
        delta = voluta - vecchia
        diff = float(spese.differenza(c, [quando])[0]) * m * molt_diff if delta > 0 else 0.0
        sc = spese.scarto(c) * m
        chiude = min(abs(delta), abs(vecchia)) if vecchia and delta and np.sign(delta) != np.sign(vecchia) else 0.0
        for parte, apre in ((chiude, False), (abs(delta) - chiude, True)):
            if apre:
                if vecchia and (voluta == 0 or np.sign(voluta) != np.sign(vecchia)) and c in op:
                    chiudi(c, quando)
                if voluta:
                    quota[c] = q
                if voluta and c not in op:
                    op[c] = {"coppia": c, "apertura": quando, "lato": int(np.sign(voluta)), "peso": peso, "_conto": E0, **dict.fromkeys(VOCI, 0.0)}
            if parte:
                if delta > 0:
                    aggiungi(i, c, 1, -parte * prezzo * diff * fx)
                aggiungi(i, c, 2, -parte * prezzo * sc * fx)
        unita[c] = voluta
        if registro is not None and delta:
            registro.append({"coppia": c, "istante": quando, "lato": "compra" if delta > 0 else "vende", "prezzo": prezzo, "quantita": delta,
                             "cambio": fx, "differenza": diff, "scarto": sc, "per_tre": m})

    for i in range(ultimo + 1):
        E0 = equity
        inizio = CHIUSURE[i - 1] if i else utc(CAL[0] - pd.Timedelta(days=1), "17:00", "America/New_York")
        prima = dict(unita)
        ordini = {e[0]: e for e in ev.get(i, [])}
        tratte = {}
        for c in coppie:
            x = cp[c]
            fatto = ordini.get(c)
            if not unita[c] and (fatto is None or not fatto[4]):
                continue
            mark0 = x.segno[i - 1] if i else np.nan
            p, u0 = mark0, unita[c]
            if fatto is not None:
                _, quando, prezzo, lato, peso, q = fatto
                if u0:
                    aggiungi(i, c, 0, u0 * (prezzo - mark0) * x.cambio[i])
                voluta = lato * peso * E0 / (prezzo * x.cambio[i]) if peso else 0.0
                scambio(i, c, quando, prezzo, voluta, peso, q)
                p = prezzo
            if unita[c]:
                aggiungi(i, c, 0, unita[c] * (x.segno[i] - p) * x.cambio[i])
                if (CHIUSURE[i].to_datetime64() - x.ora_segno[i]) > np.timedelta64(1, "h"):
                    info["segni_vecchi"] += 1
                nom = abs(unita[c]) * x.segno[i] * x.cambio[i]
                lato = int(np.sign(unita[c]))
                n = x.notte[lato][i]
                if n:
                    aggiungi(i, c, 4 if n > 0 else 3, nom * n)
                    if registro is not None:
                        registro.append({"coppia": c, "istante": CHIUSURE[i], "lato": "notte", "prezzo": x.segno[i], "quantita": unita[c], "cambio": x.cambio[i], "notte": n})
            tratte[c] = (u0, fatto)
        if i == ultimo and fine is None:                                  # alla fine si chiude tutto
            for c in coppie:
                if unita[c]:
                    x = cp[c]
                    scambio(i, c, pd.Timestamp(x.ora_segno[i]), float(x.segno[i]), 0.0, 0.0, quota[c])
        voci[i] = sum(per_c[c][i] for c in coppie)
        netto[i] = voci[i].sum()
        equity = E0 * (1 + netto[i])
        aperte = {c: unita[c] for c in coppie if unita[c]}
        if aperte:
            lordo, val = 0.0, {}
            for c, u in aperte.items():
                usd = u * cp[c].segno[i] * cp[c].cambio[i]
                lordo += abs(usd)
                val[c[:3]] = val.get(c[:3], 0) + usd / equity
                val[c[3:]] = val.get(c[3:], 0) - usd / equity
            info["leva_max"] = max(info["leva_max"], lordo / equity)
            for k, v in val.items():
                info["netta_max"][k] = max(info["netta_max"].get(k, 0), abs(v))
        if dentro and tratte:
            peggio = _dentro(cp, tratte, unita, i, inizio, E0, per_c)
            peggio = min(peggio, netto[i])
            if peggio < info["dentro"]:
                info["dentro"], info["dentro_giorno"] = peggio, CAL[i]
    for c in list(op):
        chiudi(c, CHIUSURE[ultimo])
    return {"netto": pd.Series(netto, index=CAL, name="netto"), "voci": pd.DataFrame(voci, index=CAL, columns=VOCI),
            "per_coppia": per_c, "per_valuta": per_v, "operazioni": operazioni, **info}


def _dentro(cp, tratte, unita, i, inizio, E0, per_c) -> float:
    """Il punto più basso del conto dentro il giorno, minuto per minuto (chiusure dei minuti), rispetto alle 17:00 di prima."""
    serie = []
    for c, (u0, fatto) in tratte.items():
        x = cp[c]
        a, b = np.searchsorted(x.t, [inizio.to_datetime64(), CHIUSURE[i].to_datetime64()])
        if a == b:
            continue
        t, p = x.t[a:b], x.c[a:b]
        mark0 = x.segno[i - 1] if i else p[0]
        fx = x.cambio[i]
        y = u0 * (p - mark0) * fx if u0 else np.zeros(len(p))
        if fatto is not None:
            quando, prezzo, u1 = fatto[1], fatto[2], unita[c]
            dopo = t >= quando.to_datetime64()
            costo = (per_c[c][i, 1] + per_c[c][i, 2]) * E0
            base = u0 * (prezzo - mark0) * fx if u0 else 0.0
            y = np.where(dopo, base + u1 * (p - prezzo) * fx + costo, y)
        serie.append(pd.Series(y, index=t))
    if not serie:
        return 0.0
    tutto = pd.concat(serie, axis=1).sort_index().ffill().fillna(0.0)
    return float(tutto.sum(axis=1).min() / E0)
