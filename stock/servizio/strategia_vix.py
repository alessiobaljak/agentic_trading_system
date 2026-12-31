"""La regola sul VIX (prova 34, variante «premio della varianza, R=10, lungo o fuori») sul conto demo di Alpaca.

Messa sul demo il 13 dicembre 2026 per decisione del proprietario («la regola VIX va in alpaca o paper ora»), PRIMA dell'esame completo:
la prova non passa la regola «ogni anno positivo» (2008 −6,1%, 2018 −3,4%) e il revisore (stock/revisioni/2026-12-13-prova034.md) ha
dato PASS tecnico ai conti ma avverte che R=10 è un picco. Il periodo chiuso 2025-2026 resta chiuso: questo è un giudizio in avanti.

La regola (stock/ricerca/prova_034/REGOLE.md e VERIFICA.md):
* PV(t) = VIX(t)² − (deviazione standard dei rendimenti giornalieri dello SPY aggiustati per i dividendi sugli ultimi 10 giorni fino a t,
  × √252 × 100)²; se PV(t) > 0 → comprati SPY con tutta la cassa della regola; altrimenti fuori (contanti).
* Dal 18 dicembre 2026 la regola ha una cassa propria che parte da 10.000 $ e segue i suoi guadagni e le sue perdite (file
  /var/lib/trading-stock/vix_cassa.json): all'entrata compra le quote intere che stanno in min(cassa, valore del conto), all'uscita vende
  tutto e la cassa diventa cassa + guadagno realizzato (dalle esecuzioni vere di Alpaca, prezzo medio). Mentre è dentro non aggiusta niente.
* Segnale con le chiusure del giorno t; ordine all'asta di chiusura del giorno di borsa dopo (t+1), con un ordine «cls».

Sicurezza (in più del servizio): solo SPY; quantità intere; mai oltre la cassa né oltre il valore del conto; mai vendite allo scoperto; un solo
ordine al giorno; le quote sul conto devono essere quelle della cassa; cassa mancante o illeggibile dopo il primo giro = nessun ordine (identificativo con la data); niente ordini se i dati non sono di ieri o se manca qualcosa; interruttore: file
/var/lib/trading-stock/FERMA (se c'è, o non si legge, nessun ordine nuovo).
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
SIMBOLO = "SPY"
R = 10
QUOTA_MASSIMA = 1.0               # mai oltre il 100% della cassa (e del valore del conto)
# 18 dic 2026, il proprietario: «ok fai in modo che ognuno usi 10k al massimo», poi «10k è la base di partenza, ovvio che il valore salirà o
# sarà diverso giorno per giorno». La cassa della regola nasce a 10.000 $ e poi segue i guadagni e le perdite realizzati.
CASSA_INIZIALE = 10_000.0
# Interruttore nel codice (31 dicembre 2026). None = accesa: «Ok solo queste 4» (il proprietario lo stesso giorno, dopo averne chiesto lo spegnimento). Con una data
# la regola è spenta: non compra più; se ha quote le vende tutte prima della chiusura, poi resta in contanti con la sua cassa e la sua storia. Non legge il VIX, e
# senza le chiusure dello SPY va avanti: nessuna fonte giù ferma la vendita (il prezzo serve solo al resoconto). Ogni cambio: live-path-reviewer e ok del proprietario.
CHIUSA: str | None = None
FILE_CASSA = "vix_cassa.json"            # nella cartella di stato del servizio (/var/lib/trading-stock)
FILE_NASCITA = "vix_cassa_nata.json"     # scritto alla nascita della cassa: se poi la cassa manca, non si riparte da 10.000 $ in silenzio
STATI_FINALI = {"filled", "canceled", "expired", "rejected"}   # un ordine in uno di questi stati non cambia più
MARGINE = 0.02                    # le quote si calcolano sul 98% del conto: il prezzo può salire fra l'ultima lettura e l'asta
FINESTRA_PRIMA_DELLA_CHIUSURA = (20, 12)   # si ordina fra 20 e 12 minuti prima della chiusura (le aste «cls» chiudono 10 minuti prima)
INTERRUTTORE = Path("/var/lib/trading-stock/FERMA")   # cartella del servizio, leggibile da lui (revisione del 13 dicembre)
ID_PREFISSO = "vix-premio-"
FONTE_VIX = "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"   # 15 dic 2026: cdn.cboe.com rinvia qui (307) e il servizio non segue i rinvii
FONTE_VIX_RISERVA = "https://query1.finance.yahoo.com/v8/finance/chart/%5EVIX?range=3mo&interval=1d"


class Fermo(Exception):
    """Un motivo per non mandare ordini oggi (si scrive come allarme, non è un errore del programma)."""


# ------------------------------------------------------------------ il segnale (funzioni pure, provate nei test)

def premio(vix_chiusura: float, chiusure_spy: list[float]) -> float:
    """PV = VIX² − (dev. standard dei rendimenti delle ultime R chiusure × √252 × 100)². Servono R+1 chiusure, l'ultima è quella di t."""
    if len(chiusure_spy) < R + 1:
        raise Fermo(f"servono {R + 1} chiusure dello SPY, ce ne sono {len(chiusure_spy)}")
    c = chiusure_spy[-(R + 1):]
    rend = [c[i] / c[i - 1] - 1 for i in range(1, len(c))]
    media = sum(rend) / len(rend)
    var = sum((x - media) ** 2 for x in rend) / (len(rend) - 1)   # come pandas .std() (ddof=1)
    vol = math.sqrt(var) * math.sqrt(252) * 100
    return vix_chiusura ** 2 - vol ** 2


