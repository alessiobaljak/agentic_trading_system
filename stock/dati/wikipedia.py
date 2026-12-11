"""Le visite alle pagine della Wikipedia inglese delle aziende (scheda I145 del banco di prova, `stock/prove/banco/SCHEDA_I145.md`).

* **Le pagine** (una volta per lancio, la tabella «di oggi», come dice la scheda): un'interrogazione SPARQL gratuita a Wikidata
  (`https://query.wikidata.org/sparql`) con tutti gli elementi che hanno il simbolo di borsa (P249) sulla borsa (P414) NYSE (Q13677) o
  Nasdaq (Q82059), come qualificatore della borsa o come proprietà diretta, e la loro pagina della Wikipedia inglese (sitelink «enwiki»).
  La tabella si tiene nella cartella dei dati, **fuori dal repository**, con la data della lettura (scritta nei risultati).
* **Le visite** di ogni pagina, giorno per giorno: l'interfaccia di Wikimedia
  `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/<pagina>/daily/<inizio>/<fine>`, senza
  chiave, dal 1° luglio 2015 al 31 dicembre 2024 (mai il periodo chiuso: dal 2025 non si chiede niente e un controllo lo verifica); una
  pagina per richiesta, tenuta nella cartella dei dati. Un giorno che la risposta non ha vale zero visite (il servizio dà solo i giorni che
  hanno una riga); una pagina senza dati (risposta vuota o 404) vale zero visite.

**Verifiche dell'8 dicembre 2026** (richieste leggere, niente dati nel repository):

* Wikidata risponde con il User-Agent generico: 4.150 righe (3.935 simboli) per NYSE e Nasdaq in meno di 2 secondi; AAPL → «Apple_Inc.»,
  MMM → «3M», FB e META → «Meta_Platforms» (il simbolo vecchio resta), BRK.B e BF.B con il punto, GOOG e GOOGL → due pagine («Google» e
  «Alphabet_Inc.»: per la scheda nessun segnale).
* **L'interfaccia delle visite ha risposto 429** («You are making too many requests to the API») già alla prima richiesta da questa
  macchina, con il User-Agent generico. Le regole di Wikimedia del 2026 (pagina «Wikimedia APIs/Rate limits», letta l'8 dicembre) danno
  **10 richieste al minuto** a chi non mette un contatto (un indirizzo o un URL) nel User-Agent, 200 a chi lo mette. La forma della
  risposta è verificata sul codice del servizio (GitLab di Wikimedia, `repos/generated-data-platform/aqs/pageviews`,
  `entities/per_article.go`): `{"items": [{"project", "article", "granularity", "timestamp": "AAAAMMGGHH", "access", "agent", "views"}]}`,
  solo le righe che esistono. Questo caricatore resta sotto il limite (una richiesta ogni 6,5 secondi, circa 70 minuti per 650 pagine) e
  rispetta l'attesa che Wikimedia chiede (`Retry-After`). **Se Wikimedia rifiuta anche così**, il calcolo si ferma: come dice la scheda,
  si chiede al proprietario un contatto per il User-Agent (che non va scritto in un file).

    from stock.dati import wikipedia
    tab = wikipedia.pagine()                          # simbolo, elemento, borsa, pagina (e la data della lettura in attrs)
    wikipedia.visite("Apple_Inc.")                    # giorno → visite (persone, tutti gli accessi)
    v, info = wikipedia.tabella_visite(["AAPL", "MMM"])
"""
from __future__ import annotations

import hashlib
import io
import json
import time
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote, unquote

import pandas as pd
import requests

from stock.dati.archivio import cartella_dati

SPARQL = "https://query.wikidata.org/sparql"
VISITE = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{pagina}/daily/{dal:%Y%m%d}"
          "/{al:%Y%m%d}")
