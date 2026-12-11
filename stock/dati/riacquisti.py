"""Le notizie sui riacquisti di azioni (scheda I122 del banco di prova, `stock/prove/banco/SCHEDA_I122.md`): dall'archivio delle notizie di
Alpaca (fonte Benzinga, un file per mese nella cartella dei dati, scaricato dalla prova 28b con `stock/dati/notizie.py`; **mai nel
repository**: licenza), quelle con nel **titolo** (in minuscole) «buyback» o «repurchase» e una fra «authoriz», «approv» e «announc».
Si tengono il titolo e il riassunto (la scheda cerca l'importo in tutti e due), l'ora (UTC) e i simboli; niente dal 1° gennaio 2025 (ora
di New York: l'archivio finisce a dicembre 2024 e un controllo lo verifica). La forma dei file (colonne `id`, `creata`, `simboli`,
`titolo`, `riassunto`) è quella che scrive `notizie.scarica`.

    from stock.dati import riacquisti
    riacquisti.notizie({"AAPL"})          # indice: l'ora della notizia (UTC); simboli (tupla), titolo, riassunto
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from datetime import date, timedelta

import pandas as pd

FINO = date(2024, 12, 31)
RIACQUISTO = ("buyback", "repurchase")
ANNUNCIO = ("authoriz", "approv", "announc")


def titolo_di_riacquisto(titolo: str) -> bool:
    """Il titolo in minuscole ha «buyback» o «repurchase» e una fra «authoriz», «approv» e «announc» (parti di parola: «buybacks»,
    «repurchases», «authorizes», «approved», «announcement» contano, come scrive la scheda)."""
    t = str(titolo).lower()
    return any(x in t for x in RIACQUISTO) and any(x in t for x in ANNUNCIO)


def notizie(simboli: Iterable[str] | None = None, mesi: Sequence[tuple[int, int]] | None = None) -> pd.DataFrame:
    """Le notizie dell'archivio (2016-2024, o i `mesi` dati) con il titolo di un riacquisto e, se dati, almeno uno dei `simboli`. Senza
    tutti i mesi dell'archivio ci si ferma (prima `python -m stock.prove.p028b`)."""
    from stock.dati import notizie as archivio_notizie
    elenco = list(mesi) if mesi is not None else archivio_notizie.mesi(2016, 2024)
    mancano = archivio_notizie.mancanti(0, 0, elenco)
    if mancano:
        raise SystemExit(f"mancano {len(mancano)} mesi dell'archivio delle notizie (dal {mancano[0][0]}-{mancano[0][1]:02d}): prima "
                         "`python -m stock.prove.p028b`")
    voluti = None if simboli is None else set(simboli)
    pezzi = []
    for a, m in elenco:
        df = pd.read_csv(archivio_notizie._file(a, m), usecols=["creata", "simboli", "titolo", "riassunto"], dtype=str,
                         keep_default_na=False)
        df = df[[titolo_di_riacquisto(x) for x in df["titolo"]]]
        sim = [tuple(x.split()) for x in df["simboli"]]
        dentro = [voluti is None or bool(voluti.intersection(x)) for x in sim]
        pezzi.append(pd.DataFrame({"simboli": [x for x, k in zip(sim, dentro) if k], "titolo": df["titolo"][dentro].tolist(),
                                   "riassunto": df["riassunto"][dentro].tolist()},
                                  index=pd.DatetimeIndex(pd.to_datetime(df["creata"][dentro], utc=True, format="ISO8601"), name="creata")))
    vuota = pd.DataFrame(columns=["simboli", "titolo", "riassunto"], index=pd.DatetimeIndex([], tz="UTC", name="creata"))
    out = pd.concat(pezzi) if pezzi else vuota
    out = out[out.index < pd.Timestamp(FINO + timedelta(days=1), tz="America/New_York")]
    if len(out) and out.index.max() >= pd.Timestamp(FINO + timedelta(days=1), tz="America/New_York"):
        raise SystemExit("riacquisti: una notizia del periodo chiuso è rimasta (non si usa)")
    return out.sort_index(kind="stable")
