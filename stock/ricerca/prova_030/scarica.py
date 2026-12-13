"""Prova 30: scarica le quotazioni SIP di Alpaca nelle finestre di 10 secondi e salva un riassunto per cella (un file per giorno).

    python3 -m stock.ricerca.prova_030.scarica sviluppo     # 2016-2024
    python3 -m stock.ricerca.prova_030.scarica chiuso       # 2025-2026 (solo dopo aver scritto la tabella 2016-2024)

Regole: REGOLE.md; scelte: VERIFICA.md. Le chiavi le aggiunge il proxy; nessuna variabile con chiavi. Riprende da dove si è fermato.
Si ferma (senza ripiego su IEX) se SIP viene rifiutato.
"""
from __future__ import annotations

import collections
import datetime as dt
import sys
import threading
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from stock.ricerca.dati_comuni import DATI, FONDI, NEW_YORK, elenco_titoli, universo_mensile
from stock.ricerca.prova_030.griglia import FINESTRE, GRUPPO, GRUPPO_RIDOTTO, MAX_PAGINE, giorni

NY, UTC = ZoneInfo(NEW_YORK), dt.timezone.utc
URL_Q = "https://data.alpaca.markets/v2/stocks/quotes"
URL_B = "https://data.alpaca.markets/v2/stocks/bars"
# codici di condizione scartati (VERIFICA.md punto 1): apertura, chiusura, chiuse, non vincolante, notizie, squilibrio, sospensione
ESCLUSI = set("OCLNDJKPISVXZT")
MAX_SCARTO_REL = 0.05
FINE_MENSILI = "2026-11-30"            # il piano rifiuta i dati SIP recenti (ultimi 15 minuti): l'ultimo mese intero basta per l'universo
LIMITE_MIN = 190                       # il piano concede 200 richieste al minuto
_lock, _ultime = threading.Lock(), collections.deque()


class SipRifiutato(Exception):
    pass


def _get(url: str, par: dict) -> dict:
    """Una richiesta con il passo del limite; sui 429 aspetta."""
    while True:
        with _lock:
            ora = time.time()
            while _ultime and ora - _ultime[0] > 60:
                _ultime.popleft()
            attesa = 0.0 if len(_ultime) < LIMITE_MIN else 60 - (ora - _ultime[0]) + 0.2
            if attesa <= 0:
                _ultime.append(ora)
        if attesa > 0:
            time.sleep(attesa)
            continue
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5)
            continue
        if r.status_code == 429:
            time.sleep(10)
            continue
        if r.status_code in (401, 403, 422) and "sip" in r.text.lower():
            raise SipRifiutato(f"Alpaca rifiuta il flusso SIP ({r.status_code}): {r.text[:200]}")
        if r.status_code >= 500:
            time.sleep(5)
            continue
        r.raise_for_status()
        return r.json()


def prova_sip() -> None:
    """Prima chiamata: una prova su un simbolo. Se SIP è rifiutato lo script si ferma."""
    j = _get(URL_Q, dict(symbols="AAPL", start="2024-01-03T15:30:00Z", end="2024-01-03T15:30:10Z", feed="sip", limit=5))
    if not (j.get("quotes") or {}).get("AAPL"):
        raise SipRifiutato("nessuna quotazione SIP di prova per AAPL")


def quotazioni(simboli: list[str], a: str, b: str) -> dict[str, list[dict]] | None:
    """Tutte le quotazioni SIP fra a e b (UTC, ISO). None se supera il massimo di pagine."""
    ris: dict[str, list[dict]] = collections.defaultdict(list)
    pagina, n = None, 0
    while True:
        par = dict(symbols=",".join(simboli), start=a, end=b, feed="sip", limit=10000)
        if pagina:
            par["page_token"] = pagina
        j = _get(URL_Q, par)
        n += 1
        for s, q in (j.get("quotes") or {}).items():
            ris[s] += q
        pagina = j.get("next_page_token")
        if not pagina:
            return ris
        if n >= MAX_PAGINE:
            return None


