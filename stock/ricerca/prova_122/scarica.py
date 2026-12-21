"""Prova 122: scarico delle barre al minuto (15:57-15:59 e 09:30-09:31) e giornaliere raw dei titoli tenuti (notti di d, d-1, d-2).
Riprende da dove si ferma (un file per giorno e tipo). Solo letture su data.alpaca.markets.
Lanciare dalla radice:  python3 -m stock.ricerca.prova_122.scarica"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.prova_013.scarica import _chiedi

QUI = Path(__file__).parent
DATI = QUI / "dati"; DATI.mkdir(exist_ok=True)
FIN = {"ap": ("09:30:00", "09:31:59"), "ch": ("15:57:00", "15:59:59")}


def file_giorno(g, tipo):
    return DATI / f"p122_{tipo}_{g.date()}.csv.gz"


def tenuti_per_giorno():
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    cols = list(notte.columns)
    pos = []
    for i in range(len(cal)):
        p = p13.posizioni_di(i, el, sc, sg)
        pos.append(set(cols[j] for j in (p[0] | p[1])) if p else set())
    out = {}
    for k, g in enumerate(cal):
        s = set(pos[k]) | (pos[k - 1] if k >= 1 else set()) | (pos[k - 2] if k >= 2 else set())
        if s:
            out[g] = sorted(s)
    return out


def scarica_giorno(args):
    g, simboli = args
    for tipo in ("ap", "ch", "g"):
        f = file_giorno(g, tipo)
        if f.exists():
            continue
        righe = []
        off = pd.Timestamp(f"{g.date()} 12:00", tz=dc.NEW_YORK).strftime("%z"); off = off[:3] + ":" + off[3:]
        for i in range(0, len(simboli), 100):
            b = simboli[i:i + 100]
            if tipo == "g":
                righe += _chiedi(b, "1Day", f"{g.date()}T00:00:00{off}", f"{g.date()}T23:59:00{off}")
            else:
                a, z = FIN[tipo]
                righe += _chiedi(b, "1Min", f"{g.date()}T{a}{off}", f"{g.date()}T{z}{off}")
        pd.DataFrame(righe, columns=["simbolo", "ora", "Open", "High", "Low", "Close", "Volume", "PrezzoMedio"]).to_csv(f, index=False)
    return g


def main():
    t = tenuti_per_giorno()
    lavori = [(g, s) for g, s in t.items() if not all(file_giorno(g, x).exists() for x in ("ap", "ch", "g"))]
    print("giorni con titoli", len(t), "da scaricare", len(lavori), "coppie medie", sum(len(s) for s in t.values()) / len(t), flush=True)
    n = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        for g in ex.map(scarica_giorno, lavori):
            n += 1
            if n % 100 == 0:
                print(n, g.date(), flush=True)
    print("finito", n)


if __name__ == "__main__":
    main()
