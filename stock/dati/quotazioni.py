"""Il calendario delle quotazioni in borsa americane del Nasdaq (le «IPO prezzate» di ogni mese), per la prova 62.

Fonte: `https://api.nasdaq.com/api/ipo/calendar?date=AAAA-MM`, gratuita, senza chiave; vuole un User-Agent da browser comune (generico:
nessun dato personale). La forma, vista con una chiamata di prova il 4 dicembre 2026 (marzo 2017): `{"data": {"priced": {"headers": …,
"rows": [...]}, "upcoming": …, "filed": …, "withdrawn": …, "month", "year", "totalResults"}, "message", "status": {"rCode": 200, …}}`;
ogni riga di `priced` ha `dealID`, `proposedTickerSymbol`, `companyName`, `proposedExchange`, `proposedSharePrice`, `sharesOffered`,
`pricedDate` (mese/giorno/anno, per esempio «3/09/2017»), `dollarValueOfSharesOffered`, `dealStatus`. **Il nome è quello di oggi**: nella
chiamata di prova le società vuote comparivano con il nome dell'azienda nata dopo la fusione (con il simbolo dell'unità).

Si tengono solo le righe `priced`, fuori dal repository (il repository è pubblico e qui ci sono i prezzi d'offerta): un file per mese in
`<cartella dati>/nasdaq_quotazioni/AAAA-MM.csv`. Un mese già in archivio non si richiede; un file si scrive tutto o niente (prima con un
altro nome, poi rinominato); un mese senza nessuna riga `priced` non si salva (si richiede la volta dopo). Una richiesta per volta, con una
pausa e i ritentativi sempre più lenti (2, 4, 8, 16, 32 secondi): un mese che non risponde dopo tutti i tentativi è un errore.

    python -m stock.dati.quotazioni --dal 2015-12 --al 2024-12
"""
from __future__ import annotations

import argparse
import math
import os
import time
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import requests

from stock.dati import archivio

URL = "https://api.nasdaq.com/api/ipo/calendar?date={mese}"
INTESTAZIONI = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
}
TENTATIVI = 6                            # per mese, con le attese 2, 4, 8, 16, 32 secondi
ATTESA = 2.0
PAUSA = 0.5                              # secondi fra due mesi
COLONNE = ["simbolo", "nome", "borsa", "prezzo_offerta", "azioni_offerte", "data", "mese", "id"]
CAMPI = {"proposedTickerSymbol": "simbolo", "companyName": "nome", "proposedExchange": "borsa", "proposedSharePrice": "prezzo_offerta",
         "sharesOffered": "azioni_offerte", "pricedDate": "data", "dealID": "id"}


class CalendarioRotto(RuntimeError):
    """Il calendario non risponde, o risponde con una forma che non si conosce."""


def mesi(dal: str, al: str) -> list[str]:
    """I mesi «AAAA-MM» da `dal` ad `al`, compresi."""
    a, b = pd.Period(dal, "M"), pd.Period(al, "M")
    return [str(p) for p in pd.period_range(a, b, freq="M")]


def data_di(testo) -> date | None:
    """`pricedDate` del Nasdaq («3/09/2017») come data; None se manca o non si legge."""
    try:
        return datetime.strptime(str(testo).strip(), "%m/%d/%Y").date()          # noqa: DTZ007 — solo la data
    except (TypeError, ValueError):
        return None


def numero(testo) -> float | None:
    """`proposedSharePrice` o `sharesOffered` del Nasdaq («17.00», «$17.00», «10,000,000») come numero; None se manca o non si legge
    (vuoto, «-», «N/A», un intervallo come «14.00-16.00»)."""
    t = "" if testo is None else str(testo).strip().replace("$", "").replace(",", "").replace(" ", "")
    try:
        x = float(t)
    except ValueError:
        return None
    return x if math.isfinite(x) else None                                      # nan o infinito: non si legge