def quote_da_comprare(valore_conto: float, prezzo: float) -> int:
    if valore_conto <= 0 or prezzo <= 0:
        return 0
    return int(math.floor(valore_conto * QUOTA_MASSIMA * (1 - MARGINE) / prezzo))


# ------------------------------------------------------------------ la cassa della regola (18 dicembre 2026)

def cassa_nuova(oggi: str) -> dict:
    """Primo giro dopo l'installazione: 10.000 $, nessuna quota; «da_allineare» finché le quote già sul conto non sono sistemate."""
    return {"versione": 1, "cassa": CASSA_INIZIALE, "quote": 0, "costo": 0.0, "fase": "da_allineare", "in_corso": None, "nata": oggi,
            "storia": []}


def _valida(c: dict) -> dict:
    ok = (isinstance(c, dict) and c.get("versione") == 1 and c.get("fase") in ("da_allineare", "normale")
          and isinstance(c.get("quote"), int) and c["quote"] >= 0
          and isinstance(c.get("cassa"), (int, float)) and math.isfinite(c["cassa"]) and c["cassa"] > 0
          and isinstance(c.get("costo"), (int, float)) and math.isfinite(c["costo"]) and c["costo"] >= 0
          and (c.get("in_corso") is None or isinstance(c["in_corso"], dict)))
    if not ok:
        raise Fermo("cassa della regola non valida: nessun ordine (controllare vix_cassa.json)")
    return c


def leggi_cassa(cartella: Path, oggi: str) -> dict:
    """La cassa salvata. Se manca e non è mai nata → cassa nuova da 10.000 $. Se manca dopo la nascita, o non si legge → Fermo."""
    try:
        return _valida(json.loads((cartella / FILE_CASSA).read_text(encoding="utf-8")))
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as e:
        raise Fermo(f"cassa della regola illeggibile ({type(e).__name__}): nessun ordine") from e
    try:
        (cartella / FILE_NASCITA).stat()
    except FileNotFoundError:
        return cassa_nuova(oggi)
    except OSError as e:
        raise Fermo("cassa della regola mancante e nascita non verificabile: nessun ordine") from e
    raise Fermo("cassa della regola mancante dopo il primo giro: nessun ordine (non si riparte da 10.000 $ da soli)")


