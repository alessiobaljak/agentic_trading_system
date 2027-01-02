"""I dati delle crypto per la **ricerca nei dati** (`REGOLE_COMUNI.md` sezione 4, «Trovare, non indovinare», 2 gennaio 2027): le stesse funzioni di `lettori`, **fermate al 31 dicembre 2022**.

Chi cerca è libero di guardare tutto quello che passa di qui. Il 2023-2024 sono gli anni di giudizio: li calcola un altro, una volta sola, con le ricette già congelate e con `research/src/lettori.py`.

    from research.src import anni_di_ricerca as ar
    pan = ar.giornaliere()            # pannello giornaliero 2020-2022; le monete nate dopo non ci sono
    ore = ar.ore("BTCUSDT")           # e così funding, minuti, cinque_minuti, premio_completo, pronti_completi, posizioni, pronti_2018_2020...
"""
from __future__ import annotations

import re
from functools import lru_cache

import numpy as np
import pandas as pd

from research.src import lettori as le

FINE = "2022-12-31"
GIORNO_FINE = int(pd.Timestamp(FINE).value // 86_400_000_000_000)          # l'ultimo giorno che si può leggere
MS_FINE = (GIORNO_FINE + 1) * 86_400_000


class AnniDiGiudizio(LookupError):
    """Chiesto un dato del 2023-2024: chi cerca non lo legge."""


@lru_cache(maxsize=1)
def _pannello() -> tuple:
    """Il pannello tagliato e {nome di qui: nome della colonna in `lettori`}: un rilancio del 2023 non si deve vedere nemmeno dal nome."""
    p = le.giornaliere()
    n = GIORNO_FINE + 1 - int(p["t0"])
    p = {k: (v[:n] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in p.items()}
    vive = np.flatnonzero((np.isfinite(p["close"]) & (p["quote_volume"] > 0)).any(0))
    p = {k: (v[:, vive] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in p.items()}
    veri = [p["simboli"][j] for j in vive]
    nomi = [v.partition("_prima_del_")[0] if v.partition("_prima_del_")[2] > FINE else v for v in veri]
    p["simboli"] = nomi
    for k in ("rilanci", "non_monete", "rilanci_non_separati"):
        p[k] = {a: g for a, g in (p.get(k) or {}).items() if str(g) <= FINE}
    p["giorni_in_coda_tolti"], p["fine_sviluppo"] = [], FINE
    return p, dict(zip(nomi, veri))


def _vero(simbolo: str) -> str:
    return _pannello()[1].get(simbolo, simbolo)


def taglia(d: pd.DataFrame, per_giorno: int = 1) -> pd.DataFrame:
    """Una tabella ferma al 31 dicembre 2022: con la colonna ``ts`` (millisecondi), con date scritte nell'indice, o con un indice di candele dall'epoca (``per_giorno`` candele al giorno)."""
    if "ts" in d:
        return d[d["ts"] < MS_FINE].reset_index(drop=True)
    if pd.api.types.is_integer_dtype(d.index):
        return d[d.index < (GIORNO_FINE + 1) * per_giorno]
    return d[d.index.astype(str).str[:10] <= FINE]


def _non_vuota(d: pd.DataFrame, nome: str) -> pd.DataFrame:
    if d.empty:
        raise le.DatoMancante(f"{nome}: niente fino al {FINE}")
    return d


def giornaliere() -> dict:
    return {k: (v.copy() if isinstance(v, (np.ndarray, list, dict)) else v) for k, v in _pannello()[0].items()}


def ore(simbolo: str) -> pd.DataFrame:
    return _non_vuota(taglia(le.ore(_vero(simbolo)), 24), simbolo)


def cinque_minuti(simbolo: str) -> pd.DataFrame:
    return _non_vuota(taglia(le.cinque_minuti(_vero(simbolo)), 288), simbolo)


def funding(simbolo: str) -> pd.DataFrame:
    return _non_vuota(taglia(le.funding(_vero(simbolo))), simbolo)


def minuti(simbolo: str, mese: str):
    if mese > FINE[:7]:
        raise AnniDiGiudizio(f"{mese} è negli anni di giudizio")
    return le.minuti(_vero(simbolo), mese)


def _con_i_nomi_veri(pan: dict) -> dict:
    if int(pan["t0"]) + pan["close"].shape[0] - 1 > GIORNO_FINE:
        raise AnniDiGiudizio("il pannello passato arriva negli anni di giudizio")
    return {**pan, "simboli": [_vero(n) for n in pan["simboli"]]}


def premio_orario(pan: dict) -> np.ndarray:
    return le.premio_orario(_con_i_nomi_veri(pan))


def volume_a_pronti(pan: dict) -> np.ndarray:
    return le.volume_a_pronti(_con_i_nomi_veri(pan))


def premio_completo(pan: dict) -> np.ndarray:
    return le.premio_completo(_con_i_nomi_veri(pan))


def pronti_completi(pan: dict) -> np.ndarray:
    return le.pronti_completi(_con_i_nomi_veri(pan))


def posizioni(pan: dict) -> dict:
    return le.posizioni(_con_i_nomi_veri(pan))


pronti_2018_2020 = le.pronti_2018_2020


def saldi_ethereum() -> pd.DataFrame:
    return taglia(le.saldi_ethereum())


def tassi_ethereum() -> pd.DataFrame:
    return taglia(le.tassi_ethereum())


def coinmetrics(tipo: str, moneta: str) -> pd.DataFrame:
    return _non_vuota(taglia(le.coinmetrics(tipo, moneta)), moneta)


def trimestrali(contratto: str, passo: str = "1h", mercato: str = "um") -> pd.DataFrame:
    return _non_vuota(taglia(le.trimestrali(contratto, passo, mercato)), contratto)


def annunci(tipo: str) -> list:
    return [x for x in le.annunci(tipo) if x[0] < MS_FINE]


_CORRETTO_DOPO = re.compile(r"(updat|amend|correct|revis|edit)\w*[^.\n]{0,80}20(2[3-9])", re.I)


def testi_annunci() -> list:
    """Gli annunci di Binance usciti fino al 2022, tolti quelli che dichiarano una correzione fatta dopo."""
    return [x for x in le.testi_annunci() if x["ms"] < MS_FINE and not _CORRETTO_DOPO.search(x["testo"])]
