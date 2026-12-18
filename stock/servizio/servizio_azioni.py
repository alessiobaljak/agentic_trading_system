#!/usr/bin/env python3
"""Il servizio delle azioni sulla macchina Hetzner (area «stock», 11 dicembre 2026).

Un giro ogni 5 minuti (timer di sistema `trading-stock.timer`). Versione 1: **solo lettura**. Legge il conto demo di Alpaca (conto,
posizioni, ordini del giorno, orologio della borsa) e lo scrive su Firebase sotto `/azioni`, con il battito. **Non manda ordini**: il
codice che manda ordini arriverà con la prima strategia che passa esame e revisione, e passerà da live-path-reviewer.

Sicurezza:
* accetta solo l'indirizzo del conto demo (`https://paper-api.alpaca.markets`): con qualunque altro si ferma;
* usa solo richieste GET verso Alpaca;
* le chiavi arrivano da systemd (`LoadCredential`, file di root sulla macchina) e non si stampano mai;
* scrive su Firebase solo sotto `/azioni`.

Prova senza Firebase e senza chiavi: `python3 servizio_azioni.py --prova` (stampa cosa scriverebbe, con dati finti).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

INDIRIZZO_DEMO = "https://paper-api.alpaca.markets"
RAMO = "azioni"
NEW_YORK = ZoneInfo("America/New_York")
ATTESA_S = 15
VERSIONE = "servizio-azioni 2 (lettura + regola VIX, ordini solo se accesa)"


class ErroreConfig(Exception):
    pass


# ---------------------------------------------------------------- configurazione

def leggi_env(percorso: Path) -> dict[str, str]:
    """Un file KEY=VALUE (righe vuote e # ignorate, virgolette tolte)."""
    valori: dict[str, str] = {}
    for riga in percorso.read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if not riga or riga.startswith("#") or "=" not in riga:
            continue
        k, v = riga.split("=", 1)
        valori[k.strip()] = v.strip().strip('"').strip("'")
    return valori


def cartella_credenziali() -> Path:
    c = os.environ.get("CREDENTIALS_DIRECTORY")
    if not c:
        raise ErroreConfig("manca CREDENTIALS_DIRECTORY: il servizio va lanciato da systemd (LoadCredential)")
    return Path(c)


def config_alpaca(valori: dict[str, str]) -> dict[str, str]:
    chiave = valori.get("APCA_API_KEY_ID", "")
    segreto = valori.get("APCA_API_SECRET_KEY", "")
    indirizzo = valori.get("APCA_BASE_URL", INDIRIZZO_DEMO).rstrip("/")
    if indirizzo != INDIRIZZO_DEMO:
        raise ErroreConfig("indirizzo di Alpaca diverso dal conto demo: il servizio delle azioni lavora solo sul demo")
    if not re.fullmatch(r"[A-Z0-9]{16,32}", chiave) or len(segreto) < 20:
        raise ErroreConfig("chiavi di Alpaca mancanti o di forma strana in alpaca.env")
    return {"chiave": chiave, "segreto": segreto, "indirizzo": indirizzo}


def oscura(testo: str, segreti: list[str]) -> str:
    for s in segreti:
        if s:
            testo = testo.replace(s, "***")
    return testo


# ---------------------------------------------------------------- Alpaca (solo GET)

class AlpacaDemo:
    def __init__(self, cfg: dict[str, str], sessione=None):
        import requests  # importato qui: i test non ne hanno bisogno

        self._cfg = cfg
        self._http = sessione or requests.Session()
        self._http.headers.update({"APCA-API-KEY-ID": cfg["chiave"], "APCA-API-SECRET-KEY": cfg["segreto"]})

    def leggi(self, percorso: str, parametri: dict | None = None):
        if not percorso.startswith("/v2/"):
            raise ValueError("percorso di Alpaca non previsto")
        r = self._http.get(self._cfg["indirizzo"] + percorso, params=parametri or {}, timeout=ATTESA_S,
                           allow_redirects=False)  # un rimando porterebbe le chiavi a un altro indirizzo
        if r.status_code != 200:
            raise RuntimeError(f"Alpaca {percorso}: risposta {r.status_code}")
        return r.json()

    def ordina_alla_chiusura(self, simbolo: str, quantita: int, lato: str, id_cliente: str) -> dict:
        """L'UNICO ordine che il servizio sa mandare (versione 2, 13 dicembre 2026): a mercato, valido per il giorno, poco prima della chiusura, quantità
        intera, sul conto demo (l'indirizzo è controllato in config_alpaca). L'id del cliente rende l'ordine unico nel giorno."""
        if simbolo != "SPY" or lato not in ("buy", "sell") or not (isinstance(quantita, int) and quantita > 0):
            raise ValueError("ordine non previsto")
        # 16 dic 2026: sul conto demo l'ordine «cls» del 14 dicembre è scaduto senza esecuzione (0 su 41 quote, stato «expired»): il demo
        # di Alpaca non simula bene l'asta di chiusura. Si manda un ordine a mercato valido per il giorno, nella stessa finestra di
        # 20-12 minuti prima della chiusura: si esegue subito al prezzo di quel momento.
        corpo = {"symbol": simbolo, "qty": str(quantita), "side": lato, "type": "market", "time_in_force": "day",
                 "client_order_id": id_cliente}
        r = self._http.post(self._cfg["indirizzo"] + "/v2/orders", json=corpo, timeout=ATTESA_S, allow_redirects=False)
        if r.status_code not in (200, 201):
            raise RuntimeError(f"Alpaca ordine: risposta {r.status_code}")
        return r.json()

    def ultimo_prezzo(self, simbolo: str) -> float:
        r = self._http.get(f"https://data.alpaca.markets/v2/stocks/{simbolo}/trades/latest", params={"feed": "iex"},
                           timeout=ATTESA_S, allow_redirects=False)
        if r.status_code != 200:
            raise RuntimeError(f"Alpaca ultimo prezzo: risposta {r.status_code}")
        return float(r.json()["trade"]["p"])

    def barre_giornaliere(self, simbolo: str, inizio: str, fine: str) -> dict:
        """Barre giornaliere aggiustate (dividendi e frazionamenti) dai dati di Alpaca, con le stesse chiavi del conto demo."""
        r = self._http.get("https://data.alpaca.markets/v2/stocks/bars",
                           params={"symbols": simbolo, "timeframe": "1Day", "start": inizio, "end": fine, "adjustment": "all",
                                   "feed": "sip", "limit": 1000},
                           timeout=ATTESA_S, allow_redirects=False)
        if r.status_code != 200:
            raise RuntimeError(f"Alpaca dati: risposta {r.status_code}")
        j = r.json()
        return {"bars": (j.get("bars") or {}).get(simbolo, [])}


# ---------------------------------------------------------------- dal conto ai dati della dashboard

def _num(x) -> float | None:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def chiave_simbolo(s: str) -> str:
    """Firebase non accetta . # $ [ ] / nelle chiavi (BRK.B -> BRK_B)."""
    return re.sub(r"[.#$\[\]/]", "_", s)


def inizio_giorno_ny(adesso: datetime) -> datetime:
    return adesso.astimezone(NEW_YORK).replace(hour=0, minute=0, second=0, microsecond=0)


def costruisci(conto: dict, posizioni: list, ordini: list, orologio: dict, adesso: datetime) -> dict:
    ora = int(adesso.timestamp())
    giorno = adesso.astimezone(NEW_YORK).strftime("%Y-%m-%d")
    valore = _num(conto.get("equity"))
    pos = {}
    for p in posizioni:
        s = str(p.get("symbol", ""))
        if not s:
            continue
        pos[chiave_simbolo(s)] = {
            "simbolo": s,
            "quantita": _num(p.get("qty")),
            "lato": p.get("side"),
            "valore": _num(p.get("market_value")),
            "prezzo_medio": _num(p.get("avg_entry_price")),
            "guadagno": _num(p.get("unrealized_pl")),
        }
    ordini_oggi = {}
    for o in ordini[:100]:
        oid = str(o.get("id", ""))[:36]
        if not oid:
            continue
        ordini_oggi[chiave_simbolo(oid)] = {
            "simbolo": o.get("symbol"),
            "lato": o.get("side"),
            "tipo": o.get("type"),
            "validita": o.get("time_in_force"),
            "quantita": _num(o.get("qty")),
            "eseguita": _num(o.get("filled_qty")),
            "prezzo_medio": _num(o.get("filled_avg_price")),
            "stato": o.get("status"),
            "creato": o.get("created_at"),
            "strategia": o.get("client_order_id", "")[:40] or None,
        }
    dati = {
        "battito": ora,
        "soglia_battito_s": 1800,
        "servizio": {"versione": VERSIONE, "ora": ora},
        "demo": {
            "fonte": "Alpaca, conto demo (paper-api.alpaca.markets)",
            "aggiornato": ora,
            "valuta": conto.get("currency") or "USD",
            "stato_conto": conto.get("status"),
            "valore": valore,
            "contanti": _num(conto.get("cash")),
            "potere_acquisto": _num(conto.get("buying_power")),
            "valore_ieri": _num(conto.get("last_equity")),
            "bloccato": bool(conto.get("trading_blocked") or conto.get("account_blocked")),
            "mercato_aperto": bool(orologio.get("is_open")),
            "prossima_apertura": orologio.get("next_open"),
            "prossima_chiusura": orologio.get("next_close"),
            "posizioni": pos or None,
            "ordini_oggi": ordini_oggi or None,
        },
    }
    if valore is not None:
        # il valore di fine giorno (giorno di New York): l'ultimo giro del giorno lo sovrascrive. Sta fuori da «demo», che a ogni
        # giro si riscrive intero (Firebase non accetta nello stesso aggiornamento un ramo e un suo figlio)
        dati[f"demo_giorni/{giorno}"] = valore
    return dati


def giro(alpaca: AlpacaDemo, adesso: datetime) -> dict:
    conto = alpaca.leggi("/v2/account")
    posizioni = alpaca.leggi("/v2/positions")
    orologio = alpaca.leggi("/v2/clock")
    dopo = inizio_giorno_ny(adesso).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ordini = alpaca.leggi("/v2/orders", {"status": "all", "after": dopo, "limit": 100, "direction": "desc"})
    return costruisci(conto, posizioni, ordini, orologio, adesso)


# ---------------------------------------------------------------- Firebase (solo sotto /azioni)

def scrivi_firebase(dati: dict, credenziali: Path, url: str) -> None:
    import firebase_admin
    from firebase_admin import credentials, db

    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.Certificate(str(credenziali)), {"databaseURL": url})
    for k in dati:
        if k.startswith("/") or ".." in k:
            raise ValueError("chiave fuori dal ramo delle azioni")
    db.reference(f"/{RAMO}").update(dati)