def leggi(risposta: dict, mese: str) -> pd.DataFrame:
    """Le righe `priced` di una risposta del calendario. Una risposta senza `data`, o con `status.rCode` diverso da 200, è un errore
    (la forma è cambiata o il server rifiuta); `priced` vuoto o senza righe dà una tabella vuota."""
    if not isinstance(risposta, dict) or not isinstance(risposta.get("data"), dict):
        raise CalendarioRotto(f"{mese}: risposta senza «data»")
    stato = risposta.get("status") or {}
    if isinstance(stato, dict) and stato.get("rCode") not in (None, 200):
        raise CalendarioRotto(f"{mese}: rCode {stato.get('rCode')}")
    priced = risposta["data"].get("priced") or {}
    righe = priced.get("rows") if isinstance(priced, dict) else None
    righe = righe or []
    if not isinstance(righe, list):
        raise CalendarioRotto(f"{mese}: «priced.rows» non è un elenco")
    def testo(x) -> str:
        return "" if x is None else str(x).strip()
    out = pd.DataFrame([{v: testo((r or {}).get(k)) for k, v in CAMPI.items()} for r in righe], columns=list(CAMPI.values()),
                       dtype=object)
    out["mese"] = mese
    return out[COLONNE]


def chiedi(mese: str, sessione=None, dormi: Callable[[float], None] = time.sleep) -> dict:
    """La risposta di un mese, con i ritentativi; dopo l'ultimo tentativo `CalendarioRotto`."""
    s = sessione or requests
    ultimo = "nessun tentativo"
    for n in range(TENTATIVI):
        try:
            r = s.get(URL.format(mese=mese), headers=INTESTAZIONI, timeout=30)
            if r.status_code == 200:
                d = r.json()
                leggi(d, mese)                                  # la forma: se non va, si ritenta
                return d
            ultimo = f"HTTP {r.status_code}"
        except (requests.RequestException, ValueError, CalendarioRotto) as e:
            ultimo = f"{type(e).__name__}: {str(e)[:80]}"
        if n < TENTATIVI - 1:
            dormi(ATTESA * 2 ** n)
    raise CalendarioRotto(f"il calendario del Nasdaq non risponde per {mese} ({ultimo}) dopo {TENTATIVI} tentativi")


def cartella(dati: str | os.PathLike | None = None) -> Path:
    return archivio.cartella_dati(dati) / "nasdaq_quotazioni"


def calendario(dal: str = "2015-12", al: str = "2024-12", dati: str | os.PathLike | None = None, sessione=None,
               dormi: Callable[[float], None] = time.sleep) -> tuple[pd.DataFrame, dict]:
    """Le quotazioni prezzate di ogni mese da `dal` ad `al` (colonne `COLONNE`, `data` come testo del Nasdaq) e i conteggi: mesi chiesti,
    già in archivio, scaricati, vuoti (nessuna riga `priced`: non salvati)."""
    d = cartella(dati)
    d.mkdir(parents=True, exist_ok=True)
    tabelle, info = [], {"mesi": 0, "in archivio": 0, "scaricati": 0, "vuoti": [], "cartella": str(d)}
    for k, m in enumerate(mesi(dal, al)):
        info["mesi"] += 1
        f = d / f"{m}.csv"
        if f.exists():
            tabelle.append(pd.read_csv(f, dtype=str, keep_default_na=False))
            info["in archivio"] += 1
            continue
        if k and info["scaricati"]:
            dormi(PAUSA)
        x = leggi(chiedi(m, sessione, dormi), m)
        info["scaricati"] += 1
        if x.empty:
            info["vuoti"].append(m)
            continue
        tmp = f.with_suffix(".tmp")
        x.to_csv(tmp, index=False)
        os.replace(tmp, f)
        tabelle.append(x)
    out = pd.concat(tabelle, ignore_index=True) if tabelle else pd.DataFrame(columns=COLONNE)
    return out[COLONNE], info


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--dal", default="2015-12")
    a.add_argument("--al", default="2024-12")
    x = a.parse_args()
    df, info = calendario(x.dal, x.al)
    print(f"righe {len(df)}; mesi {info['mesi']}, in archivio {info['in archivio']}, scaricati {info['scaricati']}, vuoti "
          f"{len(info['vuoti'])}; cartella {info['cartella']}")


if __name__ == "__main__":
    main()
