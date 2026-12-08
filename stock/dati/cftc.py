"""Le posizioni dei grandi operatori nei future americani (rapporto «Legacy, futures only» della CFTC, ogni settimana), per le schede
I93 e I98 del banco di prova. Gratis e senza chiave.

**La fonte.** Lo stesso rapporto dei file annuali `deacotAAAA.zip` che le schede nominano, letto dalla banca dati pubblica della CFTC
(«Public Reporting Environment», insieme `6dca-aqww`, «Legacy - Futures Only»):

    https://publicreporting.cftc.gov/resource/6dca-aqww.csv?$select=...&$where=...

Perché non i file annuali: il sito `www.cftc.gov/files/dea/history/` risponde 403 con una pagina di controllo contro i programmi
automatici (provato l'8 dicembre 2026; non si aggira). La banca dati pubblica dà le stesse colonne del file (controllato l'8 dicembre 2026
con una richiesta leggera, tenuta fuori dal repository: i 26 codici delle due schede dal 7 gennaio 2014 al 31 dicembre 2024, 14.333 righe,
una per mercato e settimana, nessuna doppia; i nomi dei mercati qui sotto in `NOMI`). Colonne usate: `report_date_as_yyyy_mm_dd` (il
giorno delle posizioni, di norma il martedì), `cftc_contract_market_code`, `market_and_exchange_names`, `open_interest_all`,
`noncomm_positions_long_all`, `noncomm_positions_short_all` («non commercial», gli speculatori), `comm_positions_long_all`,
`comm_positions_short_all` («commercial», chi si copre). I dati sono quelli di oggi della CFTC (con le correzioni fatte dopo l'uscita,
per esempio quelle del 28 marzo 2017 e del 15 ottobre 2019 scritte negli avvisi della CFTC), non le prime uscite: un limite, scritto nei
risultati.

**Quando un rapporto è pubblico.** Esce di norma il venerdì alle 15:30 di New York (le posizioni del martedì prima). Due eccezioni nel
periodo, con le date vere della CFTC (`USCITE_SPECIALI`):
* **la chiusura del governo** (dicembre 2018 - gennaio 2019): il comunicato 7864-19 del 29 gennaio 2019 dice che il rapporto delle
  posizioni del 24 dicembre 2018 esce venerdì 1° febbraio 2019 e poi uno il martedì e uno il venerdì, in ordine, fino a tornare in pari;
  le date qui sotto sono quelle di questa regola (l'ultimo recupero, le posizioni del 26 febbraio, martedì 5 marzo; il primo puntuale, le
  posizioni del 5 marzo, venerdì 8 marzo, come scritto anche allora da Saxo Bank). Il comunicato non dà una tabella: se un recupero fosse
  uscito dopo la data della regola, sarebbe visto qualche giorno prima (un limite, scritto nei risultati);
* **l'incidente informatico di ION** (febbraio - marzo 2023): gli avvisi della CFTC («COT Historical Special Announcements», letti l'8
  dicembre 2026) danno le date vere delle uscite di sette rapporti in ritardo.
`uscita(giorno delle posizioni)` dà il giorno dell'uscita: il venerdì della settimana delle posizioni, o la data vera delle eccezioni. Le
feste federali possono spostare l'uscita al lunedì (la pagina della CFTC: «Federal holidays may delay release by one or two days»): le
date di quegli spostamenti negli anni 2016-2024 non sono pubblicate dalla CFTC (la pagina dà solo l'anno in corso); chi usa questi dati
decide come contarle (la scheda I93: pubblico dal primo giorno di borsa dopo il venerdì).

Tutto quello che ha il giorno delle posizioni o il giorno dell'uscita dopo il 31 dicembre 2024 si toglie appena letto (il periodo
chiuso); la richiesta stessa chiede solo i giorni fino al 31 dicembre 2024. La cache sta fuori dal repository (`file_pubblici`, nella
cartella dei dati): nella cache entra solo una risposta letta senza errori.
"""
from __future__ import annotations

import io
import urllib.parse
import zlib
from collections.abc import Sequence
from datetime import date, timedelta

import pandas as pd

from stock.dati import file_pubblici

BASE = "https://publicreporting.cftc.gov/resource/6dca-aqww.csv"
FINO = date(2024, 12, 31)
LIMITE = 50_000                          # righe per richiesta: una risposta con tante righe vorrebbe dire una risposta tagliata
COLONNE = {
    "report_date_as_yyyy_mm_dd": "data",
    "cftc_contract_market_code": "codice",
    "market_and_exchange_names": "nome",
    "open_interest_all": "aperti",
    "noncomm_positions_long_all": "spec_lunghe",
    "noncomm_positions_short_all": "spec_corte",
    "comm_positions_long_all": "cop_lunghe",
    "comm_positions_short_all": "cop_corte",
}
NUMERI = ("aperti", "spec_lunghe", "spec_corte", "cop_lunghe", "cop_corte")