def riassumi(q: list[dict]) -> dict:
    """Riassunto di una cella da una lista di quotazioni (ordine VERIFICA.md punto 3)."""
    q = sorted(q, key=lambda x: x["t"])
    bp = np.array([x.get("bp", 0) for x in q], float)
    ap = np.array([x.get("ap", 0) for x in q], float)
    bs = np.array([x.get("bs", 0) for x in q], float)
    asz = np.array([x.get("as", 0) for x in q], float)
    irreg = np.array([bool(set(x.get("c") or []) & ESCLUSI) for x in q], dtype=bool)
    cod = collections.Counter(c for x in q for c in (x.get("c") or []))
    zero = (bp <= 0) | (ap <= 0)
    inv = ~zero & (ap < bp)
    irr = ~zero & ~inv & irreg
    mid = (ap + bp) / 2
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = np.where(mid > 0, (ap - bp) / mid, np.inf)
    alto = ~zero & ~inv & ~irr & (rel > MAX_SCARTO_REL)
    ok = ~(zero | inv | irr | alto)
    r = dict(n_tot=len(q), n_zero=int(zero.sum()), n_inv=int(inv.sum()), n_irreg=int(irr.sum()), n_alto=int(alto.sum()),
             n_valide=int(ok.sum()), codici=";".join(f"{k}:{v}" for k, v in sorted(cod.items())))
    if ok.any():
        half = (ap[ok] - bp[ok]) / (ap[ok] + bp[ok])
        r.update(mezzo_scarto=float(np.median(half)), dim_denaro=float(bs[ok].mean()), dim_lettera=float(asz[ok].mean()),
                 mid=float(np.median(mid[ok])), ultimo_mid=float(mid[ok][-1]))
    return r


def finestra_utc(giorno: str, ora: str, secondi: int) -> tuple[str, str]:
    h, m, s = (int(x) for x in ora.split(":"))
    d = dt.date.fromisoformat(giorno)
    a = dt.datetime(d.year, d.month, d.day, h, m, s, tzinfo=NY).astimezone(UTC)
    b = a + dt.timedelta(seconds=secondi)
    f = "%Y-%m-%dT%H:%M:%SZ"
    return a.strftime(f), b.strftime(f)


def cella(simboli: list[str], giorno: str, ora: str, secondi: int) -> list[dict]:
    """Riassunti delle celle di una finestra per un elenco di simboli (gruppi da 50, poi 10, poi troncata)."""
    a, b = finestra_utc(giorno, ora, secondi)
    righe = []
    for i in range(0, len(simboli), GRUPPO):
        g = simboli[i:i + GRUPPO]
        q = quotazioni(g, a, b)
        if q is not None:
            righe += [dict(simbolo=s, finestra=ora, troncata=0, **riassumi(q.get(s, []))) for s in g]
            continue
        for j in range(0, len(g), GRUPPO_RIDOTTO):
            gg = g[j:j + GRUPPO_RIDOTTO]
            q = quotazioni(gg, a, b)
            if q is not None:
                righe += [dict(simbolo=s, finestra=ora, troncata=0, **riassumi(q.get(s, []))) for s in gg]
            else:
                righe += [dict(simbolo=s, finestra=ora, troncata=1, n_tot=0, n_zero=0, n_inv=0, n_irreg=0, n_alto=0, n_valide=0, codici="")
                          for s in gg]
    return righe


def chiusure(simboli: list[str], giorno: str) -> pd.DataFrame:
    """Chiusura giornaliera SIP non aggiustata (adjustment=raw) del giorno."""
    fine = (dt.date.fromisoformat(giorno) + dt.timedelta(days=1)).isoformat()
    righe = []
    for i in range(0, len(simboli), 100):
        pagina = None
        while True:
            par = dict(symbols=",".join(simboli[i:i + 100]), timeframe="1Day", start=giorno, end=fine, limit=10000,
                       adjustment="raw", feed="sip")
            if pagina:
                par["page_token"] = pagina
            j = _get(URL_B, par)
            for s, bb in (j.get("bars") or {}).items():
                righe += [dict(simbolo=s, chiusura=b["c"]) for b in bb if b["t"][:10] == giorno]
            pagina = j.get("next_page_token")
            if not pagina:
                break
    return pd.DataFrame(righe, columns=["simbolo", "chiusura"])


def universo_giorno(univ: pd.DataFrame, giorno: str) -> list[str]:
    m = pd.Timestamp(giorno).to_period("M").to_timestamp()
    return univ[univ["mese"] == m]["simbolo"].tolist()          # già in ordine di scambi in dollari decrescenti


def scarica_giorno(univ: pd.DataFrame, giorno: str, prefisso: str) -> None:
    f = DATI / f"{prefisso}_cella_{giorno}.csv.gz"
    if f.exists():
        return
    simboli = universo_giorno(univ, giorno)
    if not simboli:
        pd.DataFrame(columns=["simbolo", "finestra"]).to_csv(f, index=False)   # giorno senza universo: vuoto, si conta
        return
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:            # il tempo è fatto di attese di rete: 8 richieste insieme, sotto il limite del piano
        pezzi = list(ex.map(lambda p: cella(p[2], giorno, p[0], p[1]),
                            [(ora, sec, simboli[i:i + GRUPPO]) for ora, sec in FINESTRE for i in range(0, len(simboli), GRUPPO)]))
    righe = [r for p in pezzi for r in p]
    d = pd.DataFrame(righe)
    d["giorno"] = giorno
    ch = chiusure(simboli, giorno)
    ch.to_csv(DATI / f"{prefisso}_chiusura_{giorno}.csv.gz", index=False)
    d.to_csv(f, index=False)


