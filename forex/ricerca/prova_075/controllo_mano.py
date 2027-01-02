"""Tre operazioni della versione A scelte a caso (seme 75), rifatte dai minuti senza usare il motore. Scrive controllo_mano.csv (niente prezzi)."""
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import dati, spese
from forex.ricerca.prova_075 import segnali as sg

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_075")


def istante(g, h, m, zona):
    return (pd.Timestamp(g) + pd.Timedelta(hours=h, minutes=m)).tz_localize(zona).tz_convert("UTC").tz_localize(None)


def operazioni(c):
    """Tratti con lato costante: (venerdì del primo segnale, venerdì della chiusura, lato)."""
    d = sg.decisioni_A(sg.carica(c))
    out, inizio, lato = [], None, 0
    for v, x in d.items():
        if x != lato:
            if lato:
                out.append((inizio, v, lato))
            inizio, lato = v, x
    return out


def al_lunedi(m, ven):
    for k in range(3, 8):
        t = istante(ven + pd.Timedelta(days=k), 8, 5, "Europe/London")
        x = m[(m.index >= t) & (m.index <= t + pd.Timedelta(minutes=5))]
        if len(x):
            return x.index[0], float(x["o"].iloc[0])
    return None


def usd(q, t):
    if q == "USD":
        return 1.0
    nome = q + "USD" if q + "USD" in sg.TUTTE else "USD" + q
    m = dati.minuti(nome, [t.year])
    x = m[(m.index >= t.floor("min") - pd.Timedelta(minutes=0)) & (m.index <= t)]
    v = float(x["o"].iloc[0]) if len(x) else float(m[m.index < t]["c"].iloc[-1])
    return v if nome == q + "USD" else 1 / v


def usd17(q, g):
    if q == "USD":
        return 1.0
    nome = q + "USD" if q + "USD" in sg.TUTTE else "USD" + q
    m = dati.minuti(nome, [g.year])
    v = float(m[m.index < istante(g, 17, 0, "America/New_York")]["c"].iloc[-1])
    return v if nome == q + "USD" else 1 / v


rng = np.random.default_rng(75)
righe, usate = [], set()
# la quarta (USDCAD: dollaro davanti, notte tripla il giovedì) è aggiunta per forex/README.md
for voluto, fissa in ((1, None), (-1, None), (0, None), (0, "USDCAD")):
    while True:
        c = fissa or sg.GRUPPO[rng.integers(len(sg.GRUPPO))]
        ops = [o for o in operazioni(c) if voluto in (0, o[2])]
        o = ops[rng.integers(len(ops))]
        if (c, o[0]) not in usate:
            break
    usate.add((c, o[0]))
    va, vb, lato = o
    anni = sorted({(va + pd.Timedelta(days=3)).year, (vb + pd.Timedelta(days=7)).year})
    m = dati.minuti(c, range(anni[0], anni[-1] + 1))
    (te, pe), (tu, pu) = al_lunedi(m, va), al_lunedi(m, vb)
    sc = spese.scarto(c)
    t_compra = te if lato > 0 else tu
    diff = spese.differenza(c, [t_compra])[0]
    ue, uu = usd(c[3:], te), usd(c[3:], tu)
    if lato > 0:
        pin, pout = pe * (1 + diff) * (1 + sc), pu * (1 - sc)
    else:
        pin, pout = pe * (1 - sc), pu * (1 + diff) * (1 + sc)
    valore_base = pe * ue
    lordo = lato * (pu - pe) * uu / valore_base
    netto_prezzo = lato * (pout - pin) * uu / valore_base
    notti, interesse, quante = [], 0.0, 0
    for g in pd.bdate_range(te.normalize(), tu.normalize() - pd.Timedelta(days=1)):
        if (g.month, g.day) in ((12, 25), (1, 1)):
            continue
        p17 = float(m[m.index < istante(g, 17, 0, "America/New_York")]["c"].iloc[-1])
        interesse += spese.notte(c, [g], lato)[0] * p17 * usd17(c[3:], g) / valore_base
        quante += 3 if g.dayofweek == (3 if c in spese.GIOVEDI else 2) else 1
    righe.append({"coppia": c, "lato": lato, "segnale": va.date(), "entrata_utc": te, "uscita_utc": tu, "notti": quante, "differenza_pagata_pct": 100 * diff,
                  "scarto_per_ordine_pct": 100 * sc, "lordo": lordo, "spese": netto_prezzo - lordo, "interessi_e_margine": interesse,
                  "netto": netto_prezzo + interesse})
r = pd.DataFrame(righe)
r.to_csv(QUI / "controllo_mano.csv", index=False, float_format="%.7f")
print(r.T.to_string())
