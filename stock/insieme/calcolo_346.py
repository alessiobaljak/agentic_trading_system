"""Prova 346 (REGOLE_346.md, AMBIGUITA_346.md). Solo fino al 31/12/2024.
PYTHONPATH=. python3 -B -m stock.insieme.calcolo_346 parita | versioni"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

from stock.insieme import calcolo_224 as C
from stock.ricerca import vault
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente, pulita
from stock.ricerca.prova_176.conto_vero import conto as conto_vero

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_346"
K, AZIONE = 10_000.0, 0.0043


def tavola(f):
    Z = f(pd.read_parquet(TAV["sviluppo"]))
    return Z[pd.to_datetime(Z.g) <= vault.FINE_SVILUPPO]


def notte(Z, quota, com=1.0, extra=0.0, intere=True, n=25):
    """Per notte (data della decisione): guadagno, comprato e venduto in frazioni del conto."""
    fetta = K * quota / 2 / n
    z = Z[Z.P1 * 1.01 <= fetta] if intere else Z
    f = Q.posizioni(z, z.V2, n)
    q = np.floor(fetta / (f.P1 * 1.01)) if intere else fetta / f.ch
    v = q * f.ch
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2 * extra
    d = pd.DataFrame({"g": pd.to_datetime(f.g), "pl": (v * r - 2 * AZIONE * com * q) / K, "lungo": np.where(f.lato > 0, v, 0) / K, "corto": np.where(f.lato < 0, v, 0) / K})
    return d.groupby("g")[["pl", "lungo", "corto"]].sum().sort_index()


def parita(D):
    out = []
    # borsa: le serie salvate della 224, rifatte
    salvate = pd.read_csv(C.RIS / "serie_sole.csv.gz", index_col=0, parse_dates=True)
    A = pd.read_csv(C.RIS / "serie.csv.gz", index_col=0, parse_dates=True)["A"]
    for nome, x, y in (("conto224", C.versione(D, "A"), A), ("vix", C.sola(D, "VIX"), salvate["VIX"]), ("feste_L1", C.sola(D, "20"), salvate["20"])):
        out.append(riga_parita(nome, x, y))
    # notte senza commissione contro conto_finale.csv
    Z = tavola(prudente)
    x, _ = conto_vero(Z, 1e4, 1, 25)
    s = pd.read_csv(Q.QUI.parent / "prova_176" / "risultati" / "serie_conto_finale.csv.gz", header=0, names=["periodo", "versione", "data", "r"])
    s = s[(s.periodo == "sviluppo") & (s.versione == "10 mila $, leva 1, +0 pb per lato")]
    y = pd.Series(s.r.to_numpy(float), index=pd.to_datetime(s.data))
    x.index = pd.to_datetime(x.index)
    out.append(riga_parita("notte_contro_conto_finale", x, vault.taglia(y)))
    # notte del calcolo (pulita, con commissione) contro serie_176.csv
    nt = notte(tavola(pulita), 1.0)
    out.append(riga_parita("notte_contro_serie_176", nt.pl, D["s176"]))
    t = pd.DataFrame(out)
    t.to_csv(RIS / "parita.csv", index=False)
    print(t.round(5).to_string(index=False))


def riga_parita(nome, x, y):
    i = x.dropna().index.intersection(y.dropna().index)
    a, b = x.loc[i], y.loc[i]
    cor = float(np.corrcoef(a, b)[0, 1])
    sc = (C.annuo(a) - C.annuo(b)) * 100
    return {"pezzo": nome, "giorni": len(i), "correlazione": cor, "annuo_rifatto": C.annuo(a), "annuo_salvato": C.annuo(b), "scarto_punti": sc}


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    parita(C.carica())
