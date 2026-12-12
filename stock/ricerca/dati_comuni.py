"""I dati comuni delle prove delle azioni (12 dicembre 2026). Tutto passa da vault.taglia(): niente dopo il 31 dicembre 2024.

    from stock.ricerca.dati_comuni import FONDI, giornalieri_yahoo, barre_alpaca
    px = giornalieri_yahoo(FONDI)                       # {simbolo: DataFrame Open High Low Close AdjClose Volume}, dal 1999
    m = barre_alpaca("SPY", "1Min", "2016-01-01", "2016-02-01")   # barre al minuto, ora di New York

I dati scaricati restano in stock/ricerca/dati/ (ignorati da git). Le chiavi di Alpaca non stanno qui né in nessuna variabile: le
aggiunge il proxy dell'ambiente alle richieste verso data.alpaca.markets.
"""
from __future__ import annotations

import re
import time
from pathlib import Path

import pandas as pd

try:
    from . import vault
except ImportError:  # lanciato come script dalla cartella
    import vault  # type: ignore

DATI = Path(__file__).with_name("dati")
SETTORI = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]   # i 9 fondi settoriali SPDR nati il 16 dicembre 1998
INDICI = ["SPY", "QQQ", "IWM", "DIA"]
FONDI = SETTORI + INDICI
INIZIO_YAHOO = "1999-01-04"
NEW_YORK = "America/New_York"


def giornalieri_yahoo(simboli: list[str], inizio: str = INIZIO_YAHOO) -> dict[str, pd.DataFrame]:
    """Prezzi giornalieri Yahoo (auto_adjust=False), con AdjOpen = Open × AdjClose/Close. Tagliati al periodo di sviluppo."""
    import yfinance as yf

    DATI.mkdir(exist_ok=True)
    fuori: dict[str, pd.DataFrame] = {}
    for s in simboli:
        f = DATI / f"yahoo_{s}.csv"
        if f.exists():
            d = pd.read_csv(f, index_col=0, parse_dates=True)
        else:
            d = yf.download(s, start=inizio, end="2025-01-01", progress=False, auto_adjust=False)
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            d = d.rename(columns={"Adj Close": "AdjClose"})
            d = vault.taglia(d)
            d.to_csv(f)
        d = vault.taglia(d)
        d["AdjOpen"] = d["Open"] * d["AdjClose"] / d["Close"]
        fuori[s] = d
    return fuori


