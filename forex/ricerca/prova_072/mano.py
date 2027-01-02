"""Prova 72: controllo a mano di tre operazioni a caso della A (una per valuta, seme 72), rifatte per un'altra strada.

Il dettaglio con i prezzi va nella cartella dei dati; nella cartella della prova va solo il confronto, senza prezzi."""
import random
from zoneinfo import ZoneInfo
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from segnale import LISTE, PRINCIPALE, QUI, TMP, SVILUPPO, Prezzi, leggi, segnale
import calcola
from forex.ricerca import spese

R = "/home/user/agentic_trading_system/forex/ricerca"
random.seed(72)
fuori, dentro = [], []
tassi = pd.read_csv(f"{R}/tassi.csv", index_col=0, parse_dates=True).sort_index()
for valuta, coppia in PRINCIPALE.items():
    s = segnale(valuta, 0.95)
    periodi = [g for g in s.index[1:] if s[g] and not s.shift(1).fillna(False)[g]]
    primo = random.choice(periodi)
    giorni = list(s.index)
    i = giorni.index(primo)
    while s.iloc[i]:
        i += 1
    ultimo_giorno = giorni[i]
    # segnale rifatto cedola per cedola
    pag = {}
    for nome in LISTE[valuta]:
        p, div = leggi(nome)
        for ex, a in div:
            prima = p[p.index < ex]
            if len(prima) < 60 or np.isnan(prima.c.iloc[-1]):
                continue
            taglie = (prima.c * prima.v).iloc[-252:].dropna()
            resa = a / prima.c.iloc[-1]
            if len(taglie) < 60 or not 0 < resa < 0.25:
                continue
            g = ex
            n = 0
            while n < (4 if valuta == "SEK" else 2):
                g += pd.Timedelta(days=1)
                n += g.weekday() < 5
            pag[g] = pag.get(g, 0) + resa * float(taglie.median())
    cal = [d for d in pd.date_range("2014-01-01", primo) if d.weekday() < 5]
    S = [pag.get(d, 0) + (pag.get(cal[k - 1], 0) if k else 0) for k, d in enumerate(cal)]
    soglia = float(np.percentile(S[-252:], 95))
    ok_segnale = S[-1] > 0 and S[-1] >= soglia
    # prezzi letti dai file grezzi
    anno = primo.year
    pezzi = [pd.read_parquet(f"{R}/dati/minuti/{coppia}_{anno}.parquet")]
    import os
    if anno == 2023 and os.path.exists(f"{R}/dati/riempiti/{coppia}_2023.parquet"):
        pezzi.append(pd.read_parquet(f"{R}/dati/riempiti/{coppia}_2023.parquet"))
    m = pd.concat(pezzi)
    m = m[~m.index.duplicated()].sort_index()

    def alle16(g):
        u = datetime(g.year, g.month, g.day, 16, tzinfo=ZoneInfo("Europe/London")).astimezone(timezone.utc).replace(tzinfo=None)
        t = m.index[m.index >= u][0]
        return t, float(m.o[t])

    te, pe = alle16(primo)
    tu, pu = alle16(ultimo_giorno)
    lato = -1 if coppia == "EURUSD" else 1
    d = float(spese.differenza(coppia, [te if lato > 0 else tu])[0])
    sc = spese.scarto(coppia)
    if lato > 0:
        prezzo = (pu * (1 - sc)) / (pe * (1 + sc) * (1 + d)) - 1
    else:
        prezzo = 1 - (pu * (1 + d) * (1 + sc)) / (pe * (1 - sc))
    if coppia != "EURUSD":
        prezzo *= pe / pu
    inter, notti = 0.0, 0
    g = primo
    while g < ultimo_giorno:
        if g.weekday() < 5:
            r = tassi.loc[:g - pd.Timedelta(days=1)].iloc[-1] / 100
            n = 3 if g.weekday() == 2 else 1
            inter += (lato * (r[coppia[:3]] - r[coppia[3:]]) - 0.0075) / 360 * n
            notti += n
        g += pd.Timedelta(days=1)
    netto = prezzo + inter
    # lo stesso periodo con il motore
    P = Prezzi(coppia)
    ops = calcola.grezze(coppia, calcola.lato_coppia(coppia, {valuta: s.astype(int)}), 1, P, False)[0]
    op = next(o for o in ops if calcola.giorno_di_scambio(o["te"]) == primo)
    del P
    calcola.cambi([op])
    motore = calcola.conta(op)
    testo = (f"{coppia} {'compra' if lato > 0 else 'vende'}: segnale {primo.date()} ({primo.day_name()}) rifatto {ok_segnale}; entrata {te} UTC, uscita {tu} UTC; "
             f"differenza {d * 1e4:.3f} pb, scarto {sc * 1e4:.2f} pb per ordine; notti contate {notti}, interessi {inter * 1e4:.4f} pb; "
             f"netto a mano {netto * 1e4:.4f} pb, motore {motore['netto'] * 1e4:.4f} pb, differenza {abs(netto - motore['netto']) * 1e4:.6f} pb")
    fuori.append(testo)
    dentro.append(f"{testo}\n  prezzi entrata {pe} uscita {pu}; S {S[-1]:.6g} soglia {soglia:.6g}")
(TMP / "mano_con_prezzi.txt").write_text("\n".join(dentro) + "\n")
(QUI / "controllo_mano.txt").write_text("\n".join(fuori) + "\n")
print("\n".join(fuori))
