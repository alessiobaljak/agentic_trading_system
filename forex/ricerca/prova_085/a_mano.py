"""Tre operazioni della versione A scelte a caso (seme 85), rifatte dai minuti con le formule delle spese scritte qui."""
from __future__ import annotations
import warnings
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_085 import motore
from forex.ricerca.prova_085.calcola import QUI, SEME
from forex.ricerca.prova_085.segnali import VAL, carica, segnali

warnings.filterwarnings("ignore", category=RuntimeWarning)
gg, P, I, S = segnali(carica())
m = motore.Mondo()
X = motore.obiettivi(P, S, np.ones(21))
r = motore.conto(m, X, registro=True)
op = pd.read_csv(QUI / "operazioni_A.csv.gz", parse_dates=["entrata_gmt", "uscita_gmt"])
chiuse = op[op["uscita_gmt"].notna() & (op["uscita_gmt"] - op["entrata_gmt"] < pd.Timedelta(days=200))]
scelte = chiuse.sample(3, random_state=SEME)
E_sera = motore.START * np.cumprod(1 + r["netto"].to_numpy())
for _, o in scelte.iterrows():
    coppia = o["coppia"]
    j = motore.COPPIE14.index(coppia)
    mm = dati.minuti(coppia, range(o["entrata_gmt"].year, o["uscita_gmt"].year + 1))
    suoi = [x for x in r["ordini"] if x[1] == j and o["entrata_gmt"] <= pd.Timestamp(m.tau[x[0], j]) <= o["uscita_gmt"]]
    dritta = coppia.endswith("USD")
    flusso, q, lato = 0.0, 0.0, o["lato_coppia"] * (1 if dritta else -1)
    righe = []
    for t, _, dq, _, q0, q1 in suoi:
        quando = pd.Timestamp(m.tau[t, j])
        # in un'inversione conta solo la parte di questa operazione
        if quando == o["entrata_gmt"] and np.sign(q0) != lato:
            dq = q1
        if quando == o["uscita_gmt"] and np.sign(q1) != lato:
            dq = -q0
        p = mm.loc[quando, "o"]
        compra_coppia = (dq > 0) == dritta
        df = spese.differenza(coppia, [quando], motore.forti(m.tau[t:t + 1, j]))[0]
        sc = spese.scarto(coppia) * (3 if motore.forti(m.tau[t:t + 1, j])[0] else 1)
        pagato = p * (1 + df) * (1 + sc) if compra_coppia else p * (1 - sc)
        prezzo = pagato if dritta else 1 / pagato
        flusso -= dq * prezzo
        righe.append((quando, dq))
    interessi, notti = 0.0, 0
    giorni = m.gg[(m.gg >= o["entrata_gmt"].normalize()) & (m.gg <= o["uscita_gmt"].normalize())]
    for g in giorni:
        sera = (g + pd.Timedelta(hours=17)).tz_localize(motore.NY).tz_convert("UTC").tz_localize(None)
        q = sum(d for quando, d in righe if quando < sera)
        if abs(q) < 1e-6 or not o["entrata_gmt"] < sera < o["uscita_gmt"]:
            continue
        c = mm.loc[mm.index < sera, "c"].iloc[-1]
        lato_coppia = int(np.sign(q)) * (1 if dritta else -1)
        interessi += spese.notte(coppia, [g], lato_coppia)[0] * abs(q * (c if dritta else 1 / c))
        notti += 1
    i = int(np.searchsorted(m.gg.values, o["entrata_gmt"].normalize().to_datetime64())) - r["t0"]
    E = motore.START if i == 0 else E_sera[i - 1]
    print(coppia, "lato", o["lato_coppia"], str(o["entrata_gmt"]), "->", str(o["uscita_gmt"]), "ordini", len(suoi), "notti", notti,
          "| guadagno a mano %.7f file %.7f | interessi %.7f / %.7f" % ((flusso + interessi) / E, o["guadagno"], interessi / E, o["interessi"]))