UA = {"User-Agent": "stock-research (dati pubblici)"}       # generico, senza dati personali (la scheda I145, come `file_pubblici.py`)
NYSE, NASDAQ = "Q13677", "Q82059"
BORSE = {NYSE: "NYSE", NASDAQ: "Nasdaq"}
DAL, AL = date(2015, 7, 1), date(2024, 12, 31)              # i dati per pagina partono il 1° luglio 2015; dal 2025 è il periodo chiuso
PAUSA = 6.5                                                 # secondi fra due richieste: sotto le 10 al minuto di chi non ha un contatto
TENTATIVI = 6
ATTESA_429 = 60.0                                           # senza `Retry-After`, un minuto
WIKI = "https://en.wikipedia.org/wiki/"
QUERY = f"""SELECT ?item ?ticker ?exch ?article WHERE {{
  VALUES ?exch {{ wd:{NYSE} wd:{NASDAQ} }}
  {{ ?item p:P414 ?st . ?st ps:P414 ?exch ; pq:P249 ?ticker . }}
  UNION
  {{ ?item wdt:P414 ?exch ; wdt:P249 ?ticker . }}
  OPTIONAL {{ ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> . }}
}}"""
COLONNE = ("simbolo", "elemento", "borsa", "pagina")
_ULTIMA = [0.0]                                              # l'ora (monotona) dell'ultima richiesta all'interfaccia delle visite


class Rifiutato(SystemExit):
    """Wikimedia rifiuta le richieste (429 dopo tutti i tentativi): la scheda dice di chiedere al proprietario un contatto."""


def cartella(sotto: str = "", radice=None) -> Path:
    p = cartella_dati(radice) / "wikipedia" / sotto if sotto else cartella_dati(radice) / "wikipedia"
    p.mkdir(parents=True, exist_ok=True)
    return p


# --- le pagine (Wikidata) -------------------------------------------------------------------------------------------------------------
def titolo_dalla_url(url: str) -> str:
    """Il titolo della pagina dall'indirizzo del sitelink («https://en.wikipedia.org/wiki/AT%26T» → «AT&T»), con i trattini bassi."""
    if not url.startswith(WIKI):
        return ""
    return unquote(url[len(WIKI):]).replace(" ", "_")


def leggi_pagine(contenuto: bytes) -> pd.DataFrame:
    """La risposta di Wikidata (JSON dei risultati SPARQL) nella tabella simbolo, elemento, borsa, pagina (vuota senza la pagina inglese);
    una risposta senza le colonne attese ferma la lettura."""
    j = json.loads(contenuto)
    if set(j.get("head", {}).get("vars", [])) != {"item", "ticker", "exch", "article"}:
        raise ValueError("Wikidata: la risposta non ha le colonne item, ticker, exch, article")
    righe = []
    for b in j["results"]["bindings"]:
        elemento = b["item"]["value"].rsplit("/", 1)[-1]
        borsa = BORSE.get(b["exch"]["value"].rsplit("/", 1)[-1], "")
        pagina = titolo_dalla_url(b["article"]["value"]) if "article" in b else ""
        righe.append((b["ticker"]["value"].strip(), elemento, borsa, pagina))
    t = pd.DataFrame(righe, columns=list(COLONNE)).drop_duplicates()
    return t.sort_values(list(COLONNE), kind="stable").reset_index(drop=True)


def pagine(radice=None, contenuto: bytes | None = None) -> pd.DataFrame:
    """La tabella delle pagine: dalla cartella dei dati se c'è (con la data della lettura), altrimenti da Wikidata (una richiesta), tenuta
    solo dopo che si legge senza errori. `attrs["letto"]`: la data della lettura (la tabella «di oggi» della scheda)."""
    p = cartella(radice=radice) / "pagine.csv.gz"
    if p.exists():
        t = pd.read_csv(p, dtype=str, keep_default_na=False)
        letto = t["letto"].iloc[0] if len(t) else ""
        t = t[list(COLONNE)]
        t.attrs["letto"] = letto
        return t
    if contenuto is None:
        contenuto = _chiedi(SPARQL, {"query": QUERY, "format": "json"}, {**UA, "Accept": "application/sparql-results+json"})
    t = leggi_pagine(contenuto)
    letto = datetime.now(UTC).date().isoformat()
    t.assign(letto=letto).to_csv(p, index=False, compression="gzip")
    t.attrs["letto"] = letto
    return t