def barre_alpaca(simbolo: str, intervallo: str, inizio: str, fine: str, aggiustamento: str = "all") -> pd.DataFrame:
    """Barre di Alpaca (tutte le borse) fra inizio e fine (date ISO), indice in ora di New York. Fine tagliata al 31/12/2024."""
    import requests

    fine = min(pd.Timestamp(fine), vault.FINE_SVILUPPO + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    DATI.mkdir(exist_ok=True)
    f = DATI / f"alpaca_{simbolo}_{intervallo}_{inizio}_{fine}_{aggiustamento}.csv.gz"
    if f.exists():
        return vault.taglia(_leggi(f))
    righe, pagina = [], None
    while True:
        par = {"symbols": simbolo, "timeframe": intervallo, "start": inizio, "end": fine, "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(3)
            continue
        r.raise_for_status()
        j = r.json()
        righe += (j.get("bars") or {}).get(simbolo, [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    if not righe:
        return pd.DataFrame()
    d = pd.DataFrame(righe).rename(columns={"t": "ora", "o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume",
                                            "n": "Scambi", "vw": "PrezzoMedio"})
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(NEW_YORK)
    d = d.set_index("ora").sort_index()
    d = d[d.index.tz_localize(None).normalize() <= vault.FINE_SVILUPPO]
    d.to_csv(f)
    return d


def _leggi(f: Path) -> pd.DataFrame:
    d = pd.read_csv(f, index_col=0)
    d.index = pd.to_datetime(d.index, utc=True).tz_convert(NEW_YORK)
    return d


# ------------------------------------------------------------------ l'universo delle azioni singole (12 dicembre 2026)
BORSE = ("NYSE", "NASDAQ", "AMEX")
PAGINA_ALPACA = "https://paper-api.alpaca.markets/v2/assets"


def elenco_titoli() -> pd.DataFrame:
    """Tutti i titoli di Alpaca sulle borse NYSE, NASDAQ e AMEX, attivi e non più attivi (anche usciti dalla borsa)."""
    import requests

    DATI.mkdir(exist_ok=True)
    f = DATI / "titoli_alpaca.csv"
    if f.exists():
        return pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False)  # il simbolo «NAN» non è un buco
    righe = []
    for stato in ("active", "inactive"):
        r = requests.get(PAGINA_ALPACA, params={"status": stato, "asset_class": "us_equity"}, timeout=60)
        r.raise_for_status()
        for a in r.json():
            if a.get("exchange") in BORSE:
                righe.append({"simbolo": a["symbol"], "borsa": a["exchange"], "stato": stato, "nome": a.get("name", ""),
                              "vendibile_scoperto": a.get("shortable"), "facile_prestito": a.get("easy_to_borrow")})
    d = pd.DataFrame(righe).drop_duplicates("simbolo")
    d.to_csv(f, index=False)
    return d


def _barre_molti(simboli: list[str], intervallo: str, inizio: str, fine: str) -> list[dict]:
    import requests

    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": intervallo, "start": inizio, "end": fine, "limit": 10000,
               "adjustment": "all", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(5)
            continue
        if r.status_code == 400 and not pagina:
            # un simbolo che Alpaca non accetta (per esempio i diritti «032CVR011»): si divide il gruppo e si salta solo lui
            if len(simboli) == 1:
                return []
            meta = len(simboli) // 2
            return (_barre_molti(simboli[:meta], intervallo, inizio, fine)
                    + _barre_molti(simboli[meta:], intervallo, inizio, fine))
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for b in bb:
                righe.append({"simbolo": s, "ora": b["t"], "Open": b["o"], "High": b["h"], "Low": b["l"], "Close": b["c"],
                              "Volume": b["v"], "PrezzoMedio": b.get("vw")})
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def mensili_tutti(inizio: str = "2016-01-01", fine: str = "2024-12-31") -> pd.DataFrame:
    """Barre mensili di tutti i titoli dell'elenco (per scegliere l'universo per scambi in dollari)."""
    DATI.mkdir(exist_ok=True)
    f = DATI / "mensili_tutti.csv.gz"
    if f.exists():
        return pd.read_csv(f, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    # solo i simboli di forma normale (azioni e classi come BRK.B); fuori diritti, privilegiate «.PR», codici numerici
    simboli = [s for s in elenco_titoli()["simbolo"] if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s)]
    righe = []
    for i in range(0, len(simboli), 100):
        righe += _barre_molti(simboli[i:i + 100], "1Month", inizio, fine)
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_localize(None)
    d = d[d["ora"] <= vault.FINE_SVILUPPO]
    d.to_csv(f, index=False)
    return d


def universo_mensile(n: int = 500, prezzo_minimo: float = 5.0) -> pd.DataFrame:
    """Per ogni mese M, le n azioni con più scambi in dollari nel mese PRIMA (M−1), prezzo di chiusura di M−1 almeno 5 $.
    Scelte solo con dati già noti all'inizio del mese: niente sguardo nel futuro. Colonne: mese (primo giorno), simbolo."""
    d = mensili_tutti()
    # solo azioni: fuori i fondi quotati (QQQ, SPY, i fondi a leva...), riconosciuti dal nome nell'elenco di Alpaca
    nomi = elenco_titoli().set_index("simbolo")["nome"].astype(str)
    fondi = nomi[nomi.str.contains(r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|"
                                   r"Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b", case=False,
                                   regex=True)].index
    d = d[~d["simbolo"].isin(set(fondi) | set(FONDI))].copy()
    d["dollari"] = d["Volume"] * d["PrezzoMedio"].fillna(d["Close"])
    d["mese"] = d["ora"].dt.to_period("M")
    d = d[d["Close"] >= prezzo_minimo]
    scelte = []
    for m, g in d.groupby("mese"):
        top = g.nlargest(n, "dollari")["simbolo"]
        scelte.append(pd.DataFrame({"mese": (m + 1).to_timestamp(), "simbolo": top.values}))
    u = pd.concat(scelte)
    return u[u["mese"] <= vault.FINE_SVILUPPO]


def giornalieri_universo(n: int = 500) -> pd.DataFrame:
    """Barre giornaliere (aggiustate) di tutti i simboli entrati almeno una volta nell'universo, 2016-2024, formato lungo."""
    f = DATI / f"giornalieri_universo_{n}.csv.gz"
    if f.exists():
        return pd.read_csv(f, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]})
    simboli = sorted(universo_mensile(n)["simbolo"].unique())
    righe = []
    for i in range(0, len(simboli), 50):
        righe += _barre_molti(simboli[i:i + 50], "1Day", "2016-01-01", "2024-12-31")
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(NEW_YORK).dt.tz_localize(None).dt.normalize()
    d = d[d["ora"] <= vault.FINE_SVILUPPO]
    d.to_csv(f, index=False)
    return d
