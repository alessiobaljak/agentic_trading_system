"""LO STORICO DEI PERPETUI DI BYBIT, SCARICATO DALLA MACCHINA (18 dicembre 2026).

Il proprietario: «prepara il comando per scaricare Bybit dalla macchina». Da qui l'interfaccia di Bybit risponde 403
(«configured to block access from your country»: la sessione esce dagli Stati Uniti); la macchina è in Germania.
L'archivio pubblico (public.bybit.com) invece risponde anche da qui, ma ha solo gli scambi uno per uno, non il
funding.

Cosa scarica, per ogni perpetuo in USDT mai quotato (anche i tolti: la lista viene dall'interfaccia, con gli stati
«Closed» e «PreLaunch», e dalle cartelle dell'archivio pubblico, che tengono anche le monete tolte):

* ``funding``: ogni pagamento del funding (ora, tasso);
* ``candele``: le candele di un giorno (apertura, massimo, minimo, chiusura, volume, controvalore in USDT);
* ``oi``: l'open interest di ogni giorno;
* ``rapporto``: la quota di conti in acquisto e in vendita di ogni giorno.

Solo richieste pubbliche, senza chiavi; nessuna variabile d'ambiente letta; non tocca il bot né gli ordini. Lavora in
``.cache/bybit/`` (ignorata da git), si ferma con meno di 2 GB liberi sul disco e si può interrompere: rilanciato, riprende dalle monete che mancano. Solo alla
fine scrive in ``ops/results/bybit/`` un file compresso per dato e per anno e ``LEGGIMI.md``: l'agente della macchina
li committa al giro dopo. Gli anni 2025 e 2026 sono il periodo chiuso (``research/VAULT.md``): file separati, che un
programma apre solo con ``research/src/vault.py``.

Uso (sulla macchina, voci della lista bianca in ``ops/allowlist.example``):

    python -m research.bybit.scarica_bybit               # tutto (in sottofondo: 2-4 ore)
    python -m research.bybit.scarica_bybit --solo-prova  # solo BTCUSDT, senza scrivere niente: Bybit risponde?
    python -m research.bybit.scarica_bybit --esito       # a che punto è
"""
from __future__ import annotations

import argparse
import csv
import fcntl
import gzip
import io
import json
import os
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(RADICE, ".cache", "bybit")
USCITA = os.path.join(RADICE, "ops", "results", "bybit")
API = "https://api.bybit.com"
ARCHIVIO = "https://public.bybit.com/trading/"
INIZIO_MS = int(datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)   # i perpetui in USDT dal marzo 2020
GIORNO_MS = 86_400_000
PAUSA_S = 0.06          # circa 15 richieste al secondo: il limite pubblico di Bybit è 600 ogni 5 secondi
TENTATIVI = 6
DISCO_MINIMO = 2_000_000_000   # byte liberi sotto i quali ci si ferma: il disco pieno ferma anche il bot (C360, C377)
SIMBOLO = re.compile(r"^[0-9A-Z]{1,40}USDT$")   # il nome diventa un nome di file: niente altro passa (C380)

#: dato -> colonne dopo «simbolo» e «ts» (millisecondi UTC)
DATI = {
    "funding": ["tasso"],
    "candele": ["apertura", "massimo", "minimo", "chiusura", "volume", "controvalore"],
    "oi": ["open_interest"],
    "rapporto": ["quota_acquisto", "quota_vendita"],
}


class Bloccato(Exception):
    """Bybit rifiuta il paese da cui esce la richiesta: inutile continuare."""


class ErroreApi(Exception):
    """Bybit ha risposto, ma con un errore (per esempio una moneta che l'interfaccia non conosce più)."""


class ErroreRete(Exception):
    """Nessuna risposta valida dopo tutti i tentativi: la moneta si riprova al prossimo lancio."""


