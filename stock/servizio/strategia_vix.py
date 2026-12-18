"""La regola sul VIX (prova 34, variante «premio della varianza, R=10, lungo o fuori») sul conto demo di Alpaca.

Messa sul demo il 13 dicembre 2026 per decisione del proprietario («la regola VIX va in alpaca o paper ora»), PRIMA dell'esame completo:
la prova non passa la regola «ogni anno positivo» (2008 −6,1%, 2018 −3,4%) e il revisore (stock/revisioni/2026-12-13-prova034.md) ha
dato PASS tecnico ai conti ma avverte che R=10 è un picco. Il periodo chiuso 2025-2026 resta chiuso: questo è un giudizio in avanti.

La regola (stock/ricerca/prova_034/REGOLE.md e VERIFICA.md):
* PV(t) = VIX(t)² − (deviazione standard dei rendimenti giornalieri dello SPY aggiustati per i dividendi sugli ultimi 10 giorni fino a t,
  × √252 × 100)²; se PV(t) > 0 → comprati SPY per il 100% del valore usato; altrimenti fuori (contanti).
* Dal 18 dicembre 2026 il valore usato è min(valore del conto, 10.000 $) («ognuno usi 10k al massimo»): una posizione che vale di più
  oltre 11.000 $ (MARGINE_TETTO) si riduce alle quote che stanno in 10.000 $.
* Segnale con le chiusure del giorno t; ordine all'asta di chiusura del giorno di borsa dopo (t+1), con un ordine «cls».

Sicurezza (in più del servizio): solo SPY; quantità intere; mai oltre il 100% del valore usato (al massimo 10.000 $); mai vendite allo scoperto; un solo
ordine al giorno (identificativo con la data); niente ordini se i dati non sono di ieri o se manca qualcosa; interruttore: file
/var/lib/trading-stock/FERMA (se c'è, o non si legge, nessun ordine nuovo).
"""
from __future__ import annotations

import csv
import io
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
SIMBOLO = "SPY"
R = 10
QUOTA_MASSIMA = 1.0               # mai oltre il 100% del valore usato (sotto)
# 18 dic 2026, il proprietario: «ok fai in modo che ognuno usi 10k al massimo». Il valore usato dalla regola è
# min(valore del conto, TETTO_CAPITALE): con un conto più grande la parte sopra il tetto resta in contanti; con uno più piccolo si usa il conto.
TETTO_CAPITALE = 10_000.0
# Mentre si è dentro, la parte in eccesso si vende solo se la posizione supera il tetto × 1,10 (11.000 $), e allora si scende alle quote che
# stanno nel tetto: un guadagno normale dello SPY non fa scattare piccole vendite (decisione della sessione principale, 18 dicembre 2026).
MARGINE_TETTO = 1.10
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


def valore_usato(valore_conto: float) -> float:
    """Il capitale della regola: il valore del conto, al massimo TETTO_CAPITALE (decisione del 18 dicembre 2026)."""
    return max(0.0, min(valore_conto, TETTO_CAPITALE))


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


def giro_strategia(alpaca, alpaca_dati, http, adesso: datetime, gia_fatto: set[str]) -> dict:
    """Restituisce lo stato da scrivere su Firebase; manda al più un ordine «cls» su SPY. Solleva Fermo per non operare."""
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
    vix, fonte = leggi_vix(http)
    spy = chiusure_spy(alpaca_dati, ieri)
    d = decidi(vix, spy, ieri)
    conto = alpaca.leggi("/v2/account")
    if conto.get("trading_blocked") or conto.get("account_blocked"):
        raise Fermo("conto demo bloccato")
    valore = float(conto["equity"])
    prezzo = spy[-1][1]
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
    usato = valore_usato(valore)
    # come la prova 34: si cambia solo quando cambia lo stato (dentro / fuori), niente ribilanciamenti giornalieri; in più, dal 18 dicembre,
    # se la posizione vale più del valore usato × MARGINE_TETTO (11.000 $) si scende alle quote che stanno nel tetto, mai se ne comprano altre.
    if d["acceso"] and attuali == 0:
        quantita, lato = quote_da_comprare(usato, prezzo), "buy"
        if quantita * prezzo > usato * QUOTA_MASSIMA:
            raise Fermo("ordine più grande del valore usato: rifiutato")
    elif d["acceso"] and attuali * prezzo > usato * QUOTA_MASSIMA * MARGINE_TETTO:
        obiettivo = quote_da_comprare(usato, prezzo)
        quantita, lato = attuali - obiettivo, "sell"
        if not 0 < quantita <= attuali:
            raise Fermo("vendita della parte sopra il tetto fuori misura: rifiutata")
    elif not d["acceso"] and attuali > 0:
        quantita, lato = attuali, "sell"
    else:
        quantita, lato = 0, None
    stato.update(d, fonte_vix=fonte, valore_conto=valore, valore_usato=usato, tetto_capitale=TETTO_CAPITALE, prezzo_riferimento=prezzo, quote_attuali=attuali, ordine=None)
    if quantita > 0:
        ordine = alpaca.ordina_alla_chiusura(SIMBOLO, quantita, lato, ID_PREFISSO + oggi)
        stato["ordine"] = {"lato": ordine.get("side"), "quantita": quantita, "stato": ordine.get("status"), "id": ordine.get("id")}
    gia_fatto.add(oggi)
    return stato
