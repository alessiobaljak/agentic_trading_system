"""Prova 127: scarico (solo letture su data.alpaca.markets, solo fino al 31/12/2024). Dalla radice:
  python3 -m stock.ricerca.prova_127.scarica v1 [N_giorni]      barre al minuto 9:30-15:59 dei 20 titoli scelti ogni giorno (stessa scelta della 124) -> dati/m_AAAA-MM-GG.csv.gz
  python3 -m stock.ricerca.prova_127.scarica controlli [N]      barre al minuto dei titoli estratti per i controlli (b) e (c) (solo se la regola di fermata lo permette) -> dati/k_AAAA-MM-GG.csv.gz
Riprende da dove si ferma. Richiesta: feed sip, adjustment=all (codice della 122/124), un file per giorno."""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_124 import scarica as S124
from stock.ricerca.prova_124.scarica import richiedi, _ts, COL
from stock.ricerca.vault import FINE_SVILUPPO

QUI = Path(__file__).parent
DATI = QUI / "dati"; DATI.mkdir(exist_ok=True)
R124 = QUI.parent / "prova_124" / "dati" / "operazioni.pkl"
NTIT = 20


def scelta_titoli():
    """Per ogni giorno i 20 titoli col volume relativo più alto (almeno 1,0): la regola della 124 (serie_variante, sel='rv5')."""
    R = pd.read_pickle(R124)
    R = R[R["giorno"] <= FINE_SVILUPPO]
    out = {}
    for i, x in R.groupby("i"):
        x = x[x["rv5"] >= 1.0].sort_values("rv5", ascending=False, kind="stable").head(NTIT)
        if len(x):
            out[x["giorno"].iloc[0]] = list(x["simbolo"])
    return out


def _scrivi(f, righe):
    tmp = f.with_name(f.name + ".tmp")
    pd.DataFrame(righe, columns=COL).to_csv(tmp, index=False, compression="gzip")
    tmp.rename(f)


def lavoro(args):
    prefisso, g, simboli = args
    f = DATI / f"{prefisso}_{g.date()}.csv.gz"
    if f.exists():
        return 0
    righe = []
    for i in range(0, len(simboli), 60):
        righe += richiedi(simboli[i:i + 60], "1Min", _ts(g, 9, 30), _ts(g, 15, 59, 59))
    _scrivi(f, righe)
    return len(righe)


def esegui(lavori, nome):
    n = 0; t0 = time.time(); tot = 0
    with ThreadPoolExecutor(20) as ex:
        for k in ex.map(lavoro, lavori):
            n += 1; tot += k
            if n % 100 == 0:
                print(nome, n, "di", len(lavori), f"{time.time() - t0:.0f}s", "righe", tot, flush=True)
    print(nome, "finito", n, f"{time.time() - t0:.0f}s", "righe", tot)


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "v1"
    lim = int(sys.argv[2]) if len(sys.argv) > 2 else None
    if cosa == "v1":
        sc = scelta_titoli(); giorni = sorted(sc)
        if lim:
            giorni = giorni[:lim]
        esegui([("m", g, sorted(sc[g])) for g in giorni], "v1")
    elif cosa == "controlli":
        c = json.load(open(QUI / "risultati" / "campione_controlli.json"))
        giorni = sorted(c)
        if lim:
            giorni = giorni[:lim]
        esegui([("k", pd.Timestamp(g), c[g]) for g in giorni], "controlli")
