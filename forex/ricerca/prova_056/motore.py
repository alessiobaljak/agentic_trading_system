"""Prova 056: segnale, prezzi per giorno e simulazione del conto. Le letture delle regole sono in forex/ricerca/prova_056/AMBIGUITA.md."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI

QUI = Path(__file__).parent
TENUTA = {"A": 5, "B": 1, "C": 20}
QUOTA = {"A": 0.15, "B": 0.4, "C": 0.05}
TETTO, CONTO = 4.0, 10000.0
G10 = "USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
VALUTE = G10 + "DKK PLN HUF CZK TRY ZAR MXN SGD HKD".split()
CAL = dati.calendario()
N = len(CAL)
GRUPPI = {"48": list(TUTTE), "28": PRINCIPALI + INCROCI, "20": [c for c in TUTTE if c not in PRINCIPALI + INCROCI]}
ANNI = range(2015, 2025)


def utc(giorni, ora, zona):
    """Istanti UTC senza fuso dell'ora locale `ora` (HH:MM) dei giorni dati."""
    h, m = map(int, ora.split(":"))
    t = pd.DatetimeIndex(giorni).normalize() + pd.Timedelta(hours=h, minutes=m)
    return t.tz_localize(zona).tz_convert("UTC").tz_localize(None).as_unit("ns")


def giorno_di_scambio(indice):
    return (indice.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7))


def segnali():
    """z di ogni valuta e segnale di ogni coppia, per i giorni di CAL (usa il 2015 solo come storia)."""
    g = pd.bdate_range("2015-01-01", "2024-12-31")
    g = g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]
    v = {"USD": pd.Series(0.0, index=g)}
    for c in VALUTE[1:]:
        coppia, segno = (c + "USD", 1) if c + "USD" in TUTTE else ("USD" + c, -1)
        s = dati.minuti(coppia, ANNI)["c"]
        ny = s.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
        minuto = ny.hour * 60 + ny.minute
        dentro = (minuto >= 930) & (minuto < 960)
        u = s[dentro].groupby(ny[dentro].normalize()).last()
        v[c] = segno * np.log(u.reindex(g))
        del s
    v = pd.DataFrame(v)[VALUTE]
    dv = v.diff()
    paniere = dv[G10].mean(axis=1).where(dv[G10[1:]].notna().any(axis=1))
    r = dv.sub(paniere, axis=0)
    sd = r.shift(1).rolling(60, min_periods=40).std()
    z = (r / sd).reindex(CAL)
    s = {}
    for c in TUTTE:
        a, b = z[c[:3]], z[c[3:]]
        forte = (np.maximum(a.abs(), b.abs()) >= 2) & ((a - b).abs() >= 2) & a.notna() & b.notna()
        s[c] = np.where(forte, np.sign(a - b), 0)
    completi = dv[G10].reindex(CAL).notna().sum(axis=1)
    return z, pd.DataFrame(s, index=CAL).astype(int), completi