def scrivi_cassa(cartella: Path, c: dict) -> None:
    """Scrittura con file temporaneo e rinomina: un file a metà non esiste mai. Se non si riesce → Fermo (prima dell'ordine)."""
    try:
        cartella.mkdir(parents=True, exist_ok=True)
        tmp = cartella / (FILE_CASSA + ".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(c, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, cartella / FILE_CASSA)
        nascita = cartella / FILE_NASCITA
        if not nascita.exists():
            nascita.write_text(json.dumps({"nata": c.get("nata")}), encoding="utf-8")
    except OSError as e:
        raise Fermo(f"cassa della regola non salvata ({type(e).__name__}): nessun ordine") from e


def riconcilia(alpaca, c: dict) -> dict:
    """Legge da Alpaca l'esito dell'ultimo ordine della regola (quote eseguite e prezzo medio) e aggiorna la cassa."""
    p = c.get("in_corso")
    if not p:
        return c
    o = alpaca.leggi("/v2/orders:by_client_order_id", {"client_order_id": p["id_cliente"]})
    if o.get("status") not in STATI_FINALI:
        raise Fermo(f"l'ordine {p['id_cliente']} non è ancora chiuso (stato {o.get('status')}): nessun ordine nuovo")
    eseguite = int(float(o.get("filled_qty") or 0))
    prezzo = float(o.get("filled_avg_price") or 0)
    if eseguite < 0 or eseguite > p["quantita"] or (eseguite > 0 and prezzo <= 0):
        raise Fermo(f"esecuzione dell'ordine {p['id_cliente']} non coerente: nessun ordine")
    c = dict(c, in_corso=None, storia=list(c.get("storia") or []))
    if p.get("allineamento"):
        # primo giro: le quote che c'erano prima della cassa; quelle tenute entrano nella cassa al prezzo della vendita (o di riferimento)
        restano = p["prima"] - eseguite
        if restano <= p["tenute"]:
            c.update(fase="normale", quote=restano, costo=restano * (prezzo if eseguite > 0 else p["prezzo_riferimento"]))
    elif p["lato"] == "buy":
        c["quote"] += eseguite
        c["costo"] += eseguite * prezzo
    else:
        if eseguite > c["quote"]:
            raise Fermo("vendute più quote di quelle della cassa: nessun ordine")
        medio = c["costo"] / c["quote"] if c["quote"] else 0.0
        guadagno = eseguite * (prezzo - medio)
        c["cassa"] += guadagno
        c["quote"] -= eseguite
        c["costo"] = 0.0 if c["quote"] == 0 else c["costo"] - eseguite * medio
        c["storia"] = (c["storia"] + [{"giorno": p["giorno"], "quote": eseguite, "prezzo": prezzo, "guadagno": round(guadagno, 2),
                                       "cassa": round(c["cassa"], 2)}])[-50:]
    return c


def fermo_presente(percorso: Path) -> bool:
    """Prudenza: se il file non c'è si opera; se c'è, o se non si riesce a sapere se c'è, ci si ferma."""
    try:
        percorso.stat()
        return True
    except FileNotFoundError:
        return False
    except OSError:
        return True


def in_finestra(adesso: datetime, chiusura: datetime) -> bool:
    prima, dopo = FINESTRA_PRIMA_DELLA_CHIUSURA
    return chiusura - timedelta(minutes=prima) <= adesso <= chiusura - timedelta(minutes=dopo)


# ------------------------------------------------------------------ i dati

def vix_cboe(testo: str) -> dict[str, float]:
    """Il file storico del VIX della Cboe: DATE (MM/DD/YYYY), OPEN, HIGH, LOW, CLOSE."""
    fuori = {}
    for r in csv.DictReader(io.StringIO(testo)):
        m, d, y = r["DATE"].split("/")
        fuori[f"{y}-{int(m):02d}-{int(d):02d}"] = float(r["CLOSE"])
    return fuori


def vix_yahoo(j: dict) -> dict[str, float]:
    res = j["chart"]["result"][0]
    giorni = [datetime.fromtimestamp(t, NEW_YORK).strftime("%Y-%m-%d") for t in res["timestamp"]]
    chiusure = res["indicators"]["quote"][0]["close"]
    return {g: float(c) for g, c in zip(giorni, chiusure) if c is not None}


def leggi_vix(http) -> tuple[dict[str, float], str]:
    for url, lettore in ((FONTE_VIX, lambda r: vix_cboe(r.text)), (FONTE_VIX_RISERVA, lambda r: vix_yahoo(r.json()))):
        try:
            agente = "Mozilla/5.0" if "yahoo" in url else "ricerca-azioni/1.0"   # Yahoo risponde 429 a un nome di programma
            r = http.get(url, timeout=20, allow_redirects=False, headers={"User-Agent": agente})
            if r.status_code == 200:
                v = lettore(r)
                if v:
                    return v, url.split("/")[2]
        except Exception:
            continue
    raise Fermo("VIX non disponibile né dalla Cboe né da Yahoo")


def chiusure_spy(alpaca_dati, fino_a: str) -> list[tuple[str, float]]:
    """Barre giornaliere di SPY aggiustate per i dividendi (Alpaca, adjustment=all) fino al giorno `fino_a` compreso."""
    inizio = (datetime.fromisoformat(fino_a) - timedelta(days=40)).strftime("%Y-%m-%d")
    # 16 dic 2026: la fine è il giorno `fino_a` stesso (la barra del giorno ha ora 05:00 UTC ed è inclusa). Con «fino_a + 1 giorno»
    # la richiesta arrivava a oggi e il piano gratuito di Alpaca rispondeva 403 («recent SIP data»): il 15 dicembre nessun ordine.
    j = alpaca_dati(SIMBOLO, inizio, fino_a)
    barre = (j.get("bars") or {}).get(SIMBOLO, []) if "bars" in j and isinstance(j["bars"], dict) else j.get("bars") or []
    fuori = [(datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NEW_YORK).strftime("%Y-%m-%d"), float(b["c"])) for b in barre]
    return [x for x in fuori if x[0] <= fino_a]


