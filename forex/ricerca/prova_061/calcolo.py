"""Prova 61: la somma delle sorprese dei dati economici. Segnale, esecuzioni, spese e conto giorno per giorno. Solo fino al 31/12/2024."""
from __future__ import annotations
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata
sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_061")
from forex.ricerca import dati, spese
from forex.ricerca.coppie import PRINCIPALI, TUTTE
import voci

QUI = "/home/user/agentic_trading_system/forex/ricerca/prova_061"
VALUTE = voci.VALUTE
GRUPPO = list(PRINCIPALI)
COPPIE28 = GRUPPO + [c for c in TUTTE if c[:3] in VALUTE and c[3:] in VALUTE and c not in GRUPPO]
NY, LON = "America/New_York", "Europe/London"
CAL = dati.calendario()
FUSI = {"BCE": "Europe/Berlin", "FED": NY, "BOE": LON, "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
        "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}


def utc(giorno, ora: str, fuso: str) -> pd.Timestamp:
    return pd.Timestamp(f"{giorno:%Y-%m-%d} {ora}").tz_localize(fuso).tz_convert("UTC").tz_localize(None)


def _riunioni() -> np.ndarray:
    d = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv", dtype=str)
    return np.sort(np.array([utc(pd.Timestamp(r.data), r.ora_locale, FUSI[r.banca]).value // 60_000_000_000 if False else
                             np.datetime64(utc(pd.Timestamp(r.data), r.ora_locale, FUSI[r.banca]), "m").astype("int64") for r in d.itertuples()]))


RIUNIONI = _riunioni()


def forti(istanti) -> np.ndarray:
    """Vero entro 5 minuti da un'ora di dati o da una riunione di banca centrale."""
    t = pd.DatetimeIndex(istanti)
    u = t.tz_localize("UTC")
    v = np.zeros(len(t), bool)
    for fuso, ore in ((NY, (("08:30", None), ("10:00", None), ("14:00", None))),
                      (LON, (("07:00", lambda x: x.year >= 2020), ("09:30", lambda x: x.year < 2020), ("12:00", None))),
                      ("Europe/Berlin", (("13:45", lambda x: x < pd.Timestamp("2022-07-01", tz="Europe/Berlin")),
                                         ("14:15", lambda x: x >= pd.Timestamp("2022-07-01", tz="Europe/Berlin"))))):
        x = u.tz_convert(fuso)
        m = np.asarray(x.hour * 60 + x.minute)
        for ora, quando in ore:
            h = int(ora[:2]) * 60 + int(ora[3:])
            c = np.abs(m - h) <= 5
            if quando is not None:
                c &= np.asarray(quando(x))
            v |= c
    m = t.values.astype("datetime64[m]").astype("int64")
    i = np.searchsorted(RIUNIONI, m)
    for j in (i - 1, i):
        ok = (j >= 0) & (j < len(RIUNIONI))
        v[ok] |= np.abs(RIUNIONI[j[ok]] - m[ok]) <= 5
    return v


# ---------- segnale ----------
LUNEDI = pd.date_range("2016-01-04", "2024-12-30", freq="7D")


def giorni_decisione() -> pd.DatetimeIndex:
    return pd.DatetimeIndex([CAL[CAL.searchsorted(x)] for x in LUNEDI])


DEC = giorni_decisione()


def punteggi(finestra: int) -> np.ndarray:
    """Matrice settimane x 8: media dei segni dal venerdì meno (finestra - 1) al venerdì compreso; meno di 3 uscite = 0."""
    u = voci.uscite()
    out = np.zeros((len(LUNEDI), 8))
    for j, v in enumerate(VALUTE):
        x = u[u.valuta == v]
        g, s = x.giorno.values, x.segno.values
        for k, lun in enumerate(LUNEDI):
            ven = lun - pd.Timedelta(days=3)
            c = (g >= np.datetime64(ven - pd.Timedelta(days=finestra - 1))) & (g <= np.datetime64(ven))
            if c.sum() >= 3:
                out[k, j] = s[c].mean()
    return np.round(out, 12)


def scelta(chiave: np.ndarray) -> np.ndarray:
    """Per settimana: +1 alle 3 più alte, -1 alle 3 più basse fra le altre; a parità resta chi c'era, poi l'ordine fisso."""
    stato = np.zeros(8, int)
    out = np.zeros((len(chiave), 8), int)
    for k, r in enumerate(chiave):
        alte = sorted(range(8), key=lambda j: (-r[j], stato[j] != 1, j))[:3]
        basse = sorted((j for j in range(8) if j not in alte), key=lambda j: (r[j], stato[j] != -1, j))[:3]
        stato = np.zeros(8, int)
        stato[alte], stato[basse] = 1, -1
        out[k] = stato
    return out


def bersagli_gruppo(s: np.ndarray) -> np.ndarray:
    """Da valute a lati delle 7 coppie col dollaro (+1 comprata la coppia)."""
    out = np.zeros((len(s), len(GRUPPO)), int)
    for i, c in enumerate(GRUPPO):
        if c[3:] == "USD":
            out[:, i] = s[:, VALUTE.index(c[:3])]
        else:
            out[:, i] = -s[:, VALUTE.index(c[3:])]
    return out


def bersagli_coppia(p: np.ndarray, coppia: str) -> tuple[np.ndarray, int]:
    a, b = p[:, VALUTE.index(coppia[:3])], p[:, VALUTE.index(coppia[3:])]
    out, lato, pari = np.zeros((len(p), 1), int), 0, 0
    for k in range(len(p)):
        if a[k] > b[k]: lato = 1
        elif a[k] < b[k]: lato = -1
        else: pari += 1
        out[k, 0] = lato
    return out, pari


# ---------- prezzi ----------
def minuti_apertura(giorni) -> np.ndarray:
    """Le 17:00 di New York di ogni giorno, in ora di Greenwich."""
    return (pd.DatetimeIndex(giorni) + pd.Timedelta(hours=17)).tz_localize(NY).tz_convert("UTC").tz_localize(None).values.astype("datetime64[ns]")


FINE_G = minuti_apertura(CAL)                                   # fine del giorno di scambio g
INIZIO_G = minuti_apertura(CAL - pd.Timedelta(days=1))


def estrai(coppia: str) -> dict:
    """I soli prezzi che servono di una coppia: esecuzioni di ogni settimana, sere, 8:00 di Londra, chiusura finale."""
    m = dati.minuti(coppia)
    t = m.index.values.astype("datetime64[ns]"); o = m.o.values; c = m.c.values
    n = len(DEC)
    v = dati.minuti(coppia, [2015]) if coppia in GRUPPO else m.iloc[:0]          # solo storia del segnale di C
    prima_2016 = (v.index.values.astype("datetime64[ns]"), v.o.values, v.c.values)
    et = np.empty(n, "datetime64[ns]"); ep = np.zeros(n); eg = np.zeros(n, int); rit = np.zeros(n)
    p8, p8p = np.zeros(n), np.zeros(n)
    for k, d in enumerate(DEC):
        g = CAL.get_loc(d)
        while True:
            alle = np.datetime64(utc(CAL[g], "08:05", LON), "ns")
            i = t.searchsorted(alle)
            if t[i] < FINE_G[g]:
                break
            g += 1
        et[k], ep[k], eg[k] = t[i], o[i], g
        rit[k] = (t[i] - np.datetime64(utc(d, "08:05", LON), "ns")) / np.timedelta64(1, "m")
        for arr, quando in ((p8, d), (p8p, d - pd.Timedelta(days=28))):
            a8 = np.datetime64(utc(quando, "08:00", LON), "ns")
            tt, oo, cc = (t, o, c) if quando.year >= 2016 else prima_2016
            j = tt.searchsorted(a8)
            if j < len(tt) and tt[j] == a8: arr[k] = oo[j]
            else: arr[k] = cc[j - 1] if j > 0 else np.nan
    j = t.searchsorted(FINE_G) - 1
    assert (j >= 0).all()
    ultimo = len(CAL) - 1
    return {"et": et, "ep": ep, "eg": eg, "rit": rit, "p8": p8, "p8p": p8p, "sera": c[j].copy(), "sera_t": t[j].copy(),
            "fin_p": c[j[ultimo]], "fin_t": t[j[ultimo]], "nl": spese.notte(coppia, CAL, 1), "nv": spese.notte(coppia, CAL, -1)}


def conversione(coppia: str, prezzi: dict, quale: str, k):
    """Dollari per unità della seconda valuta della coppia (quale = ep, sera, fin_p; k = indice o None)."""
    q = coppia[3:]
    def val(c): return prezzi[c][quale] if k is None else prezzi[c][quale][k]
    if q == "USD": return 1.0
    if coppia[:3] == "USD": return 1 / val(coppia)
    return val(q + "USD") if q + "USD" in TUTTE else 1 / val("USD" + q)


# ---------- esecuzione ----------
def gamba(coppia: str, istante, p: float, compra: bool, opz: dict) -> tuple[float, float, float]:
    """Prezzo eseguito, e quanto per unità è differenza e quanto scarto."""
    f = bool(forti([istante])[0])
    s = spese.scarto(coppia) * (3 if f else 1) * opz["scarto"]
    if compra:
        d = float(spese.differenza(coppia, [istante], [f])[0]) * opz["diff"]
        return p * (1 + d) * (1 + s), p * d, p * (1 + d) * s
    return p * (1 - s), 0.0, p * s


NETTO = {"diff": 1.0, "scarto": 1.0, "notte": 1.0}


def conto(coppie: list, bersagli: np.ndarray, peso: float, prezzi: dict, opz: dict = NETTO) -> dict:
    """Il conto (parte da 1). bersagli: settimane x coppie con -1, 0, +1. peso: quota del conto di ogni posizione aperta."""
    ng, n = len(CAL), len(coppie)
    ordini = {}
    prec = np.zeros(n, int)
    for k in range(len(DEC)):
        for i in range(n):
            if bersagli[k, i] != prec[i]:
                ordini.setdefault((int(prezzi[coppie[i]]["eg"][k]), k), []).append(i)
        prec = bersagli[k]
    per_giorno = {}
    for (g, k), l in ordini.items():
        per_giorno.setdefault(g, []).append((k, l))
    cassa = 0.0
    pos = [None] * n
    serie, contributi, equity = np.zeros(ng), np.zeros((ng, n)), np.zeros(ng)
    chiuse, leve_apertura, leve_sera = [], [], []
    realizzato = np.zeros(n)
    u_prec = np.zeros(n)
    E_prec = 1.0

    def chiudi(i, p_grezzo, istante, cv):
        nonlocal cassa
        x = pos[i]; c = coppie[i]
        pe, dif, sca = gamba(c, istante, p_grezzo, x["lato"] < 0, opz)
        q = x["unita"]
        risultato = x["lato"] * q * (pe - x["pe"]) * cv
        cassa += risultato; realizzato[i] += risultato
        x.update(uscita=pd.Timestamp(istante), p_uscita=p_grezzo, pe_uscita=pe, cv_uscita=cv,
                 lordo=x["lato"] * q * (p_grezzo - x["p"]) * cv, diff=-(x["dif"] + dif) * q * cv, scarto=-(x["sca"] + sca) * q * cv,
                 netto=risultato + x["tassi"] + x["margine"])
        chiuse.append(x); pos[i] = None

    for g in range(ng):
        finale = g == ng - 1
        for k, lista in sorted(per_giorno.get(g, [])):
            for i in lista:                                                   # prima le chiusure
                c = coppie[i]
                if pos[i] is not None and pos[i]["lato"] != bersagli[k, i]:
                    chiudi(i, prezzi[c]["ep"][k], prezzi[c]["et"][k], conversione(c, prezzi, "ep", k))
            E = 1 + cassa
            for i, x in enumerate(pos):
                if x is not None:
                    c = coppie[i]
                    E += x["lato"] * x["unita"] * (prezzi[c]["ep"][k] - x["pe"]) * conversione(c, prezzi, "ep", k)
            nuove = [i for i in lista if bersagli[k, i] != 0]
            for i in nuove:
                c = coppie[i]; p = prezzi[c]["ep"][k]; istante = prezzi[c]["et"][k]; cv = conversione(c, prezzi, "ep", k)
                lato = int(bersagli[k, i])
                pe, dif, sca = gamba(c, istante, p, lato > 0, opz)
                pos[i] = {"coppia": c, "lato": lato, "entrata": pd.Timestamp(istante), "unita": peso * E / (p * cv), "p": p, "pe": pe,
                          "dif": dif, "sca": sca, "cv": cv, "E": E, "quota": peso, "tassi": 0.0, "margine": 0.0, "notti": 0}
            if nuove:
                lordo = sum(x["unita"] * prezzi[coppie[i]]["ep"][k] * conversione(coppie[i], prezzi, "ep", k) for i, x in enumerate(pos) if x is not None)
                leve_apertura.append(lordo / E)
        u = np.zeros(n)
        esposto = 0.0
        for i, x in enumerate(pos):
            if x is None:
                continue
            c = coppie[i]
            if finale:
                chiudi(i, prezzi[c]["fin_p"], prezzi[c]["fin_t"], conversione(c, prezzi, "fin_p", None))
                continue
            m = prezzi[c]["sera"][g]; cv = conversione(c, prezzi, "sera", g)
            valore = x["unita"] * m * cv
            nl, nv = prezzi[c]["nl"][g] * opz["notte"], prezzi[c]["nv"][g] * opz["notte"]
            margine = (nl + nv) / 2
            totale = nl if x["lato"] > 0 else nv
            x["tassi"] += valore * (totale - margine); x["margine"] += valore * margine
            x["notti"] += 1
            cassa += valore * totale; realizzato[i] += valore * totale
            u[i] = x["lato"] * x["unita"] * (m - x["pe"]) * cv
            esposto += valore
        tot = realizzato + u
        E = 1 + tot.sum()
        contributi[g] = (tot - u_prec) / E_prec
        serie[g] = E / E_prec - 1
        equity[g] = E
        leve_sera.append(esposto / E)
        u_prec, E_prec = tot, E
    return {"serie": pd.Series(serie, CAL), "contributi": pd.DataFrame(contributi, CAL, coppie), "equity": equity,
            "operazioni": pd.DataFrame(chiuse), "leva_apertura": max(leve_apertura), "leva_sera": max(leve_sera)}


# ---------- versioni ----------
def prepara() -> tuple[dict, dict]:
    prezzi = {}
    for c in COPPIE28:
        prezzi[c] = estrai(c)
    p91, p28 = punteggi(91), punteggi(28)
    valore = np.ones((2, len(DEC), 8))
    for j, v in enumerate(VALUTE[:], 0):
        if v == "USD": continue
        c = v + "USD" if v + "USD" in TUTTE else "USD" + v
        for h, campo in enumerate(("p8", "p8p")):
            valore[h, :, j] = prezzi[c][campo] if c.endswith("USD") else 1 / prezzi[c][campo]
    mossa = np.log(valore[0] / valore[1])
    assert np.isfinite(mossa).all(), "manca un prezzo per il movimento"
    chiave_c = np.round(rankdata(p91, axis=1) - rankdata(np.round(mossa, 12), axis=1), 12)
    segnali = {"A": scelta(p91), "B": scelta(p28), "C": scelta(chiave_c), "punteggi91": p91}
    return prezzi, segnali