# ------------------------------------------------------------------ prezzi non aggiustati del mese prima (fasce per prezzo)
def barre_mensili(simboli: list[str], inizio: str, fine: str, aggiustamento: str) -> pd.DataFrame:
    righe = []
    for i in range(0, len(simboli), 100):
        pagina = None
        while True:
            par = dict(symbols=",".join(simboli[i:i + 100]), timeframe="1Month", start=inizio, end=fine, limit=10000,
                       adjustment=aggiustamento, feed="sip")
            if pagina:
                par["page_token"] = pagina
            try:
                j = _get(URL_B, par)
            except requests.HTTPError:          # un simbolo che Alpaca non accetta: si prova uno alla volta
                j = {"bars": {}}
                for s in simboli[i:i + 100]:
                    try:
                        jj = _get(URL_B, {**par, "symbols": s})
                        j["bars"].update(jj.get("bars") or {})
                    except requests.HTTPError:
                        pass
            for s, bb in (j.get("bars") or {}).items():
                righe += [dict(simbolo=s, ora=b["t"], Open=b["o"], Close=b["c"], Volume=b["v"], PrezzoMedio=b.get("vw")) for b in bb]
            pagina = j.get("next_page_token")
            if not pagina:
                break
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(NEW_YORK).dt.tz_localize(None)
    return d


def prezzi_mese_prima(simboli: list[str], inizio: str, fine: str, nome: str) -> pd.DataFrame:
    f = DATI / nome
    if f.exists():
        return pd.read_csv(f, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False)
    d = barre_mensili(sorted(simboli), inizio, fine, "raw")
    d["mese"] = d["ora"].dt.to_period("M").dt.to_timestamp() + pd.offsets.MonthBegin(1)     # il mese in cui vale (M-1 -> M)
    d = d[["simbolo", "mese", "Close"]].rename(columns={"Close": "prezzo_raw_mese_prima"})
    d.to_csv(f, index=False)
    return d


# ------------------------------------------------------------------ universo dal 2025 (stessa regola di dati_comuni.universo_mensile)
def universo_chiuso(n: int = 500, prezzo_minimo: float = 5.0) -> pd.DataFrame:
    f = DATI / "p30_chiuso_universo.csv"
    if f.exists():
        return pd.read_csv(f, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False)
    import re
    simboli = [s for s in elenco_titoli()["simbolo"] if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s)]
    d = barre_mensili(simboli, "2024-12-01", FINE_MENSILI, "all")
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
    u = u[u["mese"] >= "2025-01-01"]
    u.to_csv(f, index=False)
    return u


def calendario_chiuso() -> list[str]:
    """Giorni da scaricare dal 1° gennaio 2025: il conteggio dei giorni di borsa continua da SPY.csv (n. 1, 21, 41, ...)."""
    spy = pd.read_csv(DATI / "SPY.csv", usecols=["Date"])["Date"].astype(str)
    spy = spy[spy >= "2016-01-04"]
    n0 = len(spy)                                                 # giorni di borsa contati fino al 31/12/2024
    f = DATI / "p30_chiuso_calendario.csv"
    if f.exists():
        cal = pd.read_csv(f)["data"].astype(str).tolist()
    else:
        ieri = (dt.date.today() - dt.timedelta(days=2)).isoformat()    # solo giorni con quotazioni già pubblicate
        j = _get(URL_B, dict(symbols="SPY", timeframe="1Day", start="2025-01-01", end=ieri, limit=10000, adjustment="raw", feed="sip"))
        cal = [b["t"][:10] for b in j["bars"]["SPY"]]
        pd.DataFrame({"data": cal}).to_csv(f, index=False)
    return [d for k, d in enumerate(cal, start=n0) if k % 20 == 0]


def main(modo: str) -> None:
    prova_sip()
    DATI.mkdir(exist_ok=True)
    if modo == "sviluppo":
        gg, _ = giorni()
        univ = universo_mensile(500)
        prezzi_mese_prima(sorted(univ["simbolo"].unique()), "2015-12-01", "2024-12-31", "p30_prezzi_raw.csv")
        prefisso = "p30"
    else:
        gg = calendario_chiuso()
        univ = universo_chiuso()
        prezzi_mese_prima(sorted(univ["simbolo"].unique()), "2024-12-01", FINE_MENSILI, "p30_chiuso_prezzi_raw.csv")
        prefisso = "p30_chiuso"
    for i, g in enumerate(gg, 1):
        scarica_giorno(univ, g, prefisso)
        print(f"{modo}: giorno {i}/{len(gg)} {g}", flush=True)
    print("fine", modo, len(gg), "giorni", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
