"""Prova 025: dati, segnale e conto simulato sui cambi di riferimento giornalieri."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.coppie import PRINCIPALI, INCROCI

DATI = Path(__file__).parents[1] / "dati" / "p025"
GRUPPO = PRINCIPALI + INCROCI
CODICI = {"099741": "EUR", "096742": "GBP", "097741": "JPY", "092741": "CHF", "090741": "CAD", "232741": "AUD", "112741": "NZD"}
SETTE = ["EUR", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD"]
VALUTE = SETTE + ["USD"]
PAUSE = [("2013-10-01", "2013-11-05")]
CAL = pd.bdate_range("2000-01-03", "2015-12-31")
CONTO = 10_000.0
MARGINE = 0.0075
VOCI = ["cambio", "differenza", "scarto", "interessi_pagati", "interessi_incassati"]


def cambi() -> pd.DataFrame:
    """Quante unità di ogni valuta per un euro, solo nei giorni pubblicati."""
    d = pd.read_csv(DATI / "cambi.csv", index_col=0, parse_dates=True)
    assert d.index.max() <= pd.Timestamp("2015-12-31") and not d.isna().any().any()
    d["EUR"] = 1.0
    return d


def prezzi(k: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({c: k[c[3:]] / k[c[:3]] for c in GRUPPO})


def in_dollari(k: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({v: k["USD"] / k[v] for v in VALUTE})


def nette(fino=None) -> pd.DataFrame:
    d = pd.read_json(DATI / "posizioni.json", dtype={"cftc_contract_market_code": str})
    d["data"] = pd.to_datetime(d["report_date_as_yyyy_mm_dd"])
    assert d["data"].max() <= pd.Timestamp("2015-12-31")
    d = d[~((d["cftc_contract_market_code"] == "099741") & (d["data"] < "1999-01-01"))]
    if fino is not None:
        d = d[d["data"] <= fino]
    d["n"] = (d["noncomm_positions_long_all"] - d["noncomm_positions_short_all"]) / d["open_interest_all"]
    t = d.pivot(index="data", columns="cftc_contract_market_code", values="n").rename(columns=CODICI).reindex(columns=SETTE)
    t["USD"] = (-t[SETTE].mean(axis=1)).where(t[SETTE].notna().sum(axis=1) >= 5)
    return t


def posti(n: pd.DataFrame) -> pd.DataFrame:
    """Quota dei 155 rapporti precedenti della stessa valuta con n più bassa."""
    out = {v: n[v].dropna().rolling(156).apply(lambda x: (x[:-1] < x[-1]).sum() / 155, raw=True) for v in VALUTE}
    return pd.DataFrame(out).reindex(n.index)


def valore(p: pd.DataFrame) -> pd.DataFrame:
    return (p <= 0.10 + 1e-12).astype(int) - (p >= 0.90 - 1e-12).astype(int)


def martedi(k: pd.DataFrame) -> dict:
    """{martedì: primo giorno con il cambio da quel martedì}."""
    out = {}
    for g in pd.date_range("2000-01-11", "2015-12-31", freq="W-TUE"):
        i = k.index.searchsorted(g)
        if i < len(k):
            out[g] = k.index[i]
    return out


def in_pausa(g) -> bool:
    return any(pd.Timestamp(a) <= g <= pd.Timestamp(b) for a, b in PAUSE)


def rapporto_di(n: pd.DataFrame, g) -> pd.Timestamp:
    i = n.index.searchsorted(g - pd.Timedelta(days=6), side="right") - 1
    return n.index[i]


def segnali(n: pd.DataFrame, p: pd.DataFrame, martedi_: dict) -> pd.DataFrame:
    """Una riga per giorno di scambio, con il segnale di ogni valuta. I rapporti dal 2000 soltanto."""
    s, righe = valore(p), {}
    for g, giorno in martedi_.items():
        r = rapporto_di(n, g)
        vivo = r >= pd.Timestamp("2000-01-01") and not in_pausa(g)
        if not in_pausa(g):
            assert (g - r).days <= 14, (g, r)
        righe[giorno] = s.loc[r] * int(vivo)
    return pd.DataFrame(righe).T[VALUTE].astype(int)


def costi() -> tuple:
    """Per coppia, in frazione del valore scambiato, per ogni ordine: differenza e scarto."""
    g = pd.bdate_range("2016-01-01", "2024-12-31") + pd.Timedelta(hours=8)
    g = g.tz_localize("America/New_York")
    diff = np.array([2 * float(np.mean(spese.differenza(c, g))) / 2 for c in GRUPPO])
    return diff, np.array([2 * spese.scarto(c) for c in GRUPPO])


def tassi(giorni: pd.DatetimeIndex) -> pd.DataFrame:
    """Tasso di ogni notte di calendario (noto il giorno prima), in frazione l'anno."""
    g = pd.read_csv(DATI / "tassi_grezzi.csv", index_col=0, parse_dates=True)
    e = pd.read_csv(DATI / "depositi.csv", index_col=0, parse_dates=True)["OBS_VALUE"]
    tutti = pd.date_range("1998-12-01", "2015-12-31")
    g = g.reindex(tutti)
    g.loc["2008-11-01":, "EUR"] = e.reindex(tutti).ffill().loc["2008-11-01":]
    g.loc["2001-03-19":"2006-03-08", "JPY"] = 0.0
    g.loc["2013-04-04":, "JPY"] = 0.0
    g = g.ffill().shift(1) / 100
    out = g.reindex(giorni)[VALUTE]
    assert not out.isna().any().any()
    return out


