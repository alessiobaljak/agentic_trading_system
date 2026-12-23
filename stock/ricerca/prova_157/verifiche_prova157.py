"""Prova 157: verifiche automatiche. Lancio: python3 -W ignore -m stock.ricerca.prova_157.verifiche_prova157
1) nessun dato dal 2025 nei file della prova; 2) nessun ordine prima dell'annuncio, vendita prima dell'ingresso; 3) un conto rifatto a mano in dollari e numero di quote;
4) rendimento per evento rifatto dai file delle barre."""
from __future__ import annotations

import glob
import math
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_157 import dati_prova as D, prova as P

QUI = Path(__file__).resolve().parent


def nessun_2025() -> None:
    n = 0
    for f in glob.glob(str(QUI / "dati" / "**" / "*.csv*"), recursive=True) + glob.glob(str(QUI / "risultati" / "*.csv")):
        d = pd.read_csv(f, keep_default_na=False)
        for c in ("data", "ingresso", "uscita", "E", "A"):
            if c in d.columns and len(d):
                assert str(d[c].astype(str).replace("", np.nan).dropna().max())[:10] <= "2024-12-31", (f, c)
        n += 1
    m = P.mercato()
    assert m["cal"].max() <= pd.Timestamp("2024-12-31")
    print("1) nessun dato dal 2025:", n, "file; calendario fino a", m["cal"].max().date())


def nessun_ordine_prima() -> None:
    ev = pd.read_csv(QUI / "risultati" / "eventi_rendimenti.csv", parse_dates=["A", "E", "ingresso", "uscita"])
    assert (ev["ingresso"] > ev["A"]).all()
    g = ev[ev.variante != "V6"]
    assert ((g["uscita"] < g["E"]) | ((g["uscita"] == g["ingresso"]) & (g["uscita"] <= g["E"]))).all()
    assert (ev[ev.variante == "V6"]["ingresso"] > ev[ev.variante == "V6"]["E"]).all()
    for v, mx in (("V1", 5), ("V2", 10), ("V3", 5), ("V4", 5), ("V5", 5), ("V6", 5)):
        x = ev[ev.variante == v]
        for r in x.itertuples():
            aperti = ((x.ingresso <= r.ingresso) & (x.uscita >= r.ingresso)).sum()
            assert aperti <= mx, (v, r.simbolo, aperti)
    print("2) ordini dopo l'annuncio:", len(ev), "posizioni; vendita prima di E (o in E se A e' la seduta prima); posti rispettati")


def conto_a_mano() -> None:
    """Un solo evento di V1: conto in dollari con numero di quote, scritto da capo, contro `simula`."""
    ten, _ = P.piano("V1")
    m = P.mercato()
    cal = m["cal"]
    q = next(x for x in ten if x["indice"] == "400" and x["E"].year == 2018 and x["X"] > x["tin"] + 1)
    b = D.barre(q["simbolo"], str(q["E"].date()), "all")
    e = m["IJH"]
    d, ev = P.simula("V1", [q])
    cap = 10_000.0
    spy_q = cap / m["SPY"]["C"][m["i0"] - 1]
    contanti, tit_q, h_q, h_prec = 0.0, 0.0, 0.0, 0.0
    saldi = [0.0, 0.0]
    valore_prec = cap
    for t in range(m["i0"], len(cal)):
        contanti -= max(-saldi[-2], 0) * 0.0675 / 360 * (cal[t] - cal[t - 1]).days
        ordine = False
        if t == q["tin"]:
            apre = b.loc[cal[t], "Open"]
            nom = 0.10 * valore_prec
            tit_q = nom / apre
            contanti -= nom * (1 + 0.0007)
            grezzo = e["rO"][t]
            n_quote = math.floor(nom / grezzo)
            h_q = n_quote * grezzo / e["O"][t]
            h_prec = e["O"][t]
            contanti -= h_q * h_prec * (0.0006 + 0.0000206)
            ordine = True
        if h_q:
            contanti -= h_q * (e["C"][t] - h_prec)
            h_prec = e["C"][t]
        if t == q["X"]:
            incasso = tit_q * b.loc[cal[t], "Close"]
            contanti += incasso * (1 - 0.0007 - 0.0000206) - h_q * e["C"][t] * 0.0006
            tit_q, h_q, ordine = 0.0, 0.0, True
        titoli = tit_q * b["Close"].reindex(cal[: t + 1]).ffill().iloc[-1] if tit_q else 0.0
        spy_val = spy_q * m["SPY"]["C"][t]
        if ordine:
            obiettivo = spy_val + titoli + contanti
            delta = obiettivo - spy_val
            costo = abs(delta) * 0.0006 + max(-delta, 0) * 0.0000206
            delta -= costo
            contanti -= delta + costo
            spy_q += delta / m["SPY"]["C"][t]
            spy_val = spy_q * m["SPY"]["C"][t]
        valore_prec = spy_val + titoli + contanti
        saldi.append(contanti)
    motore = float((1 + d["x"]).prod()) * cap
    assert abs(valore_prec - motore) < 1e-6, (valore_prec, motore)
    print(f"3) conto a mano ({q['simbolo']}, {cal[q['tin']].date()} - {cal[q['X']].date()}, {n_quote} quote IJH allo scoperto): {valore_prec:.2f} $ contro {motore:.2f} $")


def per_evento() -> None:
    ev = pd.read_csv(QUI / "risultati" / "eventi_rendimenti.csv", parse_dates=["E", "ingresso", "uscita"])
    x = ev[ev.variante == "V2"]                      # senza copertura: il lordo e' chiusura / apertura - 1
    errore = 0.0
    for r in x.itertuples():
        b = D.barre(r.simbolo, str(r.E.date()), "all")
        errore = max(errore, abs(b.loc[r.uscita, "Close"] / b.loc[r.ingresso, "Open"] - 1 - r.lordo))
    assert errore < 1e-4
    print(f"4) lordo per evento della V2 rifatto dalle barre: {len(x)} eventi, scarto massimo {errore:.1e}")


if __name__ == "__main__":
    nessun_2025(); nessun_ordine_prima(); conto_a_mano(); per_evento()
