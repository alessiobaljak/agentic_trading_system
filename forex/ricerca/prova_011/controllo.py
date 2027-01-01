"""Controllo a mano di tre operazioni (versione A), rifatto con pandas a partire dai minuti, senza usare il motore."""
import numpy as np, pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_011 import motore

rng = np.random.default_rng(11)
from forex.ricerca.coppie import TUTTE
for coppia in rng.choice(TUTTE, 3, replace=False):
    coppia = str(coppia); C = motore.carica(coppia)
    ops, _ = motore.simula({coppia: C}, [coppia], "A", tetti=False)
    op = ops.iloc[int(rng.integers(len(ops)))]
    d = dati.minuti(coppia); lon = d.index.tz_localize("UTC").tz_convert("Europe/London")
    giorno = pd.Timestamp(op.entrata).tz_localize("UTC").tz_convert("Europe/London").date()
    cal = dati.calendario(); prima = cal[cal < pd.Timestamp(giorno)][-14:]
    amp = []
    for g in prima:
        x = d[(lon.date == g.date()) & (lon.hour >= 7) & (lon.hour < 21)]
        if len(x) >= 60: amp.append((x.h.max() - x.l.min()) / x.o.iloc[0])
    amp = float(np.mean(amp))
    x = d[(lon.date == giorno) & (lon.hour >= 7)]
    P = x.o.iloc[0]; passo = 1.0 if P >= 50 else (0.1 if P >= 5 else 0.01)
    su, giu = P * (1 + .15 * amp), P * (1 - .15 * amp)
    liv = (np.floor(su / passo) + 1) * passo if op.lato == -1 else (np.ceil(giu / passo) - 1) * passo
    en = pd.Timestamp(op.entrata); us = pd.Timestamp(op.uscita)
    de, du = spese.differenza(coppia, [en])[0], spese.differenza(coppia, [us])[0]
    a, b = d.loc[en], d.loc[us]
    S, T = liv * (1 - op.lato * .25 * amp), liv * (1 + op.lato * .25 * amp)
    sc = spese.scarto(coppia)
    passato = a.h >= liv * (1 + de) if op.lato == -1 else a.l * (1 + de) <= liv * (1 - de)
    gia = x.loc[x.index[0]:en - pd.Timedelta(minutes=1)]; dg = spese.differenza(coppia, gia.index) if len(gia) else np.array([])
    gia_passato = bool((gia.h >= liv * (1 + dg)).any() if op.lato == -1 else (gia.l * (1 + dg) <= liv * (1 - dg)).any())
    if op.motivo == "obiettivo": xu, scu = T, 0
    elif op.motivo == "protezione": xu, scu = (max(S, b.o * (1 + du)) * (1 + sc) if op.lato == -1 else min(S, b.o) * (1 - sc)), sc
    else: xu, scu = (b.o * (1 + du) * (1 + sc) if op.lato == -1 else b.o * (1 - sc)), sc
    def per3(t):
        l = t.tz_localize("UTC").tz_convert("Europe/London"); n = t.tz_localize("UTC").tz_convert("America/New_York")
        return any(0 <= l.hour * 60 + l.minute - m < 5 for m in (420, 570, 720)) or any(0 <= n.hour * 60 + n.minute - m < 5 for m in (510, 600))
    ee = 2 * (de + sc) if per3(en) else 0; eu = 2 * (du + sc) if per3(us) else 0
    netto = op.lato * (xu / liv - 1) - ee - eu + op.interessi
    print(f"{coppia} {giorno} lato {op.lato} | P {P:.5f} ampiezza {amp:.5%} livello {liv:.5f} prot {S:.5f} obiett {T:.5f}")
    print(f"  entrata {en} UTC minuto o={a.o:.5f} h={a.h:.5f} l={a.l:.5f} diff {de:.5%} passato={passato} passato_prima={gia_passato}")
    print(f"  uscita {us} UTC ({op.motivo}) o={b.o:.5f} h={b.h:.5f} l={b.l:.5f} diff {du:.5%} prezzo {xu:.5f} scarto {scu:.4%}")
    print(f"  spese supplementari {ee + eu:.5%} netto a mano {netto:+.5%} netto motore {op.netto:+.5%} lordo {op.lordo:+.5%}")
