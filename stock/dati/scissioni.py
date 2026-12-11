"""Le scissioni delle aziende (scheda I90 del banco di prova, `stock/prove/banco/SCHEDA_I90.md`): il titolo d'origine, il titolo nuovo, la
data dello stacco e la chiusura del titolo nuovo nel suo primo giorno di scambi regolari.

* **Le scissioni** vengono dalle azioni societarie di Alpaca già nell'archivio dei prezzi (tipo «azioni_allora», scaricate dal banco con
  i prezzi dei membri dell'S&P 500: `p027.scarica`, `alpaca.azioni_societarie_di_piu`, tipo `spin_off`): le righe «scissione» del
  titolo d'origine, con il simbolo nuovo (`new_symbol`) e la data di stacco (`ex_date`). La forma della risposta di Alpaca è verificata
  sulla documentazione l'8 dicembre 2026 (`docs.alpaca.markets/us/reference/corporateactions-1`: `spin_offs` con `source_symbol`,
  `new_symbol`, `source_rate`, `new_rate`, `ex_date`); le chiavi di Alpaca ci sono solo nel lavoro di GitHub.
* **La chiusura del primo giorno** (la data dello stacco, la scheda) è quella **non rettificata** della barra giornaliera di Alpaca del
  titolo nuovo con il simbolo di allora (`1Day_allora`, `asof="-"`), scaricata come i prezzi del banco e tenuta **fuori dal
  repository**. Senza la barra di quel giorno, la chiusura resta vuota (chi usa i dati lo conta).
* Gli stacchi dal 1° gennaio 2025 si tolgono appena letti (il periodo chiuso).

    from stock.dati import scissioni
    scissioni.tabella(["DHR", "IBM"])     # indice: la chiusura del primo giorno (16 di New York); origine, nuovo, stacco, rapporto, chiusura
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from stock.dati import archivio, controlli

NY = ZoneInfo("America/New_York")
FINO = date(2024, 12, 31)
TIPO_AZIONI, TIPO_BARRE = "azioni_allora", "1Day_allora"     # i tipi dell'archivio del banco (`banco.TIPI`)
COLONNE = ("origine", "nuovo", "stacco", "rapporto")


def dall_archivio(simboli: Iterable[str], cartella=None, leggi: Callable[[str], pd.DataFrame | None] | None = None) -> pd.DataFrame:
    """Le scissioni dei `simboli` (titoli d'origine) dall'archivio delle azioni societarie: origine, nuovo, stacco, rapporto (azioni nuove
    per azione vecchia); una riga senza il simbolo nuovo non si usa; gli stacchi dal 2025 si tolgono; una riga uguale conta una volta."""
    leggi = leggi or (lambda s: archivio.carica(s, TIPO_AZIONI, cartella))
    righe = []
    for s in sorted(set(simboli)):
        az = leggi(s)
        if az is None or az.empty or "tipo" not in az:
            continue
        nuovo = az["nuovo"].fillna("").astype(str) if "nuovo" in az else pd.Series("", index=az.index)
        for g, tipo, r, n in zip(az["data"], az["tipo"], az["rapporto"], nuovo):
            if tipo != "scissione" or not n.strip():
                continue
            g = g if isinstance(g, date) else pd.Timestamp(g).date()
            if g > FINO:
                continue
            righe.append((s, n.strip(), g, float(r)))
    t = pd.DataFrame(righe, columns=list(COLONNE)).drop_duplicates()
    return t.sort_values(["stacco", "nuovo", "origine"], kind="stable").reset_index(drop=True)


def chiusura_del_giorno(barre: pd.DataFrame | None, giorno: date) -> float:
    """La chiusura non rettificata della barra del `giorno` (data di New York); NaN se non c'è."""
    if barre is None or barre.empty:
        return float("nan")
    giorni = controlli.date_ny(barre.index)
    dentro = np.array([g == giorno for g in giorni])
    return float(barre["close"].to_numpy(float)[dentro][-1]) if dentro.any() else float("nan")


def tabella(simboli: Iterable[str], cartella=None, scarica: bool = True, leggi_azioni=None, leggi_barre=None) -> pd.DataFrame:
    """Le scissioni dei `simboli` con la chiusura non rettificata del titolo nuovo nel giorno dello stacco. Con `scarica` le barre dei
    titoli nuovi che mancano si chiedono ad Alpaca come il banco (`p027.scarica`, simbolo di allora: serve il lavoro di GitHub). **Nell'indice
    l'ora in cui la riga è pubblica**: la chiusura (16 di New York) del giorno dello stacco, quando si conosce la chiusura del primo giorno."""
    t = dall_archivio(simboli, cartella, leggi_azioni)
    nuovi = sorted(set(t["nuovo"]))
    if scarica and nuovi:
        from stock.prove.p027 import scarica as scarica_prezzi
        scarica_prezzi(nuovi, TIPO_BARRE, TIPO_AZIONI, "-")
    leggi_barre = leggi_barre or (lambda s: archivio.carica(s, TIPO_BARRE, cartella))
    barre = {s: leggi_barre(s) for s in nuovi}
    t["chiusura"] = [chiusura_del_giorno(barre.get(n), g) for n, g in zip(t["nuovo"], t["stacco"])]
    indice = pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, time(16)), tz=NY) for g in t["stacco"]], name="pubblico")
    t.index = indice.tz_convert("UTC") if len(indice) else pd.DatetimeIndex([], tz="UTC", name="pubblico")
    return t
