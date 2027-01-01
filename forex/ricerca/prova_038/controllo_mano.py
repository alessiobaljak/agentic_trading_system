"""Controllo a mano di tre operazioni scelte a caso (seme 38): si rifanno dai file grezzi, minuto per minuto, senza le funzioni del motore,
e si confrontano con quelle del motore. Un acquisto, una vendita e una protezione. Non guarda nessun totale.

  PYTHONPATH=/home/user/agentic_trading_system python3 -m forex.ricerca.prova_038.controllo_mano
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from forex.ricerca import dati, spese
from forex.ricerca.prova_038 import motore as m
from forex.ricerca.prova_038.scarica_materie import DOVE

COPPIE = ["USDCAD", "AUDJPY", "EURNOK", "NZDUSD"]


def candela(d: pd.DataFrame, fine_ny: pd.Timestamp):
    """Chiusura della candela di 1 ora che finisce a quell'ora di New York, o None se ha meno di 15 minuti."""
    b = fine_ny.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    x = d[(d.index >= b - pd.Timedelta(hours=1)) & (d.index < b)]
    return float(x.c.iloc[-1]) if len(x) >= 15 else None


def z_a_mano(d: pd.DataFrame, giorno: pd.Timestamp, ora: int):
    """r dell'ora diviso la deviazione standard della stessa ora nei 60 giorni di calendario prima."""
    i = m.CAL.get_loc(giorno)
    r = []
    for g in m.CAL[i - 60:i + 1]:
        fine = g + pd.Timedelta(hours=ora)
        c1, c0 = candela(d, fine), candela(d, fine - pd.Timedelta(hours=1))
        r.append(np.log(c1 / c0) if c1 and c0 else np.nan)
    prima = pd.Series(r[:-1]).dropna()
    sd = float(prima.std()) if len(prima) >= 40 else np.nan
    return r[-1] / sd, sd, len(prima)


def a_mano(x: dict, righe: list) -> float:
    c, lato, g, ora = x["coppia"], x["lato"], x["candela"], x["ora"]
    d = dati.minuti(c)
    materia = pd.concat([pd.read_parquet(DOVE / f"{m.MATERIA[c]}_{a}.parquet") for a in range(2016, 2025)]).astype(float)
    materia = dati.pulisci(materia[materia.l >= 1])
    zm, _, nm = z_a_mano(materia, g, ora)
    zc, sd, nc = z_a_mano(d, g, ora)
    verso = int(np.sign(zm)) * m.VERSO[c]
    fine = (g + pd.Timedelta(hours=ora)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    dopo = d[d.index >= fine + pd.Timedelta(minutes=6)]
    t_in = dopo.index[0]
    limite = (g + pd.Timedelta(hours=15, minutes=50)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    meta = min(t_in + pd.Timedelta(hours=4), limite)
    vita = d[(d.index >= t_in) & (d.index <= d.index[d.index >= meta][0])]
    mult = m.finestre(vita.index)
    diff = spese.differenza(c, vita.index) * mult
    sc = spese.scarto(c) * mult
    o_in = float(vita.o.iloc[0])
    livello = o_in * (1 + diff[0]) * (1 + sc[0]) * (1 - 3 * sd) if lato > 0 else o_in * (1 - sc[0]) * (1 + 3 * sd)
    stop = None
    for n in range(len(vita) - 1):
        if (lato > 0 and vita.l.iloc[n] <= livello) or (lato < 0 and vita.h.iloc[n] * (1 + diff[n]) >= livello):
            stop = n
            break
    u = len(vita) - 1 if stop is None else stop
    o_out = float(vita.o.iloc[u])
    if lato > 0:
        paga = o_in * (1 + diff[0]) * (1 + sc[0])
        prezzo = o_out if stop is None else min(livello, o_out)
        netto = prezzo * (1 - sc[u]) / paga - 1
        lordo = prezzo / o_in - 1
        d_pagata, quando = diff[0], t_in
    else:
        incassa = o_in * (1 - sc[0])
        ask = o_out * (1 + diff[u]) if stop is None else max(livello, o_out * (1 + diff[u]))
        netto = 1 - ask * (1 + sc[u]) / incassa
        lordo = 1 - ask / (1 + diff[u]) / o_in
        d_pagata, quando = diff[u], vita.index[u]
    base = float(spese.differenza(c, [quando])[0])
    ny = lambda t: t.tz_localize("UTC").tz_convert("America/New_York").strftime("%Y-%m-%d %H:%M")
    righe.append(f"{c} {'acquisto' if lato > 0 else 'vendita'}{', protezione' if stop is not None else ''}: candela finita il "
                 f"{g.date()} alle {ora}:00 di New York; materia prima {zm:+.2f} deviazioni ({nm} giorni), coppia {zc:+.2f} ({nc} giorni), "
                 f"verso atteso {verso:+d}; entrata {ny(t_in)}, uscita {ny(vita.index[u])}; protezione a {3 * sd * 100:.3f}% dall'entrata; "
                 f"differenza {d_pagata * 100:.4f}% (tabella {base * 100:.4f}%, per {d_pagata / base:.0f}); scarto {sc[0] * 100:.4f}% + {sc[u] * 100:.4f}%; "
                 f"notte 0; lordo {lordo * 100:+.4f}%, netto {netto * 100:+.4f}% (motore {x['netto'] * 100:+.4f}%)")
    uguali = (verso == lato and abs(zm) >= 2 and abs(zc) < 1 and int(t_in.value) == x["entrata"]
              and int(vita.index[u].value) == x["uscita"] and abs(netto - x["netto"]) < 1e-9 and (stop is not None) == x["protetta"])
    righe.append(f"  coincide con il motore: {'sì' if uguali else 'NO'}")
    return uguali


def main() -> None:
    tutte = []
    for c in COPPIE:
        p = m.carica_coppia(c)
        for s in m.segnali(p, "A"):
            x = m.operazione(p, *s, "A")
            if x is not None and x["giorno"] == x["giorno_uscita"]:
                tutte.append(x)
    caso = np.random.default_rng(38)
    scelte = []
    for filtro in (lambda x: x["lato"] > 0 and not x["protetta"], lambda x: x["lato"] < 0 and not x["protetta"], lambda x: x["protetta"]):
        buone = [x for x in tutte if filtro(x)]
        scelte.append(buone[caso.integers(len(buone))])
    petrolio = [x for x in tutte if x["coppia"] in m.PETROLIO]      # una in più, per controllare anche la guida del petrolio
    scelte.append(petrolio[caso.integers(len(petrolio))])
    righe: list = []
    esiti = [a_mano(x, righe) for x in scelte]
    (DOVE / "controllo_mano.txt").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))
    print("tutti uguali", all(esiti))


if __name__ == "__main__":
    main()