# ------------------------------------------------------------------ il giro della strategia

def decidi(vix: dict[str, float], spy: list[tuple[str, float]], giorno_ieri: str) -> dict:
    """Il segnale con le chiusure di ieri (t); l'ordine di oggi (t+1) va all'asta di chiusura."""
    if not spy or spy[-1][0] != giorno_ieri:
        raise Fermo(f"l'ultima chiusura dello SPY non è di ieri ({spy[-1][0] if spy else 'nessuna'} invece di {giorno_ieri})")
    if giorno_ieri not in vix:
        raise Fermo(f"manca la chiusura del VIX di {giorno_ieri}")
    pv = premio(vix[giorno_ieri], [c for _, c in spy])
    return {"giorno_segnale": giorno_ieri, "vix": vix[giorno_ieri], "premio": pv, "acceso": pv > 0}


def giro_strategia(alpaca, alpaca_dati, http, adesso: datetime, gia_fatto: set[str], *, cartella: Path) -> dict:
    """Restituisce lo stato da scrivere su Firebase; manda al più un ordine su SPY. Solleva Fermo per non operare.
    `cartella` è la cartella di stato del servizio, dove sta la cassa della regola."""
    orologio = alpaca.leggi("/v2/clock")
    oggi = adesso.astimezone(NEW_YORK).strftime("%Y-%m-%d")
    stato = {"giorno": oggi, "ora": int(adesso.timestamp()), "simbolo": SIMBOLO, "regola": "prova 34, premio R=10, lungo o fuori"}
    if not orologio.get("is_open"):
        stato["nota"] = "borsa chiusa"
        return stato
    chiusura = datetime.fromisoformat(orologio["next_close"]).astimezone(NEW_YORK)
    if chiusura.strftime("%Y-%m-%d") != oggi or not in_finestra(adesso.astimezone(NEW_YORK), chiusura):
        stato["nota"] = "fuori dalla finestra degli ordini"
        return stato
    if oggi in gia_fatto:
        stato["nota"] = "ordine di oggi già deciso"
        return stato
    if fermo_presente(INTERRUTTORE):
        raise Fermo("interruttore FERMA presente (o illeggibile): nessun ordine")
    calendario = alpaca.leggi("/v2/calendar", {"start": (adesso - timedelta(days=10)).strftime("%Y-%m-%d"), "end": oggi})
    giorni = [g["date"] for g in calendario if g["date"] < oggi]
    if not giorni:
        raise Fermo("calendario di borsa vuoto")
    ieri = giorni[-1]
    if CHIUSA:
        try:
            spy = chiusure_spy(alpaca_dati, ieri)
        except Exception:
            spy = []
        fonte, d = None, {"giorno_segnale": ieri, "vix": None, "premio": None, "acceso": False, "chiusa": CHIUSA}
    else:
        vix, fonte = leggi_vix(http)
        spy = chiusure_spy(alpaca_dati, ieri)
        d = decidi(vix, spy, ieri)
    conto = alpaca.leggi("/v2/account")
    if conto.get("trading_blocked") or conto.get("account_blocked"):
        raise Fermo("conto demo bloccato")
    valore = float(conto["equity"])
    prezzo = spy[-1][1] if spy else 0.0                    # senza chiusure (solo a regola spenta): l'ultimo scambio, o il prezzo medio della cassa
    try:   # l'ultimo scambio di oggi (feed IEX, gratuito); se manca si usa la chiusura di ieri
        ultimo = float(alpaca.ultimo_prezzo(SIMBOLO))
        prezzo = max(prezzo, ultimo) if ultimo > 0 else prezzo
    except Exception:
        pass
    aperti = alpaca.leggi("/v2/orders", {"status": "open"})
    if aperti:
        raise Fermo(f"ci sono {len(aperti)} ordini aperti sul conto: la regola non ne aggiunge altri")
    posizioni = {p["symbol"]: p for p in alpaca.leggi("/v2/positions")}
    altre = [s for s in posizioni if s != SIMBOLO]
    if altre:
        raise Fermo(f"sul conto ci sono posizioni che non sono della regola: {', '.join(altre)}")
    attuali = int(float(posizioni.get(SIMBOLO, {}).get("qty", 0)))
    if attuali < 0:
        raise Fermo("posizione corta su SPY: non prevista dalla regola")
    c = riconcilia(alpaca, leggi_cassa(cartella, oggi))
    if prezzo <= 0 and c["quote"]:
        prezzo = c["costo"] / c["quote"]
    base = min(c["cassa"], valore)
    extra = {}
    quantita, lato = 0, None
    if c["fase"] == "da_allineare":
        # primo giro con la cassa: le quote già sul conto (comprate prima del 18 dicembre con tutto il conto) si portano a quelle della cassa
        tenute = quote_da_comprare(base, prezzo) if d["acceso"] else 0
        if attuali > tenute:
            quantita, lato = attuali - tenute, "sell"   # UNA vendita, mai acquisti, mai oltre le quote che ci sono
            extra = {"allineamento": True, "prima": attuali, "tenute": tenute, "prezzo_riferimento": prezzo}
        else:
            c = dict(c, fase="normale", quote=attuali, costo=attuali * prezzo)
    if c["fase"] == "normale" and lato is None:
        if attuali != c["quote"]:
            raise Fermo(f"sul conto ci sono {attuali} quote di SPY, la cassa della regola ne ha {c['quote']}: nessun ordine")
        # come la prova 34: si cambia solo quando cambia lo stato (dentro / fuori), niente aggiustamenti mentre si è dentro
        if d["acceso"] and c["quote"] == 0:
            quantita, lato = quote_da_comprare(base, prezzo), "buy"
            if quantita * prezzo > base * QUOTA_MASSIMA:
                raise Fermo("ordine più grande della cassa: rifiutato")
        elif not d["acceso"] and c["quote"] > 0:
            quantita, lato = c["quote"], "sell"
    if lato == "sell" and not 0 < quantita <= attuali:
        raise Fermo("vendita fuori misura: rifiutata")
    medio = c["costo"] / c["quote"] if c["quote"] else None
    stato.update(d, fonte_vix=fonte, valore_conto=valore, prezzo_riferimento=prezzo, quote_attuali=attuali, ordine=None,
                 cassa={"cassa": round(c["cassa"], 2), "iniziale": CASSA_INIZIALE, "nata": c.get("nata"), "fase": c["fase"],
                        "quote": c["quote"], "prezzo_medio": round(medio, 4) if medio else None,
                        "valore": round(c["cassa"] + (c["quote"] * prezzo - c["costo"]), 2)})
    if quantita > 0:
        id_cliente = ID_PREFISSO + oggi
        c = dict(c, in_corso={"id_cliente": id_cliente, "lato": lato, "quantita": quantita, "giorno": oggi, **extra})
        scrivi_cassa(cartella, c)   # prima dell'ordine: se non si salva, nessun ordine
        try:
            ordine = alpaca.ordina_alla_chiusura(SIMBOLO, quantita, lato, id_cliente)
        except Exception:
            try:
                scrivi_cassa(cartella, dict(c, in_corso=None))   # ordine non partito: la cassa torna com'era
            except Fermo:
                pass
            raise
        stato["ordine"] = {"lato": ordine.get("side"), "quantita": quantita, "stato": ordine.get("status"), "id": ordine.get("id")}
    else:
        scrivi_cassa(cartella, c)
    gia_fatto.add(oggi)
    return stato