# Le uscite che non sono il venerdì della settimana delle posizioni (giorno delle posizioni → giorno dell'uscita), con la fonte sopra.
USCITE_SPECIALI: dict[date, date] = {
    # la chiusura del governo: il comunicato 7864-19 (il 1° febbraio, poi un martedì e un venerdì, in ordine)
    date(2018, 12, 24): date(2019, 2, 1),
    date(2018, 12, 31): date(2019, 2, 5),
    date(2019, 1, 8): date(2019, 2, 8),
    date(2019, 1, 15): date(2019, 2, 12),
    date(2019, 1, 22): date(2019, 2, 15),
    date(2019, 1, 29): date(2019, 2, 19),
    date(2019, 2, 5): date(2019, 2, 22),
    date(2019, 2, 12): date(2019, 2, 26),
    date(2019, 2, 19): date(2019, 3, 1),
    date(2019, 2, 26): date(2019, 3, 5),
    # l'incidente di ION: «issued the report originally scheduled for …» degli avvisi della CFTC del 2023
    date(2023, 1, 31): date(2023, 2, 24),
    date(2023, 2, 7): date(2023, 3, 3),
    date(2023, 2, 14): date(2023, 3, 8),
    date(2023, 2, 21): date(2023, 3, 10),
    date(2023, 2, 28): date(2023, 3, 14),
    date(2023, 3, 7): date(2023, 3, 16),
    date(2023, 3, 14): date(2023, 3, 21),
}

# Le settimane delle due eccezioni (il giorno delle posizioni): un rapporto di queste settimane senza la data vera in `USCITE_SPECIALI` si
# toglie (la scheda I93: «solo dalla data vera di pubblicazione dei recuperi della CFTC, altrimenti si toglie»).
FINESTRE_SPECIALI = ((date(2018, 12, 19), date(2019, 2, 26)), (date(2023, 1, 25), date(2023, 3, 14)))

# I nomi dei mercati nella banca dati (controllati l'8 dicembre 2026 sui giorni dal 2014 al 2024; dal febbraio 2022 la CFTC ha accorciato
# alcuni nomi, con gli stessi codici: avviso dell'11 febbraio 2022).
NOMI: dict[str, tuple[str, ...]] = {
    "13874A": ("E-MINI S&P 500 STOCK INDEX", "E-MINI S&P 500"),
    "209742": ("NASDAQ-100 STOCK INDEX (MINI)", "NASDAQ MINI"),
    "124603": ("DOW JONES INDUSTRIAL AVG- x $5", "DJIA x $5"),
    "23977A": ("RUSSELL 2000 MINI INDEX FUTURE",),                       # ICE, fino al 5 giugno 2018
    "239742": ("E-MINI RUSSELL 2000 INDEX", "RUSSELL E-MINI"),           # CME, dal 15 agosto 2017
    "240741": ("NIKKEI STOCK AVERAGE",),                                  # 60 settimane senza rapporto nel 2020-2024
    "244041": ("MSCI EAFE MINI INDEX", "MSCI EAFE"),
    "244042": ("MSCI EMERGING MKTS MINI INDEX", "MSCI EMERGING MKTS INDEX", "MSCI EM INDEX"),
    "088691": ("GOLD",), "084691": ("SILVER",), "076651": ("PLATINUM",), "075651": ("PALLADIUM",),
    "067651": ("CRUDE OIL, LIGHT SWEET", "WTI-PHYSICAL"), "023651": ("NATURAL GAS", "NAT GAS NYME"),
    "111659": ("GASOLINE BLENDSTOCK (RBOB)", "GASOLINE RBOB"), "085692": ("COPPER-GRADE #1", "COPPER- #1"),
    "002602": ("CORN",), "001602": ("WHEAT-SRW",), "005602": ("SOYBEANS",), "080732": ("SUGAR NO. 11",),
    "099741": ("EURO FX",), "097741": ("JAPANESE YEN",), "096742": ("BRITISH POUND STERLING", "BRITISH POUND"),
    "092741": ("SWISS FRANC",), "232741": ("AUSTRALIAN DOLLAR",), "090741": ("CANADIAN DOLLAR",),
}


def url(codici: Sequence[str], dal: date, al: date = FINO) -> str:
    """La richiesta alla banca dati della CFTC: le colonne di `COLONNE` dei `codici`, con il giorno delle posizioni dal `dal` all'`al`
    (mai dopo il 31 dicembre 2024)."""
    al = min(al, FINO)
    elenco = ",".join(f"'{c}'" for c in sorted(set(codici)))
    dove = (f"cftc_contract_market_code in({elenco}) AND report_date_as_yyyy_mm_dd between '{dal.isoformat()}T00:00:00' and "
            f"'{al.isoformat()}T23:59:59'")
    q = {"$select": ",".join(COLONNE), "$where": dove, "$order": "report_date_as_yyyy_mm_dd,cftc_contract_market_code", "$limit": LIMITE}
    return BASE + "?" + urllib.parse.urlencode(q)


