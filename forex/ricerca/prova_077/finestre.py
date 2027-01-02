"""Prova 077: calendario delle finestre del ciclo americano e ordine delle valute. Nessun prezzo qui dentro."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.dati import calendario

NY = "America/New_York"
VALUTE = "USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
COPPIA = {"EUR": ("EURUSD", 1), "GBP": ("GBPUSD", 1), "AUD": ("AUDUSD", 1), "NZD": ("NZDUSD", 1), "JPY": ("USDJPY", -1),
          "CHF": ("USDCHF", -1), "CAD": ("USDCAD", -1), "SEK": ("USDSEK", -1), "NOK": ("USDNOK", -1)}
CAL = calendario()
BANCHE = Path(__file__).parents[1] / "banche_centrali.csv"


def riunioni() -> pd.DatetimeIndex:
    b = pd.read_csv(BANCHE)
    return pd.DatetimeIndex(sorted(pd.to_datetime(b.loc[b.banca == "FED", "data"])))


def giorni_dentro(settimane) -> dict:
    """posizione nel calendario -> (riunione, settimana). La riunione dopo comincia il ciclo nuovo dal suo giorno -1."""
    m = [CAL.get_loc(d) for d in riunioni() if d in CAL]
    out = {}
    for i, z in enumerate(m):
        limite = m[i + 1] - 1 if i + 1 < len(m) else len(CAL) + 100
        for s in settimane:
            for g in range(5 * s - 1, 5 * s + 4):
                p = z + g
                if 0 <= p < min(limite, len(CAL)): out[p] = (i, s)
    return out


def alle16(p: int) -> pd.Timestamp:
    """16:00 di New York del giorno di calendario in posizione p, in ora di Greenwich senza fuso."""
    return (CAL[p] + pd.Timedelta(hours=16)).tz_localize(NY).tz_convert("UTC").tz_localize(None)


def passi(quale: str) -> list:
    """Lista di (istante, tenere, giorno): a quell'istante si decide il portafoglio. quale = A, B, fuori, sempre."""
    dentro = giorni_dentro((0, 2) if quale == "B" else (0, 2, 4, 6))
    primo = min(dentro)
    out = []
    if quale in ("A", "B"):
        prima = None
        for p in range(primo, len(CAL)):
            ora = dentro.get(p)
            if ora != prima: out.append((alle16(p - 1), ora is not None, CAL[p - 1]))
            prima = ora
        if prima is not None: out.append((alle16(len(CAL) - 1), False, CAL[-1]))
    elif quale == "fuori":
        prima = True
        for p in range(primo, len(CAL)):
            ora = p in dentro
            if ora != prima: out.append((alle16(p - 1), not ora, CAL[p - 1]))
            prima = ora
        if not prima: out.append((alle16(len(CAL) - 1), False, CAL[-1]))
    else:
        cambi = sorted({t for t, _, _ in passi("A")})
        out = [(t, True, t.normalize()) for t in cambi if t < alle16(len(CAL) - 1)]
        out.append((alle16(len(CAL) - 1), False, CAL[-1]))
    return out


def tassi_del(giorno: pd.Timestamp) -> pd.Series:
    return spese.tassi().loc[giorno]


def gruppo(giorno) -> dict:
    """{coppia: (lato, valuta)}: comprate le prime 3 valute per tasso, vendute le ultime 3, contro il dollaro."""
    t = tassi_del(giorno)
    ordine = sorted(VALUTE, key=lambda v: (-round(float(t[v]), 8), VALUTE.index(v)))
    out = {}
    for valute, verso in ((ordine[:3], 1), (ordine[-3:], -1)):
        for v in valute:
            if v != "USD":
                c, segno = COPPIA[v]
                out[c] = (verso * segno, v)
    return out


def sola(coppia: str, giorno) -> dict:
    t = tassi_del(giorno)
    d = float(t[coppia[:3]] - t[coppia[3:]])
    if d >= 0.01 - 1e-9: return {coppia: (1, coppia[:3])}
    if d <= -0.01 + 1e-9: return {coppia: (-1, coppia[3:])}
    return {}


def intenzioni(lista_passi, bersaglio) -> list:
    """Operazioni volute, senza prezzi: una posizione resta aperta finché il bersaglio non cambia (si cambia solo ciò che è diverso)."""
    aperte, fatte = {}, []
    for t, tenere, giorno in lista_passi:
        vuole = bersaglio(giorno) if tenere else {}
        for c in list(aperte):
            if c not in vuole or vuole[c][0] != aperte[c]["lato"]:
                o = aperte.pop(c); o["esce"] = t; fatte.append(o)
            else:
                aperte[c]["cambi"].append(t)
        for c, (lato, valuta) in vuole.items():
            if c not in aperte: aperte[c] = {"coppia": c, "lato": lato, "valuta": valuta, "entra": t, "cambi": []}
    assert not aperte
    return sorted(fatte, key=lambda o: (o["entra"], o["coppia"]))