def pagina_per_simbolo(tab: pd.DataFrame, simboli: Iterable[str]) -> tuple[dict[str, str], Counter]:
    """Per ogni simbolo la sua pagina, se ne ha **una sola** (fra gli elementi con quel simbolo su NYSE o Nasdaq); senza pagina, o con più
    di una, niente (la scheda) e si conta. Le pagine che rimandano a un'altra non si sommano: conta il titolo del sitelink."""
    per = {s: set(g["pagina"]) - {""} for s, g in tab.groupby("simbolo")} if len(tab) else {}
    out, conti = {}, Counter({"una pagina": 0, "senza pagina": 0, "più di una pagina": 0})
    for s in sorted(set(simboli)):
        v = per.get(s, set())
        if len(v) == 1:
            out[s] = next(iter(v))
            conti["una pagina"] += 1
        else:
            conti["senza pagina" if not v else "più di una pagina"] += 1
    return out, conti


# --- le visite (Wikimedia) ----------------------------------------------------------------------------------------------------------
def leggi_visite(contenuto: bytes) -> pd.Series:
    """La risposta di Wikimedia per una pagina: giorno (data) → visite; solo fino al 31 dicembre 2024 (il resto si toglie appena letto)."""
    j = json.loads(contenuto)
    if "items" not in j:
        raise ValueError("Wikimedia: la risposta non ha «items»")
    v = {}
    for x in j["items"]:
        g = datetime.strptime(str(x["timestamp"])[:8], "%Y%m%d").date()
        if g <= AL:
            v[g] = v.get(g, 0) + int(x["views"])
    s = pd.Series(v, dtype="int64").sort_index()
    s.index = pd.Index(list(s.index), dtype=object)
    return s


def _file_visite(pagina: str, radice=None) -> Path:
    return cartella("visite", radice) / f"{hashlib.sha1(pagina.encode()).hexdigest()[:24]}.csv.gz"


def _aspetta() -> None:
    passato = time.monotonic() - _ULTIMA[0]
    if passato < PAUSA:
        time.sleep(PAUSA - passato)
    _ULTIMA[0] = time.monotonic()


def _chiedi(url: str, parametri: Mapping | None = None, intestazioni: Mapping | None = None, a_passo: bool = False,
            vuoto_se_404: bool = False) -> bytes | None:
    """Una richiesta con i tentativi: 429 aspetta quello che dice `Retry-After` (o un minuto); gli errori della rete e del servizio
    aspettano sempre di più. Dopo tutti i tentativi il programma si ferma (con 429: `Rifiutato`). Con `vuoto_se_404` un 404 è «niente»."""
    ultimo, rifiuti = "", 0
    for n in range(TENTATIVI):
        if a_passo:
            _aspetta()
        try:
            r = requests.get(url, params=parametri, headers=dict(intestazioni or UA), timeout=120)
        except requests.RequestException as e:
            ultimo = f"{type(e).__name__}"
            time.sleep(2 ** (n + 1))
            continue
        if r.status_code == 200:
            return r.content
        if r.status_code == 404 and vuoto_se_404:
            return None
        ultimo = f"risposta {r.status_code}"
        if r.status_code == 429:
            rifiuti += 1
            try:
                attesa = float(r.headers.get("Retry-After", ATTESA_429))
            except ValueError:
                attesa = ATTESA_429
            time.sleep(min(max(attesa, 1.0), 600.0))
            continue
        time.sleep(2 ** (n + 1))
    if rifiuti == TENTATIVI:
        raise Rifiutato(f"Wikimedia rifiuta le richieste con il User-Agent generico ({TENTATIVI} risposte 429 di fila su {url[:90]}): "
                        "come dice la scheda I145, serve un contatto per il User-Agent, da chiedere al proprietario (le regole di "
                        "Wikimedia del 2026: un indirizzo o un URL). Il calcolo non va avanti senza le visite.")
    raise SystemExit(f"wikipedia: {url[:90]} non risponde dopo {TENTATIVI} prove ({ultimo}). Rilanciare il lavoro: le pagine già lette "
                     "restano nella cartella dei dati.")


