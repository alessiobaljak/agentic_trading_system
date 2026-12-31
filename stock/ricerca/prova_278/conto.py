"""Prova 278: dati, segnale e conto. Solo dati fino al 31/12/2024. Costi di `stock/README.md` (vedi AMBIGUITA.md)."""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca import contanti as K  # noqa: E402

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
CASA = DATI / "p278"
CAPITALE = 10_000.0
SCARTO = 0.0002
PRESTITO = 0.03


# ---------- dati ----------
def prezzi():
    spy = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date").rename(columns={"Adj Close": "Adj"})
    spy = spy[spy.index <= "2024-12-31"]
    r = json.loads((CASA / "IEF_yahoo.json").read_text())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    idx = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()
    ief = pd.DataFrame({"Open": q["open"], "Close": q["close"], "Adj": r["indicators"]["adjclose"][0]["adjclose"]}, index=idx)
    return spy, ief[ief.index <= "2024-12-31"]


def dividendi(spy):
    """Dividendo per quota nel giorno di stacco, ricavato dal rapporto fra chiusura rettificata e chiusura."""
    f = spy["Adj"] / spy["Close"]
    d = spy["Close"].shift(1) * (1 - f.shift(1) / f)
    return d.where(d > 0.01, 0.0).fillna(0.0)


def fine_mesi():
    spy = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"])["Date"]
    spy = spy[spy <= "2024-12-31"]
    return list(spy.groupby(spy.dt.to_period("M")).max())


def giorni_versioni():
    return [str(d.date()) for d in fine_mesi() if "1993-11-01" <= str(d.date()) <= "2024-11-30"]


