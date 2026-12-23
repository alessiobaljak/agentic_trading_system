"""Prova 157: calendario, barre salvate e filtri degli eventi (solo dati fino ad A per i filtri). Nessun rendimento."""
from __future__ import annotations

import glob
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_067 import eventi as V67
from stock.ricerca.prova_157 import eventi as V

DATI = Path(__file__).resolve().parent / "dati"
PREZZO_MIN, VOLUME_MIN, SEDUTE_MIN, VUOTO_MAX, FINESTRA = 5.0, 100_000, 20, 10, 120


# nate da scorporo: le barre sotto il simbolo prima di A sono della societa' madre (controllate a mano, VERIFICA.md)
SENZA_STORIA_PROPRIA = {("AAN", "2020-12-02"), ("CR", "2023-04-04"), ("XPER", "2022-10-03")}


SIMBOLO_DI_OGGI = {("VSXY", "2023-06-19"), ("CSW", "2024-09-23")}


def calendario() -> pd.DatetimeIndex:
    return V67.calendario()


@lru_cache(maxsize=None)
def _file(nome: str) -> dict:
    d = pd.read_csv(DATI / "barre" / f"{nome}.csv.gz", dtype={"simbolo": str}, keep_default_na=False, parse_dates=["data"])
    return {s: g.drop(columns="simbolo").set_index("data").sort_index() for s, g in d.groupby("simbolo")}


def barre(simbolo: str, asof: str, agg: str) -> pd.DataFrame:
    if (simbolo, asof) in SIMBOLO_DI_OGGI:      # la pagina scrive il simbolo cambiato dopo E: con asof = E non c'e' niente, si usa la richiesta senza asof
        d = _file("raw_oggi_extra" if agg == "raw" else "all_oggi_extra").get(simbolo)
    else:
        d = _file(f"{agg}_asof{asof}").get(simbolo)
    return d if d is not None else pd.DataFrame(columns=["Open", "Close", "Volume"], index=pd.DatetimeIndex([]))


@lru_cache(maxsize=1)
def barre_oggi() -> dict:
    out = {}
    for f in sorted(glob.glob(str(DATI / "barre" / "raw_oggi_[0-9]*.csv.gz"))):
        out.update(_file(Path(f).name[:-7]))
    return out


def filtri(x: pd.DataFrame, cal: pd.DatetimeIndex) -> pd.DataFrame:
    """Aggiunge iA, iE, n, sedute prima di A, esito ('tenuto' o il motivo dello scarto)."""
    righe = []
    for _, r in x.iterrows():
        e = r.to_dict()
        p = V67.posizioni(r["A"], r["E"], cal)
        e.update({"iA": p["iA"], "iE": p["iE"], "n": p["n"], "sedute_prima": 0, "chiusura_A": np.nan, "volume20": np.nan, "esito": ""})
        asof = str(r["E"].date())
        if (r["entra"], asof) in SENZA_STORIA_PROPRIA:
            e["esito"] = "societa' nata da scorporo senza 20 sedute proprie prima di A (spin)"
        elif not 1 <= p["n"] <= 15:
            e["esito"] = f"E-A fuori da 1-15 sedute ({p['n']})"
        else:
            b = barre(r["entra"], asof, "raw")
            gA = cal[p["iA"]]
            prima = b[b.index <= gA]
            e["sedute_prima"] = len(prima)
            if not len(b):
                e["esito"] = "senza barre"
            elif not len(prima):
                e["esito"] = "senza barre fino ad A" + (" (spin)" if "spin" in r["motivo"].lower() else "")
            elif len(prima) < SEDUTE_MIN:
                e["esito"] = "meno di 20 sedute prima di A" + (" (spin)" if "spin" in r["motivo"].lower() else "")
            else:
                e["chiusura_A"] = float(prima["Close"].iloc[-1]); e["volume20"] = float(prima["Volume"].iloc[-20:].mean())
                ini = max(p["iA"] - FINESTRA + 1, int(cal.searchsorted(prima.index[0])))
                ok = cal[ini:p["iA"] + 1].isin(b.index)
                corsa = mx = 0
                for v in ok:
                    corsa = 0 if v else corsa + 1
                    mx = max(mx, corsa)
                if (gA - prima.index[-1]).days > 10:
                    e["esito"] = "ultima barra troppo vecchia"
                elif mx > VUOTO_MAX:
                    e["esito"] = f"vuoto di {mx} sedute nei 120 giorni prima di A"
                elif not e["chiusura_A"] >= PREZZO_MIN:
                    e["esito"] = "chiusura sotto 5 $"
                elif not e["volume20"] >= VOLUME_MIN:
                    e["esito"] = "volume medio sotto 100.000"
                elif cal[p["iA"] + 1] not in b.index or cal[p["iE"] - (1 if p["n"] > 1 else 0)] not in b.index:
                    e["esito"] = "senza barra all'ingresso o all'uscita"
                else:
                    e["esito"] = "tenuto"
        righe.append(e)
    return pd.DataFrame(righe)


def eventi(cal: pd.DatetimeIndex | None = None) -> pd.DataFrame:
    cal = calendario() if cal is None else cal
    return filtri(V.candidati()[0], cal)
