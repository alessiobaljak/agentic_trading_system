"""Prova 321: parti comuni (lettura dell'elenco dei divieti, esclusioni per nome, richieste ad Alpaca con ripresa). Niente dopo il 31/12/2024."""
import csv, io, re, time
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.prova_280.nomi import fondo

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p321"
P = Path(__file__).parent
URL = "https://data.alpaca.markets"
ULTIMA = [0.0]
PASSO = 1.6                                   # secondi fra due richieste: meno di 40 al minuto
NON_ORD = re.compile(r"\b(WARRANTS?|WRNTS?|WTS?|RIGHTS?|RTS|UNITS?|UTS|PFD|PRF|PREF|PREFERRED|PERP|PERPETUAL|NOTES?|NTS|DEBENTURES?|CONV|CUMULATIVE|SUBORD\w*)\b", re.I)


def sedute():
    g = pd.to_datetime(pd.read_csv(DATI / "SPY.csv", usecols=["Date"]).Date)
    return list(g[(g >= "2016-01-01") & (g <= "2024-12-31")])


def leggi_elenco(giorno):
    """DataFrame sym, nome, t (ora dello scatto) del file di quel giorno, oppure None se il file non c'è."""
    f = D / "elenco" / f"{giorno:%Y%m%d}.txt"
    if not f.exists():
        return None
    R = []
    for x in csv.reader(io.StringIO(f.read_text().lstrip("\ufeff"))):
        if len(x) >= 4 and x[0] != "Symbol":
            R.append((x[0].strip(), ",".join(x[1:-2]).strip(), x[-1].strip()))
    d = pd.DataFrame(R, columns=["sym", "nome", "t"])
    d["t"] = pd.to_datetime(d.t, format="%m/%d/%Y %I:%M:%S %p", errors="coerce")
    return d


@lru_cache(maxsize=1)
def nomi_alpaca():
    return pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()


def motivo_fuori(sym, nome):
    """'' se il titolo è un'azione ordinaria, altrimenti il motivo dell'esclusione (fondo, non_ordinaria, simbolo)."""
    if not re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", sym):
        return "simbolo"
    if NON_ORD.search(nome):
        return "non_ordinaria"
    if len(sym) == 5 and sym[-1] in "WRU":
        return "non_ordinaria"
    if len(sym) == 5 and sym[-1] in "PONMZ" and not re.search(r"common|class|\bcl\b|ordinary", nome, re.I):
        return "non_ordinaria"
    if fondo(nome) or sym in fondi_propri():
        return "fondo"
    return ""


@lru_cache(maxsize=1)
def fondi_propri():
    f = P / "fondi_a_mano.csv"
    return set(pd.read_csv(f).simbolo) if f.exists() else set()


@lru_cache(maxsize=1)
def ordinarie_a_mano():
    f = P / "ordinarie_a_mano.csv"
    return set(pd.read_csv(f).simbolo) if f.exists() else set()


def chiedi(percorso, par):
    for k in range(80):
        time.sleep(max(0, PASSO - (time.time() - ULTIMA[0])))
        ULTIMA[0] = time.time()
        try:
            r = requests.get(URL + percorso, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 + k); continue
        raise ValueError(f"{r.status_code} {r.text[:120]}")
    raise RuntimeError("troppi tentativi")


def pagine(percorso, simboli, par, chiave):
    """[(simbolo, riga)] di tutte le pagine; un simbolo rifiutato si isola dividendo la lista."""
    R, tok = [], None
    while True:
        try:
            j = chiedi(percorso, {**par, "symbols": ",".join(simboli), "limit": 10000, **({"page_token": tok} if tok else {})})
        except ValueError:
            if len(simboli) == 1:
                print("rifiutato", simboli[0], flush=True); return []
            m = len(simboli) // 2
            return pagine(percorso, simboli[:m], par, chiave) + pagine(percorso, simboli[m:], par, chiave)
        for s, L in (j.get(chiave) or {}).items():
            R += [(s, x) for x in L]
        tok = j.get("next_page_token")
        if not tok:
            return R


def utc(giorno, ora):
    return pd.Timestamp(f"{giorno:%Y-%m-%d} {ora}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