def versione(g):
    t = pd.read_csv(CASA / "unrate" / f"{g}.csv")
    s = pd.to_numeric(t.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(t.iloc[:, 0])
    return s.dropna()


def versione_rivista():
    """La versione del 31/12/2024, serve solo al controllo delle 10 date."""
    f = CASA / "UNRATE_versione_2024-12-31.csv"
    if not f.exists():
        time.sleep(1.1)
        r = requests.get("https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=UNRATE&cosd=1991-01-01&vintage_date=2024-12-31", timeout=60)
        r.raise_for_status()
        f.write_text(r.text)
    t = pd.read_csv(f)
    s = pd.to_numeric(t.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(t.iloc[:, 0])
    return s


# ---------- segnale ----------
def segnali():
    """Una riga per fine mese: lavoro, prezzo e stato (True = difesa)."""
    spy, _ = prezzi()
    fine = fine_mesi()
    chiuse = spy["Adj"].reindex(fine)
    media = chiuse.rolling(10).mean()
    righe = {}
    for d in fine:
        g = str(d.date())
        if g not in set(giorni_versioni()):
            continue
        v = versione(g).iloc[-12:]
        assert len(v) == 12, g
        decimi = np.rint(v.to_numpy() * 10).astype(int)
        lavoro = bool(12 * decimi[-1] > decimi.sum())
        prezzo = bool(chiuse[d] < media[d])
        righe[d] = {"disoccupazione": float(v.iloc[-1]), "media12": float(v.mean()), "scarto_lavoro": float(v.iloc[-1] - v.mean()),
                    "prezzo": float(chiuse[d]), "media10": float(media[d]), "scarto_prezzo": float(chiuse[d] / media[d] - 1),
                    "lavoro_cattivo": lavoro, "prezzo_cattivo": prezzo, "difesa": lavoro and prezzo}
    return pd.DataFrame.from_dict(righe, orient="index")


def mesi_di_esecuzione(giorni, seg):
    """Per ogni mese dei giorni dati: lo stato deciso alla fine del mese prima."""
    per_mese = {d.to_period("M") + 1: bool(x) for d, x in seg["difesa"].items()}
    return [per_mese[m] for m in giorni.to_period("M").unique()]


# ---------- conto ----------
def spese(valore, quote, vendita):
    s = SCARTO * valore + 0.000003 * quote
    if vendita:
        s += 20.60e-6 * valore + min(0.000166 * quote, 8.30)
    return s


class Mercato:
    def __init__(self, inizio, fine):
        spy, ief = prezzi()
        self.giorni = spy.loc[inizio:fine].index          # il primo è la chiusura di partenza
        g = self.giorni
        self.spy_c, self.spy_o, self.spy_a = (spy.loc[g, k].to_numpy(float) for k in ("Close", "Open", "Adj"))
        self.spy_ao = self.spy_o * self.spy_a / self.spy_c
        self.div = dividendi(spy).loc[g].to_numpy(float)
        i = ief.reindex(g)
        self.ief_c, self.ief_o, self.ief_a = (i[k].to_numpy(float) for k in ("Close", "Open", "Adj"))
        self.ief_ao = self.ief_o * self.ief_a / self.ief_c
        self.tasso = tasso_giornaliero(g).to_numpy(float)
        self.cal = np.array([0] + [(g[k] - g[k - 1]).days for k in range(1, len(g))])


def tasso_giornaliero(indice):
    """Dal 2006 è `contanti.py`; prima (solo informazione) la stessa formula con il DTB3 scaricato in p278."""
    if indice[0] >= pd.Timestamp("2006-01-04"):
        return K.contanti_giornalieri(indice)
    a = pd.read_csv(CASA / "DTB3_1993_2005.csv")
    a.columns = ["data", "tasso"]
    s = pd.to_numeric(a["tasso"], errors="coerce")
    s.index = pd.to_datetime(a["data"])
    s = pd.concat([s.dropna(), K._leggi()]).sort_index()
    s = s[~s.index.duplicated()]
    t = s.reindex(s.index.union(indice)).ffill().shift(1)
    return (t.reindex(indice) / 100.0 / K.GIORNI).fillna(0.0)


def simula(m, versione_nome, stati_mese, stato_iniziale, prestito=PRESTITO):
    """Restituisce (valori del conto alla chiusura, spese totali, registro). versione_nome: V1, V2, V3."""
    g = m.giorni
    mesi = g.to_period("M")
    obiettivo = np.empty(len(g), bool)
    obiettivo[0] = stato_iniziale
    mese_n = {p: k for k, p in enumerate(mesi[1:].unique())}
    for k in range(1, len(g)):
        obiettivo[k] = stati_mese[mese_n[mesi[k]]]
    difesa_in = {"V1": "CONTANTI", "V2": "IEF", "V3": "CORTO"}[versione_nome]

    st = {"pos": "CONTANTI", "cassa": CAPITALE, "quote": 0.0, "ricavato": 0.0, "n": 0}
    registro = {"spese": 0.0, "prestito": 0.0, "dividendi_pagati": 0.0, "cambi": 0, "chiusure_forzate": 0, "margine_minimo": None, "quote_corte": []}

    def chiudi(k, alla_chiusura):
        if st["pos"] in ("SPY", "IEF"):
            spy = st["pos"] == "SPY"
            a = (m.spy_a if alla_chiusura else m.spy_ao) if spy else (m.ief_a if alla_chiusura else m.ief_ao)
            grezzo = (m.spy_c if alla_chiusura else m.spy_o) if spy else (m.ief_c if alla_chiusura else m.ief_o)
            v = st["quote"] * a[k]
            s = spese(v, v / grezzo[k], True)
            st.update(pos="CONTANTI", cassa=v - s, quote=0.0)
            registro["spese"] += s
        elif st["pos"] == "CORTO":
            p = m.spy_c[k] if alla_chiusura else m.spy_o[k]
            v = st["n"] * p
            s = spese(v, st["n"], False)
            st.update(pos="CONTANTI", cassa=st["cassa"] + st["ricavato"] - v - s, ricavato=0.0, n=0)
            registro["spese"] += s

    def apri(che, k, alla_chiusura):
        if che == "CONTANTI":
            return
        if che in ("SPY", "IEF"):
            spy = che == "SPY"
            a = (m.spy_a if alla_chiusura else m.spy_ao) if spy else (m.ief_a if alla_chiusura else m.ief_ao)
            grezzo = (m.spy_c if alla_chiusura else m.spy_o) if spy else (m.ief_c if alla_chiusura else m.ief_o)
            v = st["cassa"]
            s = spese(v, v / grezzo[k], False)
            st.update(pos=che, quote=(v - s) / a[k], cassa=0.0)
        else:
            p = m.spy_c[k] if alla_chiusura else m.spy_o[k]
            n = int(st["cassa"] // p)
            s = spese(n * p, n, True)
            st.update(pos="CORTO", n=n, ricavato=n * p, cassa=st["cassa"] - s)
            registro["quote_corte"].append(n)
        registro["spese"] += s

    def valore(k):
        if st["pos"] == "SPY":
            return st["quote"] * m.spy_a[k]
        if st["pos"] == "IEF":
            return st["quote"] * m.ief_a[k]
        if st["pos"] == "CORTO":
            return st["cassa"] + st["ricavato"] - st["n"] * m.spy_c[k]
        return st["cassa"]

    voluto = lambda difesa: difesa_in if difesa else "SPY"
    valori = np.full(len(g), CAPITALE)
    apri(voluto(obiettivo[0]), 0, True)          # spese d'acquisto già dentro il primo giorno
    for k in range(1, len(g)):
        # quello che matura sulla posizione della chiusura prima
        if st["pos"] == "CONTANTI":
            st["cassa"] *= 1 + m.tasso[k]
        elif st["pos"] == "CORTO":
            base = max(0.0, min(st["cassa"], valori[k - 1]))
            costo = prestito * m.cal[k] / 360.0 * st["n"] * m.spy_c[k - 1]
            d = st["n"] * m.div[k]
            st["cassa"] += base * m.tasso[k] - costo - d
            registro["prestito"] += costo
            registro["dividendi_pagati"] += d
        if obiettivo[k] != obiettivo[k - 1]:
            chiudi(k, False)
            apri(voluto(obiettivo[k]), k, False)
            registro["cambi"] += 1
        v = valore(k)
        if st["pos"] == "CORTO":
            p, n = m.spy_c[k], st["n"]
            minimo = max(5.0 * n, 0.30 * n * p) if p >= 5 else max(2.5 * n, n * p)
            rapporto = v / (n * p) if n else None
            if rapporto is not None:
                registro["margine_minimo"] = rapporto if registro["margine_minimo"] is None else min(rapporto, registro["margine_minimo"])
            if v < minimo:
                chiudi(k, True)
                registro["chiusure_forzate"] += 1
                v = valore(k)
        assert v > 0, "conto a zero"
        valori[k] = v
    return pd.Series(valori, index=g), registro


def rendimenti(valori):
    v = valori.to_numpy(float)
    prima = np.concatenate([[CAPITALE], v[1:-1]])
    return pd.Series(v[1:] / prima - 1, index=valori.index[1:])