# ---------------------------------------------------------------------------------------------------- rete
def _leggi(url: str, timeout: float = 25.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "ricerca-storico/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as risp:
        return risp.read()


def prendi_http(percorso: str, parametri: dict, leggi=_leggi, dormi=time.sleep) -> dict:
    """Una richiesta pubblica all'interfaccia v5; restituisce il campo ``result``."""
    url = f"{API}{percorso}?{urllib.parse.urlencode(parametri)}"
    attesa = 1.0
    ultimo = ""
    for _ in range(TENTATIVI):
        dormi(PAUSA_S)
        try:
            corpo = json.loads(leggi(url).decode("utf-8"))
        except urllib.error.HTTPError as e:
            testo = ""
            try:
                testo = e.read()[:4000].decode("utf-8", "replace")
            except Exception:
                pass
            if e.code == 403 and "country" in testo.lower():
                raise Bloccato(f"HTTP 403 da {API}: {testo.strip()[:120]}")
            if e.code == 403 or e.code == 429 or e.code >= 500:     # 403 senza «country»: limite di richieste
                ultimo = f"HTTP {e.code}"
                dormi(60.0 if e.code == 403 else attesa)
                attesa = min(attesa * 2, 60.0)
                continue
            raise ErroreApi(f"HTTP {e.code} {testo.strip()[:80]}")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            ultimo = type(e).__name__
            dormi(attesa)
            attesa = min(attesa * 2, 60.0)
            continue
        rc = corpo.get("retCode")
        if rc == 0:
            return corpo.get("result") or {}
        if rc in (10000, 10002, 10006, 10016, 10018):     # passeggeri: server lento, orario, troppe richieste (C382)
            ultimo = f"retCode {rc}"
            dormi(attesa)
            attesa = min(attesa * 2, 60.0)
            continue
        raise ErroreApi(f"retCode {rc}: {str(corpo.get('retMsg'))[:80]}")
    raise ErroreRete(f"{percorso}: nessuna risposta valida dopo {TENTATIVI} tentativi ({ultimo})")


# ---------------------------------------------------------------------------------------------------- simboli
def simboli_archivio(leggi=_leggi) -> list:
    """Le cartelle dell'archivio pubblico che sono perpetui in USDT (anche le monete tolte)."""
    testo = leggi(ARCHIVIO, timeout=60.0).decode("utf-8", "replace")
    return sorted(s for s in set(re.findall(r'href="([^"/]+)/"', testo)) if SIMBOLO.match(s))


def simboli(prendi, leggi=_leggi) -> tuple:
    """(dizionario simbolo -> dati, note). Unione dell'interfaccia (ogni stato) e dell'archivio pubblico."""
    tutti, note = {}, []
    for stato in ("", "Closed", "PreLaunch"):
        cursore = ""
        for _ in range(50):
            p = {"category": "linear", "limit": 1000}
            if stato:
                p["status"] = stato
            if cursore:
                p["cursor"] = cursore
            try:
                r = prendi("/v5/market/instruments-info", p)
            except ErroreApi as e:
                note.append(f"elenco con stato {stato or 'predefinito'}: {e}")
                break
            lista = r.get("list") or []
            for x in lista:
                if x.get("contractType") != "LinearPerpetual" or x.get("quoteCoin") != "USDT":
                    continue
                if not SIMBOLO.match(str(x.get("symbol", ""))):
                    note.append(f"nome scartato: {str(x.get('symbol'))[:40]!r}")
                    continue
                tutti[x["symbol"]] = {
                    "simbolo": x["symbol"], "stato": x.get("status", ""), "quotata_ms": x.get("launchTime", ""),
                    "tolta_ms": x.get("deliveryTime", ""), "intervallo_funding_min": x.get("fundingInterval", ""),
                    "moneta": x.get("baseCoin", ""), "fonte": "interfaccia"}
            cursore = r.get("nextPageCursor") or ""
            if not lista or not cursore:
                break
    try:
        for s in simboli_archivio(leggi):
            if s not in tutti:
                tutti[s] = {"simbolo": s, "stato": "solo archivio", "quotata_ms": "", "tolta_ms": "",
                            "intervallo_funding_min": "", "moneta": "", "fonte": "archivio"}
    except Exception as e:      # l'archivio è un di più: senza, restano le monete dell'interfaccia
        note.append(f"archivio pubblico non letto: {type(e).__name__}")
    return tutti, note


# ---------------------------------------------------------------------------------------------------- i quattro dati
def funding(prendi, simbolo: str, ora_ms: int) -> list:
    righe, fine = {}, ora_ms
    for _ in range(1000):
        lista = prendi("/v5/market/funding/history",
                       {"category": "linear", "symbol": simbolo, "endTime": fine, "limit": 200}).get("list") or []
        if not lista:
            break
        tss = []
        for x in lista:
            ts = int(x["fundingRateTimestamp"])
            righe[ts] = (x["fundingRate"],)
            tss.append(ts)
        vecchio = min(tss)
        if vecchio >= fine or vecchio <= INIZIO_MS:
            break
        fine = vecchio - 1
    return sorted((ts,) + v for ts, v in righe.items())


def _a_finestre(chiama, ora_ms: int, giorni: int) -> dict:
    """Va indietro a finestre di ``giorni`` giorni; si ferma alla prima finestra vuota dopo averne vista una piena
    (la moneta non era ancora quotata) o al 1° gennaio 2020."""
    righe, fine, visto = {}, ora_ms, False
    while fine > INIZIO_MS:
        inizio = max(INIZIO_MS, fine - giorni * GIORNO_MS + 1)
        nuove = chiama(inizio, fine)
        righe.update(nuove)
        if nuove:
            visto = True
        elif visto:
            break
        fine = inizio - 1
    return righe


def candele(prendi, simbolo: str, ora_ms: int) -> list:
    def chiama(inizio, fine):
        lista = prendi("/v5/market/kline", {"category": "linear", "symbol": simbolo, "interval": "D",
                                            "start": inizio, "end": fine, "limit": 1000}).get("list") or []
        return {int(x[0]): tuple(x[1:7]) for x in lista}
    righe = _a_finestre(chiama, ora_ms, 1000)
    # la candela del giorno in corso non è chiusa: fuori
    return sorted((ts,) + v for ts, v in righe.items() if ts + GIORNO_MS <= ora_ms)


def oi(prendi, simbolo: str, ora_ms: int) -> list:
    def chiama(inizio, fine):
        out, cursore = {}, ""
        for _ in range(20):
            p = {"category": "linear", "symbol": simbolo, "intervalTime": "1d", "startTime": inizio,
                 "endTime": fine, "limit": 200}
            if cursore:
                p["cursor"] = cursore
            r = prendi("/v5/market/open-interest", p)
            lista = r.get("list") or []
            for x in lista:
                out[int(x["timestamp"])] = (x["openInterest"],)
            cursore = r.get("nextPageCursor") or ""
            if not lista or not cursore:
                break
        return out
    return sorted((ts,) + v for ts, v in _a_finestre(chiama, ora_ms, 200).items())


def rapporto(prendi, simbolo: str, ora_ms: int) -> list:
    def chiama(inizio, fine):
        lista = prendi("/v5/market/account-ratio", {"category": "linear", "symbol": simbolo, "period": "1d",
                                                    "startTime": inizio, "endTime": fine, "limit": 500}
                       ).get("list") or []
        return {int(x["timestamp"]): (x["buyRatio"], x["sellRatio"]) for x in lista}
    try:
        righe = _a_finestre(chiama, ora_ms, 500)
    except ErroreApi:
        # se l'interfaccia non accetta le date, almeno gli ultimi 500 giorni
        lista = prendi("/v5/market/account-ratio", {"category": "linear", "symbol": simbolo, "period": "1d",
                                                    "limit": 500}).get("list") or []
        righe = {int(x["timestamp"]): (x["buyRatio"], x["sellRatio"]) for x in lista}
    return sorted((ts,) + v for ts, v in righe.items())


SCARICATORI = {"funding": funding, "candele": candele, "oi": oi, "rapporto": rapporto}


# ---------------------------------------------------------------------------------------------------- file
def _scrivi_csv(percorso: str, intestazione: list, righe) -> None:
    tmp = percorso + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(intestazione)
        w.writerows(righe)
    os.replace(tmp, percorso)


def _anno(ts: int) -> int:
    return datetime.fromtimestamp(ts / 1000, tz=timezone.utc).year


def componi(cache: str, uscita: str) -> dict:
    """Dai file per moneta ai file per dato e per anno in ``uscita``; restituisce i conteggi per LEGGIMI.

    Si scrive riga per riga in un file compresso per anno (le monete in ordine di nome, ogni moneta in ordine di tempo): la
    memoria resta piccola (C378). gzip senza data dentro (``mtime=0``): rilanciato sugli stessi dati, il file non cambia e git non
    vede niente. I file nascono nella cache e passano in ``uscita`` solo finiti (l'agente della macchina committa ``ops/results``)."""
    os.makedirs(uscita, exist_ok=True)
    conti = {}
    for dato, colonne in DATI.items():
        cartella = os.path.join(cache, dato)
        if not os.path.isdir(cartella):
            continue
        aperti, monete, righe_anno = {}, 0, {}
        try:
            for nome in sorted(os.listdir(cartella)):
                if not nome.endswith(".csv"):
                    continue
                simbolo = nome[:-4]
                with open(os.path.join(cartella, nome), encoding="utf-8") as f:
                    r = csv.reader(f)
                    next(r, None)
                    vista = False
                    for riga in r:
                        vista = True
                        anno = _anno(int(riga[0]))
                        if anno not in aperti:
                            tmp = os.path.join(cache, f"{dato}_{anno}.csv.gz.tmp")
                            grezzo = open(tmp, "wb")
                            g = gzip.GzipFile(filename="", mode="wb", fileobj=grezzo, mtime=0)
                            testo = io.TextIOWrapper(g, encoding="utf-8", newline="")
                            w = csv.writer(testo)
                            w.writerow(["simbolo", "ts"] + colonne)
                            aperti[anno] = (grezzo, g, testo, w, tmp)
                            righe_anno[anno] = 0
                        aperti[anno][3].writerow([simbolo] + riga)
                        righe_anno[anno] += 1
                    monete += vista
        finally:
            for anno, (grezzo, g, testo, w, tmp) in aperti.items():
                testo.close()
                grezzo.close()
        for anno, (_, _, _, _, tmp) in sorted(aperti.items()):
            os.replace(tmp, os.path.join(uscita, f"{dato}_{anno}.csv.gz"))
        conti[dato] = {"monete": monete, "anni": dict(sorted(righe_anno.items()))}
    return conti


def _spazio_ok(cartella: str) -> bool:
    try:
        return shutil.disk_usage(cartella).free >= DISCO_MINIMO
    except OSError:
        return False


def _ora_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _scrivi_stato(cache: str, stato: dict) -> None:
    stato["aggiornato"] = _ora_iso()
    tmp = os.path.join(cache, "stato.json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(stato, f, ensure_ascii=False, indent=1)
    os.replace(tmp, os.path.join(cache, "stato.json"))


def _leggimi(cache: str, uscita: str, stato: dict, conti: dict) -> None:
    righe = ["# Lo storico dei perpetui in USDT di Bybit", "",
             f"Scaricato dalla macchina con `python -m research.bybit.scarica_bybit`, finito il {stato.get('finito_il')}"
             " (interfaccia pubblica v5, senza chiavi). Un file compresso per dato e per anno; colonne `simbolo`, `ts`"
             " (millisecondi UTC) e i valori. **Gli anni 2025 e 2026 sono il periodo chiuso** (`research/VAULT.md`):"
             " si aprono solo con `research/src/vault.py`.", "",
             f"Monete in elenco: {stato.get('monete')} (fonti: interfaccia con ogni stato e archivio pubblico).", "",
             "| dato | monete con dati | righe per anno |", "|---|---|---|"]
    for dato, c in conti.items():
        anni = ", ".join(f"{a}: {n}" for a, n in c["anni"].items()) or "nessuna"
        righe.append(f"| {dato} | {c['monete']} | {anni} |")
    errori = stato.get("errori") or []
    righe += ["", f"Monete o dati non scaricati (errore dell'interfaccia o della rete): {stato.get('n_errori', 0)}."]
    righe += [f"* {e}" for e in errori[-20:]]
    note = stato.get("note") or []
    if note:
        righe += ["", "Note:"] + [f"* {n}" for n in note]
    tmp = os.path.join(cache, "LEGGIMI.md.tmp")      # fuori da ops/results finché non è finito (C381)
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(righe) + "\n")
    os.replace(tmp, os.path.join(uscita, "LEGGIMI.md"))


# ---------------------------------------------------------------------------------------------------- i tre modi
BLOCCO = "in_corso.lock"


def _prendi_blocco(cache: str):
    """Il blocco del sistema (``flock``): se il processo muore, anche ucciso, il blocco sparisce con lui (C379). ``None`` se un altro
    scaricamento lo tiene."""
    fd = os.open(os.path.join(cache, BLOCCO), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        os.close(fd)
        return None
    return fd


def _fermo_per_disco(cache: str, stato: dict, stampa) -> bool:
    if _spazio_ok(cache):
        return False
    stato["bloccato"] = f"meno di {DISCO_MINIMO / 1e9:.0f} GB liberi sul disco: fermo per non riempirlo"
    _scrivi_stato(cache, stato)
    stampa(f"Bybit: {stato['bloccato']}")
    return True


def scarica(prendi=prendi_http, leggi=_leggi, cache: str = CACHE, uscita: str = USCITA, ora_ms: int = 0,
            stampa=print) -> int:
    os.makedirs(cache, exist_ok=True)
    fd = _prendi_blocco(cache)
    if fd is None:
        stampa("Bybit: uno scaricamento è già in corso")
        return 0
    try:
        ora_ms = ora_ms or int(time.time() * 1000)
        stato = {"iniziato_il": _ora_iso(), "finito": False, "fatti": {}, "errori": [], "n_errori": 0, "note": []}
        if _fermo_per_disco(cache, stato, stampa):
            return 1
        try:
            elenco, note = simboli(prendi, leggi)
        except (Bloccato, ErroreRete, ErroreApi) as e:
            stato.update(bloccato=f"elenco delle monete non letto: {e}")
            _scrivi_stato(cache, stato)
            stampa(f"Bybit: bloccato. {e}")
            return 1
        stato["note"] = note
        stato["monete"] = len(elenco)
        if not elenco:
            stato["bloccato"] = "nessuna moneta in elenco"
            _scrivi_stato(cache, stato)
            stampa("Bybit: nessuna moneta in elenco (interfaccia e archivio vuoti)")
            return 1
        _scrivi_csv(os.path.join(cache, "simboli.csv"), list(next(iter(elenco.values())).keys()),
                    [list(v.values()) for _, v in sorted(elenco.items())])
        for dato, scaricatore in SCARICATORI.items():
            cartella = os.path.join(cache, dato)
            os.makedirs(cartella, exist_ok=True)
            fatti = 0
            for i, simbolo in enumerate(sorted(elenco)):
                percorso = os.path.join(cartella, f"{simbolo}.csv")
                if os.path.exists(percorso):
                    fatti += 1
                    continue
                if _fermo_per_disco(cache, stato, stampa):
                    return 1
                try:
                    righe = scaricatore(prendi, simbolo, ora_ms)
                except Bloccato as e:
                    stato.update(bloccato=str(e))
                    _scrivi_stato(cache, stato)
                    stampa(f"Bybit: bloccato a metà ({dato}, {simbolo}). {e}")
                    return 1
                except ErroreApi as e:      # moneta che l'interfaccia non conosce: file vuoto, non si riprova
                    righe = []
                    stato["errori"].append(f"{dato} {simbolo}: {e}")
                    stato["n_errori"] += 1
                except ErroreRete as e:     # niente file: si riprova al prossimo lancio
                    stato["errori"].append(f"{dato} {simbolo}: {e}")
                    stato["n_errori"] += 1
                    continue
                _scrivi_csv(percorso, ["ts"] + DATI[dato], righe)
                fatti += 1
                if i % 25 == 0:
                    stato["fatti"][dato] = fatti
                    stato["errori"] = stato["errori"][-50:]
                    _scrivi_stato(cache, stato)
            stato["fatti"][dato] = fatti
        if _fermo_per_disco(cache, stato, stampa):
            return 1
        conti = componi(cache, uscita)
        stato.update(finito=True, finito_il=_ora_iso(), conti=conti)
        stato["errori"] = stato["errori"][-50:]
        _scrivi_stato(cache, stato)
        _leggimi(cache, uscita, stato, conti)
        stampa(f"Bybit: finito. {len(elenco)} monete; file in ops/results/bybit/ ({stato['n_errori']} errori)")
        return 0
    finally:
        os.close(fd)        # il blocco si libera; il file resta, vuoto e innocuo


def solo_prova(prendi=prendi_http, leggi=_leggi, stampa=print) -> int:
    """BTC ed ETH, poche richieste, niente scritto su disco: dice se la macchina raggiunge Bybit."""
    ora_ms = int(time.time() * 1000)
    try:
        n = len(simboli_archivio(leggi))
        stampa(f"archivio pubblico: {n} perpetui in USDT nelle cartelle")
    except Exception as e:
        stampa(f"archivio pubblico: non raggiunto ({type(e).__name__})")
    def giorno(ts):
        return datetime.fromtimestamp(ts / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
    try:
        # gli stessi quattro scaricatori del lancio intero, su BTCUSDT: le richieste hanno la stessa forma
        for dato, scaricatore in SCARICATORI.items():
            righe = scaricatore(prendi, "BTCUSDT", ora_ms)
            if righe:
                stampa(f"BTCUSDT {dato}: {len(righe)} righe dal {giorno(righe[0][0])} al {giorno(righe[-1][0])}; "
                       f"ultima {list(righe[-1][1:])}")
            else:
                stampa(f"BTCUSDT {dato}: nessuna riga")
    except Bloccato as e:
        stampa(f"Bybit: bloccato. {e}")
        return 1
    except (ErroreApi, ErroreRete) as e:
        stampa(f"Bybit: errore. {e}")
        return 1
    stampa("Bybit: raggiungibile; lo scaricamento intero si può lanciare")
    return 0


def esito(cache: str = CACHE, uscita: str = USCITA, stampa=print) -> int:
    percorso = os.path.join(cache, "stato.json")
    if not os.path.exists(percorso):
        stampa("Bybit: lo scaricamento non è ancora partito")
        return 0
    with open(percorso, encoding="utf-8") as f:
        s = json.load(f)
    fd = _prendi_blocco(cache) if os.path.isdir(cache) else None
    in_corso = fd is None
    if fd is not None:
        os.close(fd)
    stampa(f"Bybit: iniziato il {s.get('iniziato_il')}, aggiornato il {s.get('aggiornato')}; "
           f"{'finito' if s.get('finito') else ('in corso' if in_corso else 'fermo prima della fine')}")
    if s.get("bloccato"):
        stampa(f"bloccato: {s['bloccato']}")
    stampa(f"monete in elenco: {s.get('monete', '-')}; fatte per dato: {s.get('fatti')}; errori: {s.get('n_errori', 0)}")
    for e in (s.get("errori") or [])[-5:]:
        stampa(f"  {e}")
    if os.path.isdir(uscita):
        nomi = sorted(os.listdir(uscita))
        peso = sum(os.path.getsize(os.path.join(uscita, n)) for n in nomi)
        stampa(f"in ops/results/bybit: {len(nomi)} file, {peso / 1e6:.1f} MB")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Storico dei perpetui in USDT di Bybit (interfaccia pubblica)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--solo-prova", action="store_true", help="BTC ed ETH, niente scritto: Bybit risponde?")
    g.add_argument("--esito", action="store_true", help="a che punto è lo scaricamento")
    a = ap.parse_args(argv)
    if a.esito:
        return esito()
    if a.solo_prova:
        return solo_prova()
    return scarica()


if __name__ == "__main__":
    sys.exit(main())