def uscita(giorno: date) -> date:
    """Il giorno in cui esce il rapporto delle posizioni di `giorno`: la data vera delle eccezioni (`USCITE_SPECIALI`), altrimenti il
    venerdì della settimana delle posizioni (le posizioni del martedì: tre giorni dopo; quelle di un lunedì di festa: quattro)."""
    return USCITE_SPECIALI.get(giorno, giorno + timedelta(days=4 - giorno.weekday()))


def leggi(contenuto: bytes, codici: Sequence[str] | None = None) -> pd.DataFrame:
    """Le righe della risposta della CFTC (una per mercato e settimana) con le colonne `data`, `codice`, `nome`, i cinque numeri di
    `NUMERI` e `uscita`; **senza niente con il giorno delle posizioni o il giorno dell'uscita dopo il 31 dicembre 2024** (tolto appena
    letto) e senza i rapporti delle settimane delle eccezioni che non hanno la data vera dell'uscita (`FINESTRE_SPECIALI`, contati in
    `attrs["tolte_speciali"]`). Un'intestazione diversa, una data illeggibile, un numero mancante, un mercato due volte nella stessa
    settimana, un nome che non è quello del codice (`NOMI`) o una risposta lunga quanto il limite fermano la lettura."""
    d = pd.read_csv(io.BytesIO(contenuto), dtype=str)
    d.columns = [str(c).strip() for c in d.columns]
    manca = [c for c in COLONNE if c not in d.columns]
    if manca:
        raise ValueError(f"CFTC: mancano le colonne {manca} (intestazione {list(d.columns)[:10]})")
    if len(d) >= LIMITE:
        raise ValueError(f"CFTC: {len(d)} righe, quante il limite della richiesta: la risposta potrebbe essere tagliata")
    d = d[list(COLONNE)].rename(columns=COLONNE)
    giorni = pd.to_datetime(d["data"].str.strip(), errors="coerce")
    if giorni.isna().any():
        raise ValueError(f"CFTC: {int(giorni.isna().sum())} date delle posizioni illeggibili")
    d["data"] = giorni.dt.date
    d["codice"] = d["codice"].str.strip()
    senza_data_vera = [any(a <= g <= b for a, b in FINESTRE_SPECIALI) and g not in USCITE_SPECIALI for g in d["data"]]
    tolte_speciali = int(sum(senza_data_vera))
    d = d[[not x for x in senza_data_vera]].copy()
    d["uscita"] = [uscita(g) for g in d["data"]]
    d = d[[g <= FINO and u <= FINO for g, u in zip(d["data"], d["uscita"])]].copy()      # il periodo chiuso, appena letto
    if codici is not None:
        d = d[d["codice"].isin(set(codici))]
    for c in NUMERI:
        d[c] = pd.to_numeric(d[c].str.replace(",", "", regex=False).str.strip(), errors="coerce")
    if d[list(NUMERI)].isna().any().any():
        raise ValueError("CFTC: numeri mancanti o illeggibili nelle posizioni")
    if d.duplicated(["data", "codice"]).any():
        raise ValueError("CFTC: un mercato due volte nella stessa settimana")
    for c, nomi in NOMI.items():
        nomi_file = {str(x).split(" - ")[0].strip() for x in d.loc[d["codice"] == c, "nome"]}
        strani = sorted(nomi_file - set(nomi))
        if strani:
            raise ValueError(f"CFTC: il codice {c} ha nomi di mercato inattesi {strani} (attesi {list(nomi)})")
    if len(d) and (max(d["data"]) > FINO or max(d["uscita"]) > FINO):
        raise SystemExit("CFTC: restano giorni del periodo chiuso")
    d = d.sort_values(["data", "codice"]).reset_index(drop=True)
    d.attrs["tolte_speciali"] = tolte_speciali
    return d


def rapporti(codici: Sequence[str], dal: date = date(2014, 1, 1), cartella: str | None = None) -> pd.DataFrame:
    """Le righe dei `codici` dal `dal` al 31 dicembre 2024 (`leggi`), dalla cache fuori dal repository o dalla CFTC (nella cache entra
    solo una risposta letta senza errori). `cartella` non si usa (la cartella dei dati è quella di `file_pubblici`)."""
    chiave = zlib.crc32(",".join(sorted(set(codici))).encode()) & 0xFFFFFFFF
    nome = f"legacy_futures_{dal:%Y%m%d}_{FINO:%Y%m%d}_{chiave:08x}.csv"
    return file_pubblici.scarica_e_leggi(url(codici, dal), "cftc", nome, lambda b: leggi(b, codici))