def eventi():
    """Istanti UTC delle notizie forti (forex/README.md)."""
    g = pd.date_range("2015-12-31", "2025-01-02")
    pezzi = [utc(g, o, "America/New_York") for o in ("08:30", "10:00", "14:00")]
    pezzi += [utc(g[g.year >= 2020], "07:00", "Europe/London"), utc(g[g.year < 2020], "09:30", "Europe/London"), utc(g, "12:00", "Europe/London")]
    cambio = pd.Timestamp("2022-07-01")
    pezzi += [utc(g[g < cambio], "13:45", "Europe/Berlin"), utc(g[g >= cambio], "14:15", "Europe/Berlin")]
    zone = {"FED": "America/New_York", "BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo",
            "RBA": "Australia/Sydney", "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    for x in b.itertuples():
        pezzi.append(utc([x.data], x.ora_locale, zone[x.banca]))
    return np.sort(np.concatenate([p.asi8 for p in pezzi]))


def forti(t_ns, ev):
    k = np.searchsorted(ev, t_ns)
    prima = np.abs(t_ns - ev[np.clip(k - 1, 0, len(ev) - 1)])
    dopo = np.abs(ev[np.clip(k, 0, len(ev) - 1)] - t_ns)
    return np.minimum(prima, dopo) <= 5 * 60 * 10**9


def cambio_giorno_prima(valuta):
    if valuta == "USD":
        return np.ones(N)
    return dati.in_dollari(valuta).reindex(CAL, method="ffill").shift(1).bfill().to_numpy()


def prepara_coppia(c, ev, cambio):
    """Per ogni giorno di CAL: primo prezzo dalle 9:00 di Londra, sua ora, valido entro 5 minuti, chiusura, spese, cambio."""
    d = dati.minuti(c, range(2016, 2025))
    t = d.index.as_unit("ns").asi8
    alle9 = utc(CAL, "09:00", "Europe/London").asi8
    k = np.searchsorted(t, alle9)
    k = np.minimum(k, len(t) - 1)                      # oltre la fine (solo ultimo giorno): l'ultimo prezzo
    t_p = t[k]
    px = d["o"].to_numpy()[k].copy()
    valido = (t_p >= alle9) & (t_p - alle9 <= 4 * 60 * 10**9)
    ist = pd.to_datetime(t_p)
    f = forti(t_p, ev)
    x = np.minimum(np.searchsorted(CAL.as_unit("ns").asi8, giorno_di_scambio(ist).normalize().as_unit("ns").asi8), N - 1)
    gs = giorno_di_scambio(d.index).normalize()
    chiusura = d["c"].groupby(gs).last().reindex(CAL, method="ffill").bfill().to_numpy()
    return {"px": px, "t": t_p, "valido": valido, "x": x, "m": chiusura, "forti": f,
            "dif": spese.differenza(c, ist, f), "sc": spese.scarto(c) * np.where(f, 3.0, 1.0), "cambio": cambio,
            "notte": {1: spese.notte(c, CAL, 1), -1: spese.notte(c, CAL, -1)},
            "triple": np.where(CAL.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1)}


def prepara(coppie):
    ev = eventi()
    cambi = {v: cambio_giorno_prima(v) for v in sorted({c[3:] for c in coppie})}
    return {c: prepara_coppia(c, ev, cambi[c[3:]]) for c in coppie}


def conti(p, lato, i0, ie, x, doppia=False):
    """Risultato di un'operazione in frazione del valore all'entrata: entrata ai dati del giorno i0, uscita a quelli del giorno ie, contata nel giorno x."""
    k = 2.0 if doppia else 1.0
    p0, p1 = p["px"][i0], p["px"][ie]
    xr = p["cambio"][x] / p["cambio"][i0]
    e_dif = p0 * (1 + k * p["dif"][i0]) if lato > 0 else p0
    u_dif = p1 if lato > 0 else p1 * (1 + k * p["dif"][ie])
    e = e_dif * (1 + lato * p["sc"][i0])
    u = u_dif * (1 - lato * p["sc"][ie])
    lordo = lato * (p1 / p0 - 1) * xr
    solo_dif = lato * (u_dif / e_dif - 1) * xr
    prezzo = lato * (u / e - 1) * xr
    return {"e": e, "lordo": lordo, "differenza": lordo - solo_dif, "scarto": solo_dif - prezzo, "prezzo": prezzo}


def simula(gruppo, S, prep, H, quota, tetto, doppia=False, lira=False):
    """Conto giorno per giorno. Restituisce serie, operazioni, contributi per coppia e misure."""
    S = S[gruppo].to_numpy()
    E = CONTO
    serie = np.zeros(N)
    contrib = np.zeros((N, len(gruppo)))
    voci = {k: np.zeros((N, len(gruppo))) for k in ("differenza", "scarto", "incassati", "pagati")}
    aperte, fatte = [], []
    misure = {"saltati": 0, "segnali": 0, "spostamenti": 0, "ridotte": 0, "nuove": 0, "a_zero": 0, "leva_apertura": 0.0, "leva_massima": 0.0}
    valute = sorted({v for c in gruppo for v in (c[:3], c[3:])})
    netta = {v: 0.0 for v in valute}
    for i in range(N):
        nuove = []
        per_coppia = {o["j"]: o for o in aperte if o["x"] is None}
        if 1 <= i < N - 1:
            for j in np.flatnonzero(S[i - 1]):
                lato, p = int(S[i - 1, j]), prep[gruppo[j]]
                misure["segnali"] += 1
                if not p["valido"][i]:
                    misure["saltati"] += 1
                    continue
                o = per_coppia.get(j)
                if o is not None and o["lato"] == lato:
                    o["scad"] = min(i + H, N - 1)
                    misure["spostamenti"] += 1
                    continue
                if o is not None:
                    o["scad"], o["x"] = i, int(p["x"][i])
                nuove.append((j, lato))
        for o in aperte:
            if o["x"] is None and o["scad"] == i:
                o["x"] = int(prep[gruppo[o["j"]]]["x"][i])
        if nuove:
            occupato = 0.0
            for o in aperte:
                p = prep[gruppo[o["j"]]]
                if o["x"] is None or o["x"] > i or (o["x"] == i and not p["valido"][i]):
                    occupato += o["valore"]
            spazio = max(0.0, tetto - occupato / E)
            q = min(quota, spazio / len(nuove))
            misure["nuove"] += len(nuove)
            if q < quota - 1e-12:
                misure["ridotte"] += len(nuove)
            if q <= 1e-9:
                misure["a_zero"] += len(nuove)
            else:
                misure["leva_apertura"] = max(misure["leva_apertura"], occupato / E + q * len(nuove))
                for j, lato in nuove:
                    p = prep[gruppo[j]]
                    aperte.append({"j": j, "lato": lato, "i0": i, "scad": min(i + H, N - 1), "x": None, "quota": q, "N0": q * E,
                                   "prima": 0.0, "notti": 0.0, "valore": q * E})
        pnl, restano = 0.0, []
        espo = {v: 0.0 for v in valute}
        totale = 0.0
        for o in aperte:
            j, lato, c = o["j"], o["lato"], gruppo[o["j"]]
            p = prep[c]
            if o["x"] is not None and o["x"] <= i:
                r = conti(p, lato, o["i0"], o["scad"], i, doppia)
                g = o["N0"] * r["prezzo"] - o["prima"]
                voci["differenza"][i, j] += o["N0"] * r["differenza"] / E
                voci["scarto"][i, j] += o["N0"] * r["scarto"] / E
                fatte.append({"entrata": pd.Timestamp(p["t"][o["i0"]]), "uscita": pd.Timestamp(p["t"][o["scad"]]), "coppia": c, "lato": lato,
                              "quota": o["quota"], "lordo": r["lordo"], "differenza": r["differenza"], "scarto": r["scarto"],
                              "interessi": o["notti"], "netto": r["prezzo"] + o["notti"]})
            else:
                r = conti(p, lato, o["i0"], o["i0"], o["i0"], doppia)      # serve solo il prezzo d'entrata con le spese
                xr = p["cambio"][i] / p["cambio"][o["i0"]]
                valore = o["N0"] * lato * (p["m"][i] / r["e"] - 1) * xr
                tasso = p["notte"][lato][i]
                if lira and "TRY" in c and lato > 0:
                    tasso -= 0.20 / 360 * p["triple"][i]
                interesse = o["N0"] * tasso
                voci["incassati" if interesse > 0 else "pagati"][i, j] += interesse / E
                o["notti"] += tasso
                g = valore - o["prima"] + interesse
                o["prima"] = valore
                o["valore"] = o["N0"] * p["m"][i] / p["px"][o["i0"]] * xr
                totale += o["valore"]
                espo[c[:3]] += lato * o["valore"]
                espo[c[3:]] -= lato * o["valore"]
                restano.append(o)
            contrib[i, j] += g / E
            pnl += g
        aperte = restano
        serie[i] = pnl / E
        E += pnl
        misure["leva_massima"] = max(misure["leva_massima"], totale / E)
        for v in valute:
            if abs(espo[v] / E) > abs(netta[v]):
                netta[v] = espo[v] / E
    misure["netta_per_valuta"] = netta
    misure["aperte_alla_fine"] = len(aperte)
    return pd.Series(serie, index=CAL), pd.DataFrame(fatte), contrib, voci, misure