class Mercato:
    def __init__(self):
        k = cambi()
        self.k = k
        self.giorni = k.index[(k.index >= "1999-12-31") & (k.index <= "2015-12-31")]
        self.p = prezzi(k).loc[self.giorni].to_numpy()
        d = in_dollari(k)
        f = pd.DataFrame({c: d[c[3:]] for c in GRUPPO}).shift(1).bfill()
        self.fx = f.loc[self.giorni].to_numpy()                              # cambio del giorno prima
        notti = pd.date_range(self.giorni[0], self.giorni[-1])
        t = tassi(notti)
        diff = np.array([(t[c[:3]] - t[c[3:]]).to_numpy() for c in GRUPPO]).T
        somma = np.vstack([np.zeros(len(GRUPPO)), np.cumsum(diff, axis=0)])
        a = notti.searchsorted(self.giorni)
        self.somma_diff = np.array([somma[a[i]] - somma[a[i - 1]] if i else somma[0] for i in range(len(a))])
        self.n_notti = np.array([(self.giorni[i] - self.giorni[i - 1]).days if i else 0 for i in range(len(a))])
        self.diff, self.scarto = costi()
        self.mart = martedi(k)


def conto(m: Mercato, sig: pd.DataFrame, margine=MARGINE, registro=None, tutto=True):
    """Simula. Torna la serie netta su CAL; con tutto=True anche voci per coppia, per valuta e operazioni."""
    n = len(GRUPPO)
    a = np.array([[sig[c[:3]], sig[c[3:]]] for c in GRUPPO])                  # coppie x 2 x settimane
    a = np.moveaxis(a, 2, 0).astype(float)
    riga = {g: i for i, g in enumerate(sig.index)}
    unita, quota, E = np.zeros(n), np.full(n, 0.5), CONTO
    netto = np.zeros(len(m.giorni))
    per_c = np.zeros((len(m.giorni), n, 5))
    per_v, operazioni, aperte, leva, saltate = dict.fromkeys(VALUTE, 0.0), [], {}, 0.0, 0
    for i in range(1, len(m.giorni)):
        g = m.giorni[i]
        p0, p1, fx = m.p[i - 1], m.p[i], m.fx[i]
        v = np.zeros((n, 5))
        v[:, 0] = unita * (p1 - p0) * fx
        lato = np.sign(unita)
        interesse = np.abs(unita) * p0 * m.fx[i - 1] * (lato * m.somma_diff[i] - margine * m.n_notti[i]) / 360 * (unita != 0)
        v[:, 3] = np.minimum(interesse, 0)
        v[:, 4] = np.maximum(interesse, 0)
        q_prima = quota.copy()
        vecchie = unita.copy()
        k = riga.get(g)
        fine = i == len(m.giorni) - 1
        if k is not None or fine:
            if fine:
                voluta, peso = np.zeros(n), np.zeros(n)
            else:
                w = a[k]
                punti = w[:, 0] - w[:, 1]
                tot = np.abs(punti).sum()
                peso = np.minimum(1.0, 3.0 * np.abs(punti) / tot) if tot else np.zeros(n)
                voluta = np.sign(punti) * peso * E / (p1 * fx)
                s = np.abs(w).sum(axis=1)
                quota = np.where(s > 0, np.abs(w[:, 0]) / np.where(s > 0, s, 1), quota)
            scambiato = np.abs(voluta - unita) * p1 * fx
            v[:, 1] = -scambiato * m.diff
            v[:, 2] = -scambiato * m.scarto
            if registro is not None:
                for j in np.nonzero(voluta - unita)[0]:
                    registro.append({"coppia": GRUPPO[j], "giorno": g, "quantita": voluta[j] - unita[j], "prezzo": p1[j], "cambio": fx[j],
                                     "differenza": -v[j, 1], "scarto": -v[j, 2]})
            unita = voluta
        per_c[i] = v / E
        netto[i] = per_c[i].sum()
        if tutto:
            tot_c = per_c[i].sum(axis=1)
            for j in np.nonzero(np.any(per_c[i] != 0, axis=1) | (unita != 0))[0]:
                c = GRUPPO[j]
                nuovo = unita[j] != 0 and np.sign(unita[j]) != np.sign(vecchie[j])
                chiuso = vecchie[j] != 0 and np.sign(unita[j]) != np.sign(vecchie[j])
                # parte di prima (cambio, interessi, costo di chiusura) e parte nuova (costo di apertura)
                parti = per_c[i, j].copy()
                if nuovo and vecchie[j] != 0:
                    tot_u = abs(vecchie[j]) + abs(unita[j])
                    apre = abs(unita[j]) / tot_u
                else:
                    apre = 1.0 if nuovo else 0.0
                resta = parti.copy()
                resta[1:3] *= 1 - apre
                if j in aperte:
                    o = aperte[j]
                    for x in range(5):
                        o[VOCI[x]] += resta[x] * E / o["_conto"]
                    if chiuso:
                        o["chiusura"] = g
                        operazioni.append(aperte.pop(j))
                if nuovo:
                    aperte[j] = {"coppia": c, "apertura": g, "chiusura": None, "lato": "compra" if unita[j] > 0 else "vende",
                                 "peso": abs(unita[j]) * p1[j] * fx[j] / E, "_conto": E, **dict.fromkeys(VOCI, 0.0)}
                    for x in (1, 2):
                        aperte[j][VOCI[x]] += parti[x] * apre
                w = q_prima[j] if vecchie[j] != 0 else quota[j]
                per_v[c[:3]] += w * tot_c[j]
                per_v[c[3:]] += (1 - w) * tot_c[j]
        E *= 1 + netto[i]
        if tutto:
            leva = max(leva, float(np.abs(unita * p1 * fx).sum() / E))
    serie = pd.Series(netto, index=m.giorni).reindex(CAL, fill_value=0.0).rename("netto")
    if not tutto:
        return serie
    per_c = pd.DataFrame(per_c.reshape(len(m.giorni), -1), index=m.giorni, columns=pd.MultiIndex.from_product([GRUPPO, VOCI]))
    return {"netto": serie, "per_coppia": per_c.reindex(CAL, fill_value=0.0), "per_valuta": per_v, "operazioni": operazioni, "leva_max": leva, "aperte": len(aperte)}