def giro_vix(alpaca: "AlpacaDemo", adesso: datetime, stato_dir: Path, segreti: list[str]) -> dict:
    """Un giro della regola sul VIX; ogni problema diventa un allarme, mai un ordine. Restituisce le chiavi da scrivere su Firebase."""
    import requests
    import strategia_vix as sv

    f = stato_dir / "vix_giorni_fatti.json"
    try:
        fatti = set(json.loads(f.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        fatti = set()
    ora = int(adesso.timestamp())
    try:
        stato = sv.giro_strategia(alpaca, alpaca.barre_giornaliere, requests.Session(), adesso, fatti, cartella=stato_dir)
        try:
            stato_dir.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(sorted(fatti)[-30:]), encoding="utf-8")
        except OSError:
            pass
        # la decisione del giorno resta visibile; i giri fuori dalla finestra scrivono solo una nota a parte (solo resoconto, nessun
        # effetto sugli ordini: da rivedere con il prossimo gruppo di modifiche al percorso degli ordini)
        if "giorno_segnale" in stato:
            return {"strategie/vix_premio": stato, "strategie/vix_premio_nota": None, "allarmi/vix": None}
        # 16 dic 2026: un giro senza decisione non cancella più l'allarme del giro della finestra (prima lo cancellava 5 minuti dopo)
        return {"strategie/vix_premio_nota": stato}
    except sv.Fermo as e:
        return {"allarmi/vix": {"ora": ora, "testo": f"regola VIX ferma: {e}"[:300]}}
    except Exception as e:
        testo = oscura(f"regola VIX, errore: {type(e).__name__}: {e}", segreti)
        print(f"[azioni] {testo}", file=sys.stderr)
        return {"allarmi/vix": {"ora": ora, "testo": testo[:300]}}


def allarme(testo: str, ora: int) -> dict:
    return {"battito": ora, "allarmi/servizio": {"ora": ora, "testo": testo[:300]}}


# ---------------------------------------------------------------- avvio

def dati_finti(adesso: datetime) -> dict:
    conto = {"equity": "100000", "cash": "100000", "buying_power": "200000", "last_equity": "100000",
             "currency": "USD", "status": "ACTIVE"}
    orologio = {"is_open": False, "next_open": "2026-12-14T09:30:00-05:00", "next_close": "2026-12-14T16:00:00-05:00"}
    return costruisci(conto, [], [], orologio, adesso)


def principale(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=VERSIONE)
    ap.add_argument("--prova", action="store_true", help="dati finti, niente Alpaca e niente Firebase: stampa e basta")
    a = ap.parse_args(argv)
    adesso = datetime.now(timezone.utc)
    if a.prova:
        print(json.dumps(dati_finti(adesso), indent=1, ensure_ascii=False))
        return 0

    url = os.environ.get("FIREBASE_DATABASE_URL", "")
    stato_dir = Path(os.environ.get("STATE_DIRECTORY", "/var/lib/trading-stock"))
    segreti: list[str] = []
    try:
        cred_dir = cartella_credenziali()
        cfg = config_alpaca(leggi_env(cred_dir / "alpaca.env"))
        segreti = [cfg["chiave"], cfg["segreto"]]
        if not url.startswith("https://"):
            raise ErroreConfig("manca FIREBASE_DATABASE_URL in /etc/trading-stock/servizio.conf")
    except Exception as e:  # configurazione rotta: si dice e si esce, niente da scrivere senza credenziali
        print(f"[azioni] configurazione: {oscura(str(e), segreti)}", file=sys.stderr)
        return 2

    esito = 0
    alpaca = AlpacaDemo(cfg)
    try:
        dati = giro(alpaca, adesso)
        dati["allarmi/servizio"] = None
    except Exception as e:
        testo = oscura(f"lettura del conto demo fallita: {type(e).__name__}: {e}", segreti)
        print(f"[azioni] {testo}", file=sys.stderr)
        dati = allarme(testo, int(time.time()))
        esito = 1
    # la regola sul VIX (versione 2): solo se il proprietario l'ha accesa in /etc/trading-stock/servizio.conf
    if esito == 0 and os.environ.get("STRATEGIA_VIX", "").strip().lower() == "accesa":
        dati.update(giro_vix(alpaca, adesso, stato_dir, segreti))
    try:
        scrivi_firebase(dati, cred_dir / "azioni-service-account.json", url)
    except Exception as e:
        print(f"[azioni] scrittura su Firebase fallita: {oscura(type(e).__name__ + ': ' + str(e), segreti)}", file=sys.stderr)
        esito = 1
    try:
        stato_dir.mkdir(parents=True, exist_ok=True)
        riassunto = {"ora": int(time.time()), "esito": esito, "valore": (dati.get("demo") or {}).get("valore"),
                     "posizioni": len((dati.get("demo") or {}).get("posizioni") or {}), "versione": VERSIONE}
        (stato_dir / "ultimo_giro.json").write_text(json.dumps(riassunto), encoding="utf-8")
    except OSError:
        pass
    print(f"[azioni] giro finito, esito {esito}")
    return esito


if __name__ == "__main__":
    sys.exit(principale())