def visite(pagina: str, radice=None) -> pd.Series:
    """Le visite giornaliere della pagina (persone, tutti gli accessi) dal 1° luglio 2015 al 31 dicembre 2024: dalla cartella dei dati se
    ci sono, altrimenti da Wikimedia (una richiesta, al passo di `PAUSA`) e tenute; i giorni senza riga non ci sono (valgono zero)."""
    f = _file_visite(pagina, radice)
    if f.exists():
        d = pd.read_csv(f, dtype={"giorno": str, "visite": "int64"})
        return pd.Series(d["visite"].to_numpy(), index=pd.Index([date.fromisoformat(x) for x in d["giorno"]], dtype=object),
                         dtype="int64")
    url = VISITE.format(pagina=quote(pagina, safe=""), dal=DAL, al=AL)
    contenuto = _chiedi(url, a_passo=True, vuoto_se_404=True)
    s = leggi_visite(contenuto) if contenuto else pd.Series(dtype="int64")
    pd.DataFrame({"pagina": pagina, "giorno": [g.isoformat() for g in s.index], "visite": s.to_numpy()}).to_csv(
        f, index=False, compression="gzip")
    return s


def tabella_visite(simboli: Iterable[str], radice=None, tab: pd.DataFrame | None = None,
                   leggi: Callable[[str], pd.Series] | None = None) -> tuple[pd.DataFrame, dict]:
    """Le visite giornaliere dei simboli con una pagina sola: righe = i giorni dal 1° luglio 2015 al 31 dicembre 2024 (tutti, zero dove la
    risposta non ha il giorno), colonne = i simboli; **nell'indice l'ora in cui il giorno è pubblico**, la mezzanotte in tempo
    universale del giorno dopo (la scheda: le visite di un giorno sono complete allora). Con le righe del conteggio per i risultati."""
    tab = pagine(radice) if tab is None else tab
    leggi = leggi or (lambda pg: visite(pg, radice))
    per, conti = pagina_per_simbolo(tab, simboli)
    giorni = [DAL + timedelta(days=k) for k in range((AL - DAL).days + 1)]
    idx = pd.Index(giorni, dtype=object)
    colonne, lette = {}, {}
    for s in sorted(per):
        pg = per[s]
        if pg not in lette:
            lette[pg] = leggi(pg)
        colonne[s] = lette[pg].reindex(idx).fillna(0).astype("int64").to_numpy()
    v = pd.DataFrame(colonne, index=pd.DatetimeIndex([pd.Timestamp(g) + pd.Timedelta(days=1) for g in giorni], tz="UTC", name="pubblico"))
    if len(v) and v.index.max() > pd.Timestamp(AL + timedelta(days=1), tz="UTC"):
        raise SystemExit("wikipedia: un giorno del periodo chiuso è rimasto (non si usa)")
    vuote = sum(1 for x in lette.values() if x.empty)
    info = {"letto": tab.attrs.get("letto", ""), "righe di Wikidata": len(tab), **dict(conti), "pagine lette": len(lette),
            "pagine senza visite": vuote}
    return v, info


def tabella_da_csv(testo: str) -> pd.DataFrame:
    """Per i test e le prove a mano: una tabella delle pagine scritta come CSV (simbolo, elemento, borsa, pagina)."""
    return pd.read_csv(io.StringIO(testo), dtype=str, keep_default_na=False)[list(COLONNE)]
