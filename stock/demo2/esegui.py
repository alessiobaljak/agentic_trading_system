"""Secondo conto demo di Alpaca: le strategie promosse su ETF (decisioni del proprietario del 17 e del 18 dicembre 2026): 20-vigilia,
50-VIX9D, 56-incertezza e 96-volatilità tengono SPY o zero, 88-IEF-fine-mese tiene IEF o zero. Ognuna ha una parte fissa di 10.000 $
(18/12: «ognuno usi 10k al massimo»); il resto del conto resta in contanti e non si usa. Dal 21/12 («Prepara demo leva 2», prova 118)
ogni parte tiene il suo simbolo a LEVA 2: quote = peso x 2 x valore della parte / prezzo. Il prestito e' virtuale: le parti investite hanno i
contanti sotto zero, e il debito del gruppo (quanto i contanti delle cinque parti insieme sono sotto zero) paga il 6,75% l'anno su 360 giorni,
come nelle prove (`stock/README.md`); sul conto di Alpaca i 50.000 $ che le parti non usano coprono quasi sempre l'esposizione.
Dal 2/1/2027 («Sì, metti i soldi fermi delle feste nel fondo BOXX») la 20, quando e' fuori dallo SPY, tiene i suoi contanti nel fondo BOXX
(PARCHEGGIO): rende come i buoni del Tesoro a 3 mesi e mette gli interessi nel prezzo (il conto demo non paga cedole). Prima si chiude la posizione nello
SPY e poi si parcheggia; prima si compra lo SPY e poi si vende il fondo. Mai a debito, e un guaio sul fondo non ferma lo SPY.

    python3 -m stock.demo2.esegui            # un giro (pensato per le 15:40 di New York dei giorni di borsa): al massimo un ordine per simbolo
    python3 -m stock.demo2.esegui --prova    # calcola tutto e stampa cosa farebbe: nessun ordine, nessun file scritto

Le regole e i segnali NON sono copiati qui: si importano dal paper a tavolino (stock/paper/aggiorna.py) e dalle prove (prova_020, prova_050,
prova_056, prova_088, prova_096), senza modificarli. Qui c'e' solo: la quota di ogni strategia alla chiusura di oggi, le parti, un ordine a
mercato «day» per simbolo per la differenza, il giornale.

Chiavi: nessuna. Il proxy dell'ambiente le aggiunge da solo alle richieste verso paper-api.alpaca.markets e data.alpaca.markets. Qualsiasi
altro indirizzo di Alpaca (in particolare quello dei soldi veri) e' rifiutato nel codice.
"""
from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import math
import sys
import re
import time
from datetime import date, datetime, timedelta
from decimal import ROUND_DOWN, Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
import pandas as pd

from stock.paper import aggiorna as A
from stock.ricerca.prova_020 import griglia as G20
from stock.ricerca.prova_050 import prova as P50
from stock.ricerca.prova_056 import prova as P56

P88, P96 = A.P88, A.P96                                 # gli stessi moduli del paper (A importa prova_096 spegnendo i suoi avvisi)

# ------------------------------------------------------------------ costanti di sicurezza (non sono parametri di ricerca)
INDIRIZZO_DEMO = "https://paper-api.alpaca.markets"     # l'UNICO conto su cui si ordina
INDIRIZZO_DATI = "https://data.alpaca.markets"
HOST_PERMESSI = {"paper-api.alpaca.markets", "data.alpaca.markets"}
HOST_VIETATO = "api.alpaca.markets"                     # soldi veri: rifiutato sempre
PARCHEGGIO = "BOXX"                                     # il fondo dei soldi fermi (proprietario, 2/1/2027, domanda «feste-soldi-fermi»)
SIMBOLI = ("SPY", "IEF", PARCHEGGIO)                    # lista chiusa: ogni altro simbolo e' rifiutato. Il fondo per ultimo: si decide dopo lo SPY
CAPITALE_PARTE = 10_000.0                               # parte fissa di ogni strategia al primo giro (USD); il resto del conto non si usa
LEVA = 2.0                                              # 21/12, «Prepara demo leva 2»: esposizione = peso x LEVA x valore della parte
LEVA_MASSIMA = 2.0                                      # Alpaca: di notte al massimo 2 volte (Reg T); mai di piu', qualunque cosa dica LEVA
TASSO_PRESTITO = 0.0675                                 # prestito virtuale del gruppo, all'anno su 360 giorni di calendario (come le prove)
GIORNI_TASSO = 360
MINUTI_MIN, MINUTI_MAX = 5, 30                          # si ordina solo se mancano fra 5 e 30 minuti alla chiusura
TETTO_ORDINE = 1.10                                     # valore di un ordine <= 110% del valore del conto
MARGINE_ACQUISTO = 0.995                                # si compra fino al 99,5% del potere d'acquisto della notte (scarto di un ordine a mercato)
PASSO = Decimal("0.0001")                               # quote frazionarie (18/12: «Frazioni di quota»): acquisti e vendite parziali per difetto a 4 decimali
QUANTITA = re.compile(r"[0-9]+(\.[0-9]{1,9})?")         # Alpaca: quantita' frazionaria come testo, al massimo 9 decimali
MINIMO_ORDINE_USD = 1.0                                 # differenza sotto 1 $ (resti degli arrotondamenti): nessun ordine, tranne la vendita di tutto
ATTESA_ESECUZIONE_S = 60
PASSO_ATTESA_S = 2
TIMEOUT_S = 30
PREZZO_VECCHIO_MIN = 10                                 # un prezzo di riferimento piu' vecchio di 10 minuti blocca l'ordine
PREZZO_VECCHIO_FONDO_MIN = 120                          # il fondo sullo IEX scambia poco ma si muove di circa 0,01% al giorno: bastano due ore
PREZZO_FONDO_NOTO = {"prezzo": 119.69, "del": "2026-12-31"}   # l'ultimo scambio visto prima di partire: il primo prezzo letto si confronta con questo
SCARTO_PREZZO_FONDO = 0.02                              # un prezzo piu' lontano di cosi' dall'ultimo saputo (piu' 0,05% al giorno passato) e' sbagliato
TOLLERANZA_FONDO = 0.001                                # quote del fondo: parti contro conto
QUOTA_FONDO = Decimal("0.999")                          # del valore della parte: lo scarto dell'ordine a mercato non la porta a debito
SCARTO_FONDO_USD = 50.0                                 # sotto questa differenza il fondo gia' comprato non si tocca (niente ordini di pochi dollari)
PREFISSO_ID = "demo2-"
TERMINALI = {"filled", "canceled", "expired", "rejected", "done_for_day", "replaced"}

STRATEGIE = {"20-vigilia": "SPY", "50-VIX9D": "SPY", "56-incertezza": "SPY", "88-IEF-fine-mese": "IEF", "96-volatilità": "SPY"}
assert set(STRATEGIE.values()) <= set(SIMBOLI) - {PARCHEGGIO}
PARCHEGGIANO = ("20-vigilia",)                          # solo le strategie per cui il proprietario ha detto si'
assert set(PARCHEGGIANO) <= set(STRATEGIE)
# Strategie chiuse dal proprietario, con il giorno. Restano nello stato (la storia non si perde) ma valgono sempre zero: al primo giro vendono tutto e
# poi non comprano più; non si scaricano i dati che servono solo a loro; quando sono vuote i loro contanti non entrano nel prestito del gruppo.
# 56: «Togli la 56» (23/12/2026), dopo il FAIL di stock/revisioni/2026-12-23-prove-020-050-056-096.md.
# 88: «Togli anche dal demo quelle che non battono SPY» (31/12/2026): a leva 2 fa 5,3% l'anno contro 13,8% dello SPY (stock/paper/CONFRONTO_SPY.md).
# 50 e 96: «Sì, togli dal demo anche la paura a breve» (dashboard) e «Spegni tu [...] tutti gli anni in positivo come da regole» (chat), 31/12/2026: a leva 2
# perdono nel 2018 e nel 2022, la 50 anche nel 2026 (stock/paper/CONFRONTO_SPY.md).
# 20: «Perché chiedi ancora di spegnerle se ti ho già detto la regola! Fallo se queste perdono dal 2021 a oggi» (il proprietario, chat, 2/1/2027): a leva 2 il 2022 fa −8,9%.
CHIUSE = {"20-vigilia": "2027-01-02", "50-VIX9D": "2026-12-31", "56-incertezza": "2026-12-23", "88-IEF-fine-mese": "2026-12-31", "96-volatilità": "2026-12-31"}
assert set(CHIUSE) <= set(STRATEGIE)
V20 = next(x for x in G20.griglia() if x["nome"] == A.V20["20-vigilia"])
V50 = next(x for x in P50.VARIANTI if x["nome"] == A.V50["50-VIX9D"])
V56 = A.V56["56-incertezza"]
V88 = A.V88["88-IEF-fine-mese"]
V96 = A.V96["96-volatilità"]
PARTENZA = A.INIZIO_NUOVE                               # 18/12/2026: prima chiusura con un ordine possibile (come il paper)
NON_BLOCCANTI = {"IEF"}                                 # i prezzi dell'IEF di Yahoo servono solo per la misura nel giornale
# Le fonti di ogni strategia (revisione del 18/12, Medio 2): una fonte giu' ferma SOLO le strategie che la usano; le altre vanno avanti.
# La 20 usa solo il calendario (lo SPY di Yahoo se c'e', altrimenti il calendario pubblicato: `calendario`), come la 50 e la 56.
FONTI = {"20-vigilia": (), "50-VIX9D": ("VIX9D", "VIX"), "56-incertezza": ("EPU", "VIX_Y"), "88-IEF-fine-mese": ("SPY",),
         "96-volatilità": ("SPY",)}
assert set(FONTI) == set(STRATEGIE)
assert 1.0 <= LEVA <= LEVA_MASSIMA and 0.0 <= TASSO_PRESTITO < 0.5

QUI = Path(__file__).parent
F_STATO = QUI / "stato.json"
F_GIORNALE = QUI / "giornale.csv"
F_STATO_MD = QUI / "STATO_DEMO2.md"
FERMO = "FERMO"                                         # interruttore manuale: se il file stock/demo2/FERMO esiste, nessun ordine
COLONNE = ["data", "ora_ny", "minuti_alla_chiusura", "simbolo", "pesi", "quote_volute", "quantita_voluta", "posizione_prima", "ordine",
           "id_ordine", "prezzo_riferimento", "prezzo_eseguito", "quantita_eseguita", "stato", "valore_conto", "chiusura_del_giorno",
           "scarto_pb_su_chiusura", "note"]


def di(simbolo: str) -> list:
    """Le strategie che tengono `simbolo`."""
    return [s for s, x in STRATEGIE.items() if x == simbolo]


def fermi(parte: dict) -> float:
    """Le quote del fondo dei soldi fermi tenute da una parte (zero negli stati scritti prima del 2/1/2027)."""
    return float(parte.get("fermi", 0.0))


def chiusa_e_vuota(s: str, parte: dict) -> bool:
    return s in CHIUSE and abs(float(parte["quote"])) <= 1e-9 and abs(fermi(parte)) <= 1e-9


def campo_di(simbolo: str) -> str:
    """Dove una parte tiene quel simbolo: «fermi» per il fondo, «quote» per il simbolo della strategia."""
    return "fermi" if simbolo == PARCHEGGIO else "quote"


def quote_delle_parti(parti: dict, simbolo: str) -> float:
    """La somma delle quote di `simbolo` tenute dalle parti: deve tornare con la posizione vera del conto."""
    chi = parti if simbolo == PARCHEGGIO else [s for s in di(simbolo) if s in parti]
    return sum(float(parti[s].get(campo_di(simbolo), 0.0)) for s in chi)


def serve(simbolo: str, parti: dict, posizioni: dict) -> bool:
    """Senza il prezzo di `simbolo` il giro non si puo' fare: qualcuno lo tiene o lo puo' comprare. Lo SPY sempre; l'IEF solo se la sua strategia e'
    aperta o ne resta; il fondo mai (se il suo prezzo manca si usa l'ultimo saputo e oggi non si ordina)."""
    if simbolo == PARCHEGGIO:
        return False
    return simbolo == "SPY" or abs(posizioni.get(simbolo, 0.0)) > 1e-9 or any(not chiusa_e_vuota(s, parti[s]) for s in di(simbolo))


def fondo_non_torna(stato: dict, posizione: float) -> str | None:
    """Il fondo delle parti contro quello del conto (venduto a mano, diviso dal gestore). Ferma solo il fondo, con un allarme; lo SPY va avanti."""
    if PARCHEGGIO in (stato.get("in_volo") or {}):
        return None
    parti = quote_delle_parti(stato.get("parti") or {}, PARCHEGGIO)
    if abs(parti - posizione) <= TOLLERANZA_FONDO:
        return None
    return f"{PARCHEGGIO}: le parti hanno {parti:.4f} quote, il conto {posizione:.4f}: il fondo resta fermo finche' non torna (lo SPY va avanti)"


def prezzo_noto(noti, simbolo: str) -> dict | None:
    """L'ultimo prezzo saputo di `simbolo` scritto nello stato, o None se manca o e' illeggibile (uno stato rovinato qui non deve fermare lo SPY)."""
    try:
        x = noti[simbolo]
        p = {"prezzo": float(x["prezzo"]), "del": str(pd.Timestamp(x["del"]).date())}
        return p if p["prezzo"] > 0 and math.isfinite(p["prezzo"]) else None
    except (KeyError, TypeError, ValueError, IndexError):
        return None


def controlla_prezzo_fondo(prezzo: float, noto: dict | None, g: pd.Timestamp) -> None:
    """Il valore della parte, e quindi quanto SPY si compra, dipende dal prezzo del fondo: un numero strano si tratta come mancante (revisione del 2/1/2027)."""
    noto = noto or PREZZO_FONDO_NOTO
    giorni = max((g - pd.Timestamp(noto["del"])).days, 0)
    if abs(prezzo / noto["prezzo"] - 1) > SCARTO_PREZZO_FONDO + 0.0005 * giorni:
        raise ValueError(f"{prezzo:g} troppo lontano da {noto['prezzo']:g} del {noto['del']}")


def simboli_del_giro(parti: dict, posizioni: dict) -> tuple:
    """Il fondo entra nel giro solo se una strategia puo' usarlo o ce n'e' ancora."""
    con_fondo = bool(PARCHEGGIANO) or posizioni.get(PARCHEGGIO, 0.0) != 0 or any(fermi(p) != 0 for p in parti.values())
    return tuple(s for s in SIMBOLI if s != PARCHEGGIO or con_fondo)


def fonti_utili() -> set:
    """Le fonti che servono ad almeno una strategia aperta, più quelle della sola misura (NON_BLOCCANTI) e lo SPY di Yahoo, che serve sempre:
    al calendario (chiusure fuori programma) e alla misura del giornale. Se non arriva ferma solo chi lo dichiara in FONTI."""
    return {k for s, f in FONTI.items() if s not in CHIUSE for k in f} | NON_BLOCCANTI | {"SPY"}


def controlla_simbolo(simbolo: str) -> str:
    if simbolo not in SIMBOLI:
        raise Rifiuto(f"simbolo non permesso: {simbolo!r} (solo {', '.join(SIMBOLI)})")
    return simbolo


class Rifiuto(RuntimeError):
    """Un controllo di sicurezza ha detto no."""


def quantita_valida(q) -> bool:
    """Testo «123» o «123.456789012» (al massimo 9 decimali), maggiore di zero."""
    return isinstance(q, str) and QUANTITA.fullmatch(q) is not None and Decimal(q) > 0


def per_difetto(x: float) -> Decimal:
    """x per difetto a 4 decimali (zero se x <= 0); 1e-9 di tolleranza per i resti dei float (20 calcolato come 19,999999999999996)."""
    if not (x > 0) or not math.isfinite(x):
        return Decimal(0)
    return Decimal(repr(float(x) + 1e-9)).quantize(PASSO, rounding=ROUND_DOWN)


def testo_quantita(d) -> str:
    """Quantita' come testo senza esponente e senza zeri in coda («40», «13.9104»)."""
    s = format(Decimal(str(d)).normalize(), "f")
    return "0" if s in ("-0", "") else s


# ------------------------------------------------------------------ Alpaca (solo il demo)
def controlla_url(url: str) -> str:
    p = urlsplit(url)
    if p.scheme != "https" or p.hostname not in HOST_PERMESSI or p.hostname == HOST_VIETATO or p.port not in (None, 443):
        raise Rifiuto(f"indirizzo non permesso: {p.scheme}://{p.hostname} (solo il conto demo di Alpaca)")
    return url


class Alpaca:
    """Senza intestazioni di chiave: le aggiunge il proxy. Nessun rimando seguito (porterebbe la richiesta altrove)."""

    def __init__(self, sessione=None, indirizzo: str = INDIRIZZO_DEMO):
        if indirizzo.rstrip("/") != INDIRIZZO_DEMO:
            raise Rifiuto(f"indirizzo di Alpaca diverso dal conto demo: {indirizzo}")
        controlla_url(indirizzo)
        if sessione is None:
            import requests
            sessione = requests.Session()
        self.http = sessione
        self.base = INDIRIZZO_DEMO

    def _risposta(self, r, cosa: str):
        if r.status_code not in (200, 201):
            raise RuntimeError(f"Alpaca {cosa}: risposta {r.status_code} {str(getattr(r, 'text', ''))[:200]}")
        return r.json()

    def leggi(self, percorso: str, parametri: dict | None = None):
        if not percorso.startswith("/v2/"):
            raise Rifiuto("percorso di Alpaca non previsto")
        url = controlla_url(self.base + percorso)
        return self._risposta(self.http.get(url, params=parametri or {}, timeout=TIMEOUT_S, allow_redirects=False), percorso)

    def ordine_per_id_cliente(self, id_cliente: str):
        url = controlla_url(self.base + "/v2/orders:by_client_order_id")
        r = self.http.get(url, params={"client_order_id": id_cliente}, timeout=TIMEOUT_S, allow_redirects=False)
        if r.status_code == 404:
            return None
        return self._risposta(r, "ordine per id cliente")

    def ultimo_prezzo(self, simbolo: str) -> tuple[float, pd.Timestamp | None]:
        """(prezzo, ora dello scambio) dell'ultimo scambio sul circuito IEX."""
        controlla_simbolo(simbolo)
        url = controlla_url(f"{INDIRIZZO_DATI}/v2/stocks/{simbolo}/trades/latest")
        j = self._risposta(self.http.get(url, params={"feed": "iex"}, timeout=TIMEOUT_S, allow_redirects=False), "ultimo prezzo")
        ora = j["trade"].get("t")
        return float(j["trade"]["p"]), (pd.Timestamp(ora) if ora else None)

    def ordina(self, simbolo: str, quantita: str, lato: str, id_cliente: str) -> dict:
        """L'UNICO ordine che questo modulo sa mandare: SPY, IEF o il fondo BOXX, a mercato, valido per il giorno («day», mai «cls»: le frazioni Alpaca le
        accetta solo a mercato «day» in orario di borsa), quantita' frazionaria come testo, positiva, al massimo 9 decimali."""
        controlla_simbolo(simbolo)
        if lato not in ("buy", "sell") or not quantita_valida(quantita):
            raise Rifiuto("ordine non previsto")
        corpo = {"symbol": simbolo, "qty": quantita, "side": lato, "type": "market", "time_in_force": "day", "client_order_id": id_cliente}
        url = controlla_url(self.base + "/v2/orders")
        return self._risposta(self.http.post(url, json=corpo, timeout=TIMEOUT_S, allow_redirects=False), "ordine")


# ------------------------------------------------------------------ dati dei segnali (stesse fonti del paper)
def scarica_dati() -> dict:
    """Ogni fonte per conto suo; gli errori si raccolgono in dati["errori"] (un errore vero ferma gli ordini del giorno)."""
    out, errori = {}, {}
    for k, f in (("SPY", lambda: A._yahoo("SPY", A.DA_SCARICARE_96)), ("IEF", lambda: A._yahoo("IEF")), ("VIX9D", lambda: A._cboe("VIX9D")),
                 ("VIX", lambda: A._cboe("VIX")), ("EPU", A._fred_epu), ("VIX_Y", lambda: A._yahoo("^VIX", A.DA_SCARICARE_56))):
        if k not in fonti_utili():
            continue                                 # serve solo a una strategia chiusa
        try:
            out[k] = f()
        except Exception as e:                       # noqa: BLE001 - si scrive e si va avanti
            errori[k] = repr(e)[:160]
    out["errori"] = errori
    return out


def giorni_borsa(da: date, a: date) -> list:
    """Giorni di borsa in [da, a) dal calendario pubblicato (A.FESTIVI)."""
    out, d = [], pd.Timestamp(da).date()
    while d.weekday() >= 5 or d in A.FESTIVI:
        d += timedelta(days=1)
    while d < a:
        out.append(pd.Timestamp(d))
        d = A.prossimo_giorno(d)
    return out


def calendario(dati: dict, g: pd.Timestamp, adesso: datetime) -> tuple[pd.DatetimeIndex, list]:
    """Giorni di borsa chiusi prima di `g`: quelli dello SPY di Yahoo (vede anche le chiusure fuori programma) piu', se Yahoo e' indietro, quelli
    del calendario pubblicato fino al giorno prima di `g`."""
    note = []
    idx = pd.DatetimeIndex([])
    spy = dati.get("SPY")
    if spy is not None and len(spy):
        i = spy["Close"].astype(float).dropna().index
        idx = i[A.giorni_chiusi(i, adesso) & (i < g)]
    else:
        note.append("calendario: SPY di Yahoo non arrivato, uso il calendario pubblicato")
    inizio = (idx[-1] + pd.Timedelta(days=1)).date() if len(idx) else date(2025, 6, 1)
    agg = giorni_borsa(inizio, g.date())
    if len(idx) and agg:
        note.append(f"calendario: Yahoo fermo al {idx[-1].date()}, aggiunti {len(agg)} giorni dal calendario pubblicato")
    return pd.DatetimeIndex(list(idx) + agg), note


# ------------------------------------------------------------------ quota di ogni strategia alla chiusura di `g`
def quota_20(cal: pd.DatetimeIndex, g: pd.Timestamp) -> tuple[float, str]:
    """Finestre di A.linea_20 (P20.calendari, eventi_fondi, simula_gambe): SPY tenuto dalla chiusura dell'entrata alla chiusura dell'uscita.
    Alla chiusura di `g` la quota e' 1 se una finestra ha entrata <= g < uscita. Le finestre dipendono solo dalle date (prezzi tutti a 1) e si
    contano, come nel paper, su un calendario che parte dal 2/11/2026 (A.CALENDARIO_20): la finestra di Natale, cominciata il 17/12 prima
    della partenza, entra alla prima chiusura possibile (18/12) ed esce il 4/1/2027 come la regola; Capodanno si salta (revisione 18/12, Alto 1)."""
    if A.FINE_FESTIVI - g.date() < timedelta(days=45):
        raise Rifiuto("20: il calendario delle feste (FESTIVI del paper) finisce fra meno di 45 giorni: va allungato")
    uni = pd.Series(1.0, index=cal)
    righe, fin = A.linea_20(uni, V20, A.INIZIO_NUOVE, A.futuri(cal[-1]))
    spostate = dict((x, e0) for e0, x in righe.attrs.get("spostate", []))
    dentro = [(e, x) for e, x in fin if e <= g < x]
    if dentro:
        e, x = dentro[0]
        extra = f" (la regola entrava il {spostate[x].date()}, prima della partenza: entrata alla prima chiusura possibile)" if x in spostate else ""
        return 1.0, f"20: dentro la finestra {e.date()} -> {x.date()}{extra}"
    dopo = [(e, x) for e, x in fin if e > g]
    return 0.0, "20: fuori" + (f"; prossima finestra {dopo[0][0].date()} -> {dopo[0][1].date()}" if dopo else "")


def quota_50(cal: pd.DatetimeIndex, vix9d: pd.Series, vix: pd.Series, g: pd.Timestamp, adesso: datetime) -> tuple[float | None, str]:
    """P50.su_calendario e P50.segnale: segnale alla chiusura di t, ordine alla chiusura di t+1. Alla chiusura di `g` la quota e' il segnale del
    giorno di borsa prima (t = g-1). None = segnale non ancora pubblicato dal Cboe."""
    s9 = vix9d.astype(float).dropna()
    sv = vix.astype(float).dropna()
    s9, sv = s9[A.giorni_chiusi(s9.index, adesso)], sv[A.giorni_chiusi(sv.index, adesso)]
    d = {"VIX9D": P50.su_calendario(s9, cal), "VIX": P50.su_calendario(sv, cal)}
    sig = P50.segnale(d, V50)
    sig[sig.index > min(s9.index[-1], sv.index[-1])] = np.nan
    t = cal[-1]
    ult = f"ultimo segnale {sig.dropna().index[-1].date()} = {sig.dropna().iloc[-1]:.0f}" if sig.notna().any() else "nessun segnale"
    if g < PARTENZA:
        return 0.0, f"50: prima della partenza ({PARTENZA.date()}): zero; {ult}"
    s = sig.get(t, np.nan)
    if not np.isfinite(s):
        return None, f"50: manca il segnale del {t.date()} (Cboe: VIX9D fino al {s9.index[-1].date()}, VIX fino al {sv.index[-1].date()})"
    return float(s), f"50: segnale del {t.date()} = {s:.0f} (VIX9D {d['VIX9D'][t]:.2f}, VIX {d['VIX'][t]:.2f})"


def quota_56(cal: pd.DatetimeIndex, epu: pd.Series, vix_y: pd.DataFrame, g: pd.Timestamp, adesso: datetime,
             decise: dict) -> tuple[float, str, dict]:
    """P56.giorni_decisione, giorno_dati, serie_e5, v5_vix, segnali, eventi: decisione l'ultimo giorno di borsa della settimana con il dato fino
    al giorno prima, ordine alla chiusura. `decise` = pesi gia' presi dal demo (data -> peso): non cambiano piu'. Una decisione il cui dato non e'
    ancora pubblicato aspetta: intanto vale il peso di prima; quando il dato arriva si prende, alla chiusura di quel giro (lettura scritta nel
    README). Ritorna (peso in vigore alla chiusura di g, nota, decisioni nuove)."""
    nuove = {}
    fut = A.futuri(g)
    tutti = pd.DatetimeIndex(sorted({d for d in cal if d >= A.INIZIO_56} | {g} | set(fut)))
    with A._Periodo(A.INIZIO_56, min(g + pd.Timedelta(days=7), tutti[-1])):
        dec = [d for d in P56.giorni_decisione(tutti) if d <= g]
    e = epu.astype(float).dropna()
    vx = vix_y["Close"].astype(float).dropna()
    vx = vx[A.giorni_chiusi(vx.index, adesso) & (vx.index < g)]
    e_fin, v_fin = e.index.max(), vx.index.max()
    tutti_cal = pd.DatetimeIndex(sorted(set(cal) | set(tutti)))
    attesa = None
    for d in dec:
        k = str(d.date())
        if k in decise:
            continue
        c = P56.giorno_dati(d)
        prima = tutti_cal[tutti_cal < d]
        if not (e_fin >= c and v_fin >= prima[-1]):
            attesa = (d, c)
            break
        v = vx.copy()
        if v.index[-1] < c:                                    # il giorno dei dati e' una festa (come A.linea_56)
            v = pd.concat([v, pd.Series([np.nan], index=[c])])
        e5 = P56.serie_e5(e)
        s = P56.segnali(c, np.log(e5), np.log(P56.v5_vix(v)), e5)
        w = float(P56.eventi(V56, [d], {d: s}).iloc[0])
        nuove[k] = {"peso": w, "DZ4": float(s["DZ4"]), "dato_fino_al": str(c.date()), "preso_il": str(g.date())}
    tutte = {**decise, **nuove}
    in_vigore = [k for k in sorted(tutte) if pd.Timestamp(k) <= g]
    w = float(tutte[in_vigore[-1]]["peso"]) if in_vigore else 0.0
    nota = f"56: peso {w:.0f}" + (f" (decisione del {in_vigore[-1]}, DZ4 {tutte[in_vigore[-1]]['DZ4']:+.2f})" if in_vigore else " (nessuna decisione ancora: zero)")
    if nuove:
        nota += "; prese oggi: " + ", ".join(f"{k}={v['peso']:.0f}" for k, v in nuove.items())
    if attesa:
        nota += (f"; decisione del {attesa[0].date()} IN ATTESA del dato fino al {attesa[1].date()} (indice fino al {e_fin.date()}, VIX fino al "
                 f"{v_fin.date()}): tengo la quota di prima")
    return w, nota, nuove


def quota_88(cal: pd.DatetimeIndex, g: pd.Timestamp) -> tuple[float, str]:
    """P88.finestre (variante 3) sul calendario del paper: giorni chiusi dalla prima decisione (18/12/2026) + oggi + giorni futuri del calendario
    pubblicato. IEF tenuto dalla chiusura di T-3 alla chiusura di T0 (ultimo giorno di borsa del mese): peso 1 se entrata <= g < uscita."""
    if g < A.DECISIONE_88_96:
        return 0.0, f"88: prima della partenza ({A.DECISIONE_88_96.date()}): zero"
    tutti = pd.DatetimeIndex(sorted({d for d in cal if d >= A.DECISIONE_88_96} | {g} | set(A.futuri(g))))
    fin = [(tutti[a], tutti[b]) for a, b in P88.finestre(V88, tutti)]
    dentro = [(a, b) for a, b in fin if a <= g < b]
    if dentro:
        return 1.0, f"88: dentro la finestra {dentro[0][0].date()} -> {dentro[0][1].date()}"
    dopo = [(a, b) for a, b in fin if a > g]
    return 0.0, "88: fuori" + (f"; prossima finestra {dopo[0][0].date()} -> {dopo[0][1].date()}" if dopo else "")


def giorno_prima(g: pd.Timestamp) -> pd.Timestamp:
    """Il giorno di borsa prima di `g` dal calendario pubblicato (A.FESTIVI)."""
    return giorni_borsa((g - pd.Timedelta(days=10)).date(), g.date())[-1]


def controlla_fresco(spy: pd.DataFrame | None, g: pd.Timestamp, adesso: datetime) -> None:
    """Errore vero se l'ultima chiusura dello SPY di Yahoo (calendario della 88, segnale della 96) non e' quella del giorno di borsa prima di
    oggi: con un giorno mancante l'ultimo giorno del mese non si vedrebbe (revisione del 18/12, Medio 1)."""
    if spy is None or not len(spy):
        raise ValueError("SPY di Yahoo non arrivato")
    i = spy["AdjClose"].astype(float).dropna().index
    i = i[A.giorni_chiusi(i, adesso) & (i < g)]
    atteso = giorno_prima(g)
    if not len(i) or i[-1] != atteso:
        raise ValueError(f"SPY di Yahoo indietro: ultima chiusura {i[-1].date() if len(i) else '-'}, serve quella del {atteso.date()}")


def quota_96(spy: pd.DataFrame, g: pd.Timestamp, adesso: datetime) -> tuple[float, str]:
    """P96.segnale_soglia, PESO["V4"], posizioni (A._fine_mese_96 per l'ultimo giorno del mese): decisioni alla chiusura della prima decisione
    del paper (18/12/2026) e poi dell'ultimo giorno di borsa di ogni mese. La prova ordina all'apertura dopo; qui l'ordine va alle 15:40 del giorno
    di borsa dopo la decisione: il peso alla chiusura di g e' quello di P96.posizioni nella riga di g (tutte le decisioni prese prima di g)."""
    controlla_fresco(spy, g, adesso)
    c = spy["AdjClose"].astype(float).dropna()
    c = c[A.giorni_chiusi(c.index, adesso) & (c.index < g)]
    cal = c.index
    if A.DECISIONE_88_96 not in cal:
        return 0.0, f"96: prima della prima decisione (chiusura del {A.DECISIONE_88_96.date()}): zero"
    i0 = cal.get_loc(A.DECISIONE_88_96)
    if i0 < 1000 + 21:
        raise ValueError(f"96: servono almeno 1.021 giorni di borsa prima della decisione (ce ne sono {i0})")
    r = c.pct_change().to_numpy(float)
    dec = [i0] + [i for i in range(i0 + 1, len(cal)) if A._fine_mese_96(cal, i)]
    seg = {i: P96.segnale_soglia(r, i) for i in dec}
    pos = P96.posizioni(pd.DatetimeIndex(list(cal) + [g]), seg, P96.PESO[V96])
    w = float(pos[-1][0])
    vol, soglia = A._soglia_96(r, dec[-1])
    return w, f"96: peso {w:.0f} (decisione del {cal[dec[-1]].date()}: volatilità {vol:.4f}, soglia {soglia:.4f}, stati {seg[dec[-1]]})"


def quote_strategie(dati: dict, g: pd.Timestamp, adesso: datetime, stato: dict) -> tuple[dict, list, dict, list, dict]:
    """Peso (0 o 1) del suo simbolo per ognuna alla chiusura di `g`. Ritorna (pesi, note, decisioni nuove della 56, errori di tutto il giro,
    strategie ferme {strategia: motivi}). Una fonte non arrivata (FONTI), un calcolo fallito o la 50 senza il segnale del giorno prima fermano
    SOLO quella strategia (revisione del 18/12, Medio 2): tiene le sue quote e oggi non ordina; le altre vanno avanti. Una fonte che nessuna
    strategia dichiara ferma tutto il giro. L'attesa normale del dato FRED della 56 non ferma nemmeno la 56: tiene il peso di prima."""
    prima = stato.get("pesi", {})
    err = dati.get("errori", {})
    errori, ferme = [], {}
    note = [f"fonte {k} non arrivata (serve solo alla misura del giornale): {v}" for k, v in err.items() if k in NON_BLOCCANTI]
    for k, v in err.items():
        if k in NON_BLOCCANTI:
            continue
        chi = [s for s, f in FONTI.items() if k in f]
        if not chi:
            errori.append(f"fonte {k} non arrivata: {v} (nessuna strategia la dichiara: fermo tutto il giro)")
        for s in chi:
            if s not in CHIUSE:
                ferme.setdefault(s, []).append(f"fonte {k} non arrivata: {v}")
    cal, n0 = calendario(dati, g, adesso)
    note += n0
    pesi, nuove56 = {}, {}

    def prova(nome, f, servono=()):
        if nome in CHIUSE:                                    # chiusa dal proprietario: vale zero, senza guardare i suoi dati
            pesi[nome] = 0.0
            note.append(f"{nome[:2]}: chiusa dal proprietario il {CHIUSE[nome]}, peso 0")
            return None
        if nome in ferme:
            pesi[nome] = None
            return None
        if any(k not in dati for k in servono):
            pesi[nome] = None
            ferme.setdefault(nome, []).append(f"dati non arrivati ({', '.join(k for k in servono if k not in dati)})")
            return None
        try:
            out = f()
        except Rifiuto:
            raise
        except Exception as e:                               # noqa: BLE001
            pesi[nome] = None
            ferme.setdefault(nome, []).append(f"calcolo fallito {e!r}"[:200])
            return None
        return out

    x = prova("20-vigilia", lambda: quota_20(cal, g))
    if x:
        pesi["20-vigilia"], n = x
        note.append(n)
    x = prova("50-VIX9D", lambda: quota_50(cal, dati["VIX9D"], dati["VIX"], g, adesso), ("VIX9D", "VIX"))
    if x:
        pesi["50-VIX9D"], n = x
        note.append(n)
        if x[0] is None:
            ferme.setdefault("50-VIX9D", []).append(n)
    x = prova("56-incertezza", lambda: quota_56(cal, dati["EPU"], dati["VIX_Y"], g, adesso, stato.get("decisioni_56", {})), ("EPU", "VIX_Y"))
    if x:
        pesi["56-incertezza"], n, nuove56 = x
        note.append(n)
    x = prova("88-IEF-fine-mese", lambda: (controlla_fresco(dati.get("SPY"), g, adesso), quota_88(cal, g))[1], ("SPY",))
    if x:
        pesi["88-IEF-fine-mese"], n = x
        note.append(n)
    x = prova("96-volatilità", lambda: quota_96(dati["SPY"], g, adesso), ("SPY",))
    if x:
        pesi["96-volatilità"], n = x
        note.append(n)
    for s in STRATEGIE:
        if pesi.get(s) is None:
            pesi[s] = float(prima.get(s, 0.0))
            ferme.setdefault(s, ["peso non calcolato"])
        if s in ferme:
            note.append(f"{s}: FERMA oggi ({'; '.join(ferme[s])}): tiene le sue quote (mai oltre {min(LEVA, LEVA_MASSIMA):g} volte "
                        "il suo valore: l'eccesso si vende), nessun altro ordine per lei; le altre vanno avanti")
    return pesi, note, nuove56, errori, ferme


# ------------------------------------------------------------------ le parti (10.000 $ ciascuna) e le quantita'
def parti_iniziali(valore_conto: float) -> dict:
    """Lettura scelta (18/12): al primo giro ogni strategia riceve CAPITALE_PARTE in contanti; poi ogni parte e' un conto virtuale (contanti +
    quote frazionarie del suo simbolo) che segue solo i suoi ordini. Il resto del conto non si usa."""
    if valore_conto < CAPITALE_PARTE * len(STRATEGIE):
        raise Rifiuto(f"conto di {valore_conto:,.2f}: servono almeno {CAPITALE_PARTE * len(STRATEGIE):,.0f} per {len(STRATEGIE)} parti")
    return {s: {"simbolo": x, "capitale_iniziale": CAPITALE_PARTE, "contanti": CAPITALE_PARTE, "quote": 0.0} for s, x in STRATEGIE.items()}


def valore_parte(p: dict, prezzo: float, prezzo_fondo: float | None = None) -> float:
    """Contanti, quote del simbolo e quote del fondo dei soldi fermi. Se la parte ha del fondo il suo prezzo e' obbligatorio: senza, il valore sarebbe
    troppo basso e si comprerebbe la quantita' sbagliata."""
    f = fermi(p)
    if abs(f) > 1e-9 and not (prezzo_fondo and math.isfinite(prezzo_fondo) and prezzo_fondo > 0):
        raise Rifiuto(f"manca il prezzo di {PARCHEGGIO} e la parte ne ha {f:g} quote")
    return p["contanti"] + p["quote"] * prezzo + (f * prezzo_fondo if f else 0.0)


def interessi(parti: dict, giorni: int) -> tuple[dict, float]:
    """Prestito virtuale (21/12, leva 2): il debito del gruppo e' quanto i contanti delle parti, sommati, sono sotto zero (le parti fuori dal
    mercato prestano i loro contanti a quelle dentro, come in un conto vero che tiene solo queste parti e come nella prova 118). Paga
    TASSO_PRESTITO all'anno su GIORNI_TASSO giorni di calendario, diviso fra le parti con i contanti sotto zero in proporzione. Ritorna
    ({strategia: interesse in USD}, debito del gruppo). `giorni` <= 0: nessun interesse. Una strategia chiusa e vuota non è più nel gruppo: i suoi
    contanti fermi non coprono il debito delle altre (il gruppo misurato sul passato è quello delle strategie aperte)."""
    parti = {s: p for s, p in parti.items() if not chiusa_e_vuota(s, p)}
    neg = {s: -float(p["contanti"]) for s, p in parti.items() if float(p["contanti"]) < 0}
    debito = max(0.0, -sum(float(p["contanti"]) for p in parti.values()))
    if giorni <= 0 or debito <= 0 or not neg:
        return {}, debito
    tot = sum(neg.values())
    quanto = debito * TASSO_PRESTITO * giorni / GIORNI_TASSO
    return {s: quanto * v / tot for s, v in neg.items()}, debito


def paga_interessi(stato: dict, g: pd.Timestamp) -> list:
    """Interessi dal giorno dell'ultimo pagamento (`interessi_fino_al`) alla chiusura di `g`: sul debito tenuto da allora (contanti delle parti
    prima degli ordini di oggi). La prima volta (stato senza la data) segna solo la data. Ritorna le note."""
    ultimo = stato.get("interessi_fino_al")
    stato["interessi_fino_al"] = str(g.date())
    if not ultimo:
        return [f"prestito virtuale: conto degli interessi dal {g.date()}"]
    giorni = (g - pd.Timestamp(ultimo)).days
    q, debito = interessi(stato["parti"], giorni)
    for s, v in q.items():
        stato["parti"][s]["contanti"] -= v
        stato["parti"][s]["interessi_pagati"] = stato["parti"][s].get("interessi_pagati", 0.0) + v
    if q:
        return [f"prestito virtuale: {sum(q.values()):,.2f} $ di interessi per {giorni} giorni (debito del gruppo {debito:,.2f} $, "
                f"{TASSO_PRESTITO:.2%} su {GIORNI_TASSO}): " + ", ".join(f"{s[:2]} {v:.2f}" for s, v in q.items())]
    return []


def piano(parti: dict, pesi: dict, prezzi: dict, pos_prima: dict, potere: float, valore_conto: float, ferme=()) -> dict:
    """Per simbolo: quote volute per parte (frazionarie, mai oltre LEVA volte il valore della parte; una strategia in `ferme` tiene le sue quote, ma
    mai oltre LEVA volte il suo valore: vende l'eccesso, mai compra; `tagliate` = le ferme tagliate dal tetto), la
    somma e l'ordine in quote frazionarie (18/12: «Frazioni di quota»): un acquisto o una vendita parziale per difetto a 4 decimali (mai oltre
    la somma voluta), con somma voluta zero la vendita di tutta la posizione con la quantita' esatta di /v2/positions (`pos_prima`: testo o
    numero). Limiti: niente corti; leva al massimo LEVA sul valore di ogni parte (21/12); gli acquisti di tutti i simboli insieme al massimo il
    99,5% di `potere` (il potere d'acquisto della notte di Alpaca, o il contante se Alpaca non lo da'); valore di un ordine
    <= TETTO_ORDINE * conto; una differenza sotto MINIMO_ORDINE_USD non si ordina (tranne la vendita di tutto). `qta` = quantita' dell'ordine
    come testo ("" se nessun ordine), `diff` con il segno, `finale` = posizione dopo l'ordine. Il fondo dei soldi fermi non e' qui: `piano_fondo`."""
    if not (valore_conto > 0):
        raise Rifiuto("valore del conto non positivo")
    resto = max(potere, 0.0) * MARGINE_ACQUISTO
    out = {}
    for sim in (s for s in SIMBOLI if s != PARCHEGGIO):
        prezzo = prezzi[sim]
        if not (prezzo > 0 and math.isfinite(prezzo)):
            raise Rifiuto(f"prezzo di {sim} non valido")
        vol, tagliate = {}, []
        for s in di(sim):
            tetto_parte = min(LEVA, LEVA_MASSIMA) * max(valore_parte(parti[s], prezzo, prezzi.get(PARCHEGGIO)), 0.0) / prezzo
            if s in ferme:
                # revisione del 21/12, Alto 1: una parte ferma tiene le sue quote ma mai oltre LEVA volte il suo valore (a leva 2 i suoi
                # contanti sono sotto zero, e ogni discesa alzerebbe la sua leva): vende solo l'eccesso, non compra mai
                tiene = max(float(parti[s]["quote"]), 0.0)
                vol[s] = min(tiene, tetto_parte)
                if vol[s] < tiene - 1e-9:
                    tagliate.append(s)
            else:
                vol[s] = min(max(pesi[s], 0.0), 1.0) * tetto_parte
        somma = sum(vol.values())
        voluta, diff, finale, note = quantita_ordine(sim, somma, pos_prima[sim], prezzo, resto, valore_conto)
        resto -= max(float(diff), 0.0) * prezzo
        if tagliate:
            note.append(f"{sim}: ferme oltre {min(LEVA, LEVA_MASSIMA):g} volte il loro valore: {', '.join(tagliate)} vendono l'eccesso")
        out[sim] = _voce(vol, somma, voluta, diff, finale, tagliate, note)
    return out


def _voce(vol: dict, somma: float, voluta: Decimal, diff: Decimal, finale: Decimal, tagliate: list, note: list) -> dict:
    return {"volute": vol, "somma": somma, "voluta": float(voluta), "finale": float(finale), "diff": float(diff), "tagliate": tagliate,
            "qta": testo_quantita(abs(diff)) if diff else "", "lato": "buy" if diff > 0 else "sell" if diff < 0 else "", "note": note}


def piano_fondo(parti: dict, pesi: dict, prezzi: dict, pos_fondo, potere: float, valore_conto: float, ferme=()) -> dict:
    """Il fondo dei soldi fermi, da chiamare DOPO gli ordini sullo SPY, con le parti gia' aggiornate. Una strategia di PARCHEGGIANO fuori dal mercato (peso
    zero) e davvero vuota (nessuna quota del suo simbolo) tiene nel fondo QUOTA_FONDO del suo valore, mai piu' dei soldi che ha; se ha ancora quote
    (vendita non riuscita o in volo) non compra il fondo. Dentro il mercato (peso 1), o chiusa: zero. Ferma oggi: tiene quello che ha. Chi non e' in
    PARCHEGGIANO vende quello che ha. Differenze sotto SCARTO_FONDO_USD: niente."""
    prezzo = prezzi.get(PARCHEGGIO)
    if not (prezzo and prezzo > 0 and math.isfinite(prezzo)):
        raise Rifiuto(f"prezzo di {PARCHEGGIO} non valido")
    vol, note = {}, []
    for s, p in parti.items():
        tiene = max(fermi(p), 0.0)
        vol[s] = 0.0
        if s not in PARCHEGGIANO or s in CHIUSE:
            continue
        if s in ferme:
            vol[s] = tiene
        elif pesi[s] <= 0:
            if abs(float(p["quote"])) > 1e-9:
                vol[s] = tiene
                note.append(f"{PARCHEGGIO}: {s} ha ancora {p['quote']:g} quote di {p['simbolo']}: i soldi si parcheggiano al prossimo giro")
            else:
                vol[s] = max(valore_parte(p, prezzi[p["simbolo"]], prezzo), 0.0) * float(QUOTA_FONDO) / prezzo
                if tiene > 0 and abs(vol[s] - tiene) * prezzo < SCARTO_FONDO_USD:
                    vol[s] = tiene
    somma = sum(vol.values())
    resto = max(potere, 0.0) * MARGINE_ACQUISTO
    voluta, diff, finale, n = quantita_ordine(PARCHEGGIO, somma, pos_fondo, prezzo, resto, valore_conto)
    return _voce(vol, somma, voluta, diff, finale, [], note + n)


def fondo_sicuro(parti: dict, *argomenti) -> tuple[dict, str | None]:
    """`piano_fondo`, ma un suo rifiuto non ferma lo SPY: ognuno tiene il fondo che ha, nessun ordine, e il motivo si scrive."""
    try:
        return piano_fondo(parti, *argomenti), None
    except (Rifiuto, ArithmeticError, KeyError, TypeError, ValueError) as e:
        tiene = {s: fermi(p) for s, p in parti.items()}
        somma = sum(tiene.values())
        return (_voce(tiene, somma, per_difetto(somma), Decimal(0), Decimal(repr(somma)), [], []),
                f"{PARCHEGGIO}: conto dei soldi fermi non riuscito ({str(e)[:150]}): oggi il fondo resta com'e'")


def quantita_ordine(sim: str, somma: float, pos, prezzo: float, resto: float, valore_conto: float) -> tuple[Decimal, Decimal, Decimal, list]:
    """Da quante quote si vogliono (`somma`) a quante se ne ordinano, con tutti i limiti scritti in `piano`. Ritorna (voluta, differenza con il segno,
    posizione dopo l'ordine, note)."""
    voluta = per_difetto(somma)
    note = []
    try:
        pp = Decimal(str(pos))
    except InvalidOperation:
        raise Rifiuto(f"posizione di {sim} illeggibile: {pos!r}") from None
    if not pp.is_finite() or pp < 0:
        raise Rifiuto(f"posizione di {sim} non valida ({pos}): mai corti")
    if pp and pp.normalize().as_tuple().exponent < -9:
        raise Rifiuto(f"posizione di {sim} con piu' di 9 decimali ({pos}): Alpaca non accetterebbe la vendita esatta")
    tutto = voluta == 0 and pp > 0
    if tutto:
        diff = -pp                                        # vendita di tutta la posizione, quantita' esatta
    elif voluta > pp:
        diff = (voluta - pp).quantize(PASSO, rounding=ROUND_DOWN)
        massimo = per_difetto(resto / prezzo)
        if diff > massimo:
            note.append(f"{sim}: limite del potere d'acquisto della notte: {testo_quantita(diff)} -> {testo_quantita(massimo)}")
            diff = massimo
    else:
        diff = -((pp - voluta).quantize(PASSO, rounding=ROUND_DOWN))   # vendita parziale per difetto: resta >= la somma voluta
    tetto = per_difetto(TETTO_ORDINE * valore_conto / prezzo)
    if abs(diff) > tetto:
        note.append(f"{sim}: tetto dell'ordine ({TETTO_ORDINE:.0%} del conto): {testo_quantita(abs(diff))} -> {testo_quantita(tetto)}")
        diff, tutto = (tetto if diff > 0 else -tetto), False
    if diff and not tutto and float(abs(diff)) * prezzo < MINIMO_ORDINE_USD:
        note.append(f"{sim}: differenza di {testo_quantita(abs(diff))} quote (sotto {MINIMO_ORDINE_USD:.0f} $): nessun ordine")
        diff = Decimal(0)
    if pp + diff < 0:                                     # mai corti
        diff = -pp
    finale = pp + diff
    return voluta, diff, finale, note


def ripartisci(parti: dict, volute: dict, q_dopo: float, prezzo: float, fisse=(), campo: str = "quote") -> list:
    """Le parti di un simbolo tengono le loro quote volute scalate perche' la somma sia la posizione vera dopo l'ordine; la differenza di quote
    si paga al prezzo dato (eseguito, o di riferimento se non serviva un ordine). Le parti in `fisse` (strategie ferme oggi) tengono le loro
    quote e i resti degli arrotondamenti vanno alle altre; se le altre sono tutte a zero si scala tutto. `campo`: «quote», o «fermi» per il fondo
    dei soldi fermi. Ritorna le note."""
    fermi = {s: v for s, v in volute.items() if s in fisse}
    liberi = {s: v for s, v in volute.items() if s not in fisse}
    resto, somma = q_dopo - sum(fermi.values()), sum(liberi.values())
    if fermi and (somma <= 0 or resto < 0):
        fermi, liberi, resto, somma = {}, dict(volute), q_dopo, sum(volute.values())
    note = []
    if somma <= 0 and resto > 1e-9:
        # vendita di tutto eseguita in parte: quello che resta e' ancora di chi l'aveva, e si incassa solo il venduto (revisione del 2/1/2027, Alto 2)
        avevano = {s: max(float(parti[s].get(campo, 0.0)), 0.0) for s in liberi}
        if sum(avevano.values()) > 0:
            liberi, somma = avevano, sum(avevano.values())
            note.append(f"vendita eseguita in parte: {resto:g} quote restano a chi le aveva")
        else:
            note.append(f"posizione vera {q_dopo:g} con tutte le parti a zero: non assegnata alle parti")
    k = resto / somma if somma > 0 else 0.0
    for s, v in {**fermi, **{s: v * k for s, v in liberi.items()}}.items():
        parti[s]["contanti"] -= (v - float(parti[s].get(campo, 0.0))) * prezzo
        parti[s][campo] = v
    return note


# ------------------------------------------------------------------ file
def leggi_stato(f: Path = F_STATO) -> dict:
    if not f.exists():
        return {}
    return json.loads(f.read_text(encoding="utf-8"))


def scrivi_stato(stato: dict, f: Path = F_STATO) -> None:
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(stato, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    tmp.replace(f)


def leggi_giornale(f: Path = F_GIORNALE) -> list:
    if not f.exists():
        return []
    with f.open(encoding="utf-8") as h:
        return list(csv.DictReader(h))


def scrivi_giornale(righe: list, f: Path = F_GIORNALE) -> None:
    """File temporaneo e rinomina: un giro interrotto a meta' scrittura non taglia il giornale."""
    tmp = f.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=COLONNE)
        w.writeheader()
        for r in righe:
            w.writerow({c: r.get(c, "") for c in COLONNE})
    tmp.replace(f)


def completa_chiusure(righe: list, dati: dict, adesso: datetime) -> None:
    """Misura della differenza con l'asta di chiusura: alle righe con un ordine eseguito si aggiunge, quando c'e', la chiusura vera di quel giorno
    (Close di Yahoo del simbolo, non aggiustato) e lo scarto in punti base (positivo = costo: comprato sopra o venduto sotto la chiusura)."""
    chiusure = {}
    for sim in SIMBOLI:
        d = dati.get(sim)
        if d is not None and len(d):
            c = d["Close"].astype(float).dropna()
            chiusure[sim] = c[A.giorni_chiusi(c.index, adesso)]
    for r in righe:
        if r.get("chiusura_del_giorno") or not r.get("prezzo_eseguito") or r.get("simbolo") not in chiusure:
            continue
        c, d = chiusure[r["simbolo"]], pd.Timestamp(r["data"])
        if d in c.index:
            ch = float(c[d])
            segno = 1 if str(r.get("ordine", "")).startswith("buy") else -1
            r["chiusura_del_giorno"] = f"{ch:.4f}"
            r["scarto_pb_su_chiusura"] = f"{segno * (float(r['prezzo_eseguito']) / ch - 1) * 1e4:.2f}"


def scrivi_md(righe_giro: list, parti: dict, prezzi: dict, pesi: dict, note: list, f: Path = F_STATO_MD) -> None:
    r0 = righe_giro[0]
    p = "\n".join(f"| {s}{' (chiusa)' if s in CHIUSE else ''} | {x} | {pesi[s]:.0f} | {parti[s]['quote']:.4f} | {fermi(parti[s]):.4f} | "
                  f"{valore_parte(parti[s], prezzi[x], prezzi.get(PARCHEGGIO)):,.2f} | {parti[s]['capitale_iniziale']:,.2f} |" for s, x in STRATEGIE.items())
    o = "\n".join(f"* **{r['simbolo']}**: voluta {r['quantita_voluta']}, prima {r['posizione_prima']}, ordine {r['ordine']} (stato: **{r['stato']}**), "
                  f"prezzo di riferimento {r['prezzo_riferimento']}, eseguito {r['prezzo_eseguito'] or '-'}." for r in righe_giro)
    testo = (f"# Secondo conto demo: stato del giro\n\nGiro del **{r0['data']}** alle {r0['ora_ny']} di New York "
             f"({r0['minuti_alla_chiusura']} minuti alla chiusura). Scritto da `python3 -m stock.demo2.esegui`.\n\n"
             f"| strategia | simbolo | peso | quote tenute | soldi fermi: quote di {PARCHEGGIO} | valore della parte | capitale iniziale |\n"
             f"|---|---|---|---|---|---|---|\n{p}\n\n"
             f"{o}\n* Valore del conto: {r0['valore_conto']} USD (ogni parte parte da {CAPITALE_PARTE:,.0f} $ e tiene il suo simbolo a leva "
             f"{LEVA:g}: fino a {LEVA:g} volte il suo valore; il prestito e' virtuale, al {TASSO_PRESTITO:.2%} l'anno, gia' tolto dai contanti "
             f"delle parti; il resto del conto non si usa).\n\nNote:\n" + "\n".join(f"* {n}" for n in note) + "\n")
    tmp = f.with_suffix(".tmp")
    tmp.write_text(testo, encoding="utf-8")
    tmp.replace(f)


# ------------------------------------------------------------------ il giro
def _ny(s: str) -> datetime:
    return pd.Timestamp(s).tz_convert(A.NY).to_pydatetime()


def aspetta(cliente: Alpaca, id_ordine: str, dormi=time.sleep) -> dict:
    o = cliente.leggi(f"/v2/orders/{id_ordine}")
    passi = int(ATTESA_ESECUZIONE_S / PASSO_ATTESA_S)
    for _ in range(passi):
        if o.get("status") in TERMINALI:
            break
        dormi(PASSO_ATTESA_S)
        o = cliente.leggi(f"/v2/orders/{id_ordine}")
    return o


def impronta_conto(numero) -> str:
    """Impronta del numero di conto (mai il numero in chiaro: il repository e' pubblico)."""
    return hashlib.sha256(f"demo2:{numero}".encode()).hexdigest()[:16]


def _orario(orologio: dict) -> tuple[datetime, datetime, pd.Timestamp, float]:
    adesso, chiusura = _ny(orologio["timestamp"]), _ny(orologio["next_close"])
    return adesso, chiusura, pd.Timestamp(chiusura.date()), (chiusura - adesso).total_seconds() / 60.0


def _blocchi_orario(orologio: dict, minuti: float) -> list:
    """La finestra si conta dall'orario di chiusura dato da Alpaca: nei giorni di chiusura anticipata (13:00) il giro delle 15:40 salta."""
    b = []
    if not orologio.get("is_open"):
        b.append("mercato chiuso")
    if not (MINUTI_MIN <= minuti <= MINUTI_MAX):
        b.append(f"mancano {minuti:.1f} minuti alla chiusura (serve fra {MINUTI_MIN} e {MINUTI_MAX})")
    return b


def _posizioni_testo(posizioni: list) -> dict:
    """Quantita' esatte di /v2/positions (testo, frazionarie): la vendita di tutta la posizione usa questa quantita'."""
    out = {s: "0" for s in SIMBOLI}
    for p in posizioni:
        if p.get("symbol") in out:
            q = str(p.get("qty", ""))
            try:
                ok = Decimal(q).is_finite()
            except InvalidOperation:
                ok = False
            if not ok:
                raise Rifiuto(f"posizione di {p['symbol']} illeggibile ({q!r}): da guardare a mano")
            out[p["symbol"]] = q
    return out


def _posizioni(posizioni: list) -> dict:
    return {s: float(q) for s, q in _posizioni_testo(posizioni).items()}


def _esito(riga: dict, o: dict) -> float:
    q = float(o.get("filled_qty") or 0)
    riga["id_ordine"] = o.get("id", riga.get("id_ordine", ""))
    riga["stato"], riga["quantita_eseguita"] = o.get("status", "?"), testo_quantita(q)
    if o.get("filled_avg_price"):
        riga["prezzo_eseguito"] = f"{float(o['filled_avg_price']):.4f}"
    return q


def _metti_riga(righe: list, riga: dict) -> None:
    """Aggiorna la riga dello stesso giorno con lo stesso ordine, se c'e' gia'; altrimenti la aggiunge."""
    for r in righe:
        if r.get("data") == riga["data"] and riga.get("id_ordine") and r.get("id_ordine") == riga["id_ordine"]:
            r.update(riga)
            return
    righe.append(riga)


def id_del_giorno(g: pd.Timestamp, simbolo: str) -> str:
    return f"{PREFISSO_ID}{g.date()}-{controlla_simbolo(simbolo)}"


def giro(prova: bool = False, cliente: Alpaca | None = None, dati: dict | None = None, cartella: Path = QUI, dormi=time.sleep,
         stampa=print) -> dict:
    cliente = cliente or Alpaca()
    f_stato, f_giornale, f_md = cartella / F_STATO.name, cartella / F_GIORNALE.name, cartella / F_STATO_MD.name
    orologio = cliente.leggi("/v2/clock")
    adesso, _, g, minuti = _orario(orologio)
    conto = cliente.leggi("/v2/account")
    posizioni = cliente.leggi("/v2/positions")
    valore_conto, contante = float(conto["equity"]), float(conto["cash"])
    note, rifiuti, blocchi, guai_fondo = [], [], [], []
    try:
        potere = float(conto["regt_buying_power"])                # di notte: 2 x patrimonio - posizioni (Reg T)
        if not math.isfinite(potere):
            raise ValueError(potere)
    except (KeyError, TypeError, ValueError):
        potere = contante
        note.append("Alpaca non da' il potere d'acquisto della notte: acquisti fino al contante")
    altre = [p["symbol"] for p in posizioni if p.get("symbol") not in SIMBOLI]
    if altre:
        note.append(f"ATTENZIONE: il conto ha anche {altre}: non toccate")
    pos_t = _posizioni_testo(posizioni)                       # quantita' esatte (frazionarie dal 18/12)
    pos_f = {s: float(q) for s, q in pos_t.items()}
    for sim, q in pos_f.items():
        if q < 0:
            rifiuti.append(f"posizione corta su {sim} nel conto (da guardare a mano)")
    pos_prima = dict(pos_f)

    # identita' del conto e primo giro
    stato = leggi_stato(f_stato)
    righe = leggi_giornale(f_giornale)
    numero = conto.get("account_number")
    imp = impronta_conto(numero) if numero else None
    if not imp:
        rifiuti.append("Alpaca non da' il numero del conto: non posso controllare di essere sul secondo demo")
    if stato and (set(stato.get("parti") or {}) != set(STRATEGIE) or not isinstance(stato.get("in_volo"), dict)):
        raise Rifiuto(f"stato.json di un formato vecchio (parti {sorted(stato.get('parti') or {})}, non le {len(STRATEGIE)} di oggi): "
                      "da guardare e togliere a mano prima del giro; nessun ordine")
    if stato.get("parti"):
        if stato.get("impronta_conto") != imp:
            rifiuti.append("il conto non e' quello del primo giro (impronta diversa): chiavi di un altro conto?")
    else:
        if righe:
            rifiuti.append(f"manca stato.json ma il giornale ha {len(righe)} righe: non riparto da zero")
        for sim, q in pos_f.items():
            if q != 0:
                rifiuti.append(f"primo giro con {q:g} {sim} gia' nel conto: non sono quote di queste strategie")
        passati = cliente.leggi("/v2/orders", {"status": "all", "limit": 500, "direction": "desc"})
        if any(o.get("status") not in TERMINALI for o in passati):
            rifiuti.append("primo giro con ordini aperti nel conto")
        if any(str(o.get("client_order_id", "")).startswith(PREFISSO_ID) for o in passati):
            rifiuti.append("manca stato.json ma il conto ha ordini demo2-* passati: non riparto da zero")
        try:
            parti0 = parti_iniziali(valore_conto)
        except Rifiuto as e:
            rifiuti.append(str(e))
            parti0 = {s: {"simbolo": x, "capitale_iniziale": 0.0, "contanti": 0.0, "quote": 0.0} for s, x in STRATEGIE.items()}
        stato = {"creato": adesso.isoformat(), "capitale_iniziale_conto": valore_conto, "parti": parti0, "pesi": {}, "decisioni_56": {},
                 "giri": {}, "in_volo": {}, "impronta_conto": imp}
        note.append(f"primo giro: {len(STRATEGIE)} parti da {CAPITALE_PARTE:,.0f} $ (conto {valore_conto:,.2f}; il resto non si usa)")
    if rifiuti and not prova:
        raise Rifiuto("; ".join(rifiuti))
    parti = stato["parti"]
    stato.setdefault("in_volo", {})

    # ordini mandati da un giro prima (interrotto, o non chiusi in 60 s): si riconciliano con l'id del cliente
    for sim, volo in list(stato["in_volo"].items()):
        o = cliente.ordine_per_id_cliente(volo["id_cliente"])
        rv = dict(volo["riga"])
        chiuso = True
        if o is None:
            rv["stato"] = "ordine non arrivato ad Alpaca (giro interrotto)"
            note.append(f"ordine in volo {volo['id_cliente']}: non arrivato ad Alpaca")
        elif o.get("status") in TERMINALI:
            q = _esito(rv, o)
            if q > 0:
                note += ripartisci(parti, volo["volute"], volo["pos_prima"] + (q if volo["lato"] == "buy" else -q), float(o["filled_avg_price"]),
                                   volo.get("ferme", ()), campo_di(sim))
            note.append(f"ordine in volo {volo['id_cliente']}: {o.get('status')}, eseguite {q:g} (chiuso a questo giro)")
        else:
            chiuso = False
            motivo = f"ordine in volo {volo['id_cliente']} ancora «{o.get('status')}»"
            (guai_fondo if sim == PARCHEGGIO else blocchi).append(motivo)      # un ordine sul fondo non ferma lo SPY (revisione del 2/1/2027, Alto 1)
        if chiuso:
            del stato["in_volo"][sim]
            rv["note"] = (rv.get("note", "") + " | chiuso al giro dopo").strip(" |")
            _metti_riga(righe, rv)                             # il giro di oggi va avanti: l'id del giorno e del simbolo ferma un doppione

    dati = dati if dati is not None else scarica_dati()
    pesi, n, nuove56, errori, ferme = quote_strategie(dati, g, adesso, stato)
    note += n
    simboli = simboli_del_giro(parti, pos_f)
    prezzi, ore_prezzo, senza_prezzo = {}, {}, {}
    if not isinstance(stato.get("ultimi_prezzi"), dict):
        stato["ultimi_prezzi"] = {}
    noti = stato["ultimi_prezzi"]
    for sim in simboli:
        try:
            prezzi[sim], ore_prezzo[sim] = cliente.ultimo_prezzo(sim)
            if not (prezzi[sim] > 0 and math.isfinite(prezzi[sim])):
                raise ValueError(f"prezzo {prezzi[sim]}")
            if sim == PARCHEGGIO:
                controlla_prezzo_fondo(prezzi[sim], prezzo_noto(noti, sim), g)
        except Rifiuto:
            raise
        except Exception as e:                                 # noqa: BLE001 - il fondo, o l'IEF che nessuno usa, non fermano lo SPY
            if serve(sim, parti, pos_f):
                raise
            senza_prezzo[sim] = f"prezzo di {sim} non arrivato o sbagliato ({type(e).__name__}: {str(e)[:80]}): uso l'ultimo saputo, oggi non si compra {sim}"
            prezzi[sim], ore_prezzo[sim] = float((prezzo_noto(noti, sim) or (PREZZO_FONDO_NOTO if sim == PARCHEGGIO else {"prezzo": 1.0}))["prezzo"]), None
            if sim == PARCHEGGIO:
                note.append(senza_prezzo[sim])
        else:
            noti[sim] = {"prezzo": prezzi[sim], "del": str(g.date())}

    # controlli prima di ordinare: per tutto il giro (conto, orologio, posizioni, interruttore, ordini aperti), poi per simbolo; una fonte giu'
    # ferma solo le sue strategie (piano: tengono le loro quote), non il giro
    blocchi += rifiuti
    blocchi += [f"dati: {e}" for e in errori]
    if (cartella / FERMO).exists():
        blocchi.append("interruttore FERMO presente")
    blocchi += _blocchi_orario(orologio, minuti)
    if str(g.date()) in stato.get("giri", {}):
        blocchi.append("giro gia' fatto oggi")
    aperti = cliente.leggi("/v2/orders", {"status": "open", "symbols": ",".join(simboli)})
    sul_fondo = [o for o in aperti if o.get("symbol") == PARCHEGGIO]
    if len(aperti) > len(sul_fondo):
        blocchi.append(f"{len(aperti) - len(sul_fondo)} ordine/i gia' aperti su {'/'.join(s for s in simboli if s != PARCHEGGIO)}")
    if sul_fondo and not guai_fondo:
        guai_fondo.append(f"{len(sul_fondo)} ordine/i gia' aperti su {PARCHEGGIO}")
    if PARCHEGGIO in simboli and (x := fondo_non_torna(stato, pos_f[PARCHEGGIO])):
        guai_fondo.append(x)
    per_sim, per_ordine = {}, {}                               # motivi che valgono sempre; motivi che contano solo se c'e' un ordine da mandare
    for sim in simboli:
        b, c = [], []
        t = ore_prezzo[sim]
        limite = PREZZO_VECCHIO_FONDO_MIN if sim == PARCHEGGIO else PREZZO_VECCHIO_MIN
        if sim in senza_prezzo:
            c.append(senza_prezzo[sim])
        elif t is None or (pd.Timestamp(orologio["timestamp"]) - t) > pd.Timedelta(minutes=limite):
            c.append(f"prezzo di {sim} vecchio o senza ora ({t})")
        gia = [f"ordine {id_del_giorno(g, sim)} gia' mandato oggi"] if cliente.ordine_per_id_cliente(id_del_giorno(g, sim)) else []
        if sim == PARCHEGGIO:
            b += guai_fondo
        elif sim in stato["in_volo"]:
            b.append(f"ordine in volo su {sim}")
        if serve(sim, parti, pos_f):                           # SPY, e l'IEF se qualcuno lo tiene: come prima del fondo
            b, c = c + gia + b, []
        per_sim[sim], per_ordine[sim] = b, {"prezzo": c, "gia": [] if serve(sim, parti, pos_f) else gia}

    def motivi(sim: str) -> list:
        """Perche' oggi non si ordina su `sim`. Per il fondo e per l'IEF che nessuno usa prezzo e doppione contano solo se c'e' un ordine; per vendere TUTTO il
        fondo il suo prezzo non serve (revisione del 2/1/2027, Basso 7: se no la parte terrebbe lo SPY a leva 2 e anche il fondo)."""
        v = pl[sim]
        if not v["qta"]:
            return per_sim[sim]
        vende_tutto = sim == PARCHEGGIO and v["lato"] == "sell" and v["finale"] == 0
        return per_sim[sim] + ([] if vende_tutto else per_ordine[sim]["prezzo"]) + per_ordine[sim]["gia"]

    # interessi del prestito virtuale (21/12, leva 2): solo in un giro che non e' bloccato (o in prova, solo in memoria), prima del piano
    if prova or not blocchi:
        note += paga_interessi(stato, g)
    pl = piano(parti, pesi, prezzi, pos_t, potere, valore_conto, ferme)
    con_fondo = PARCHEGGIO in simboli
    if con_fondo:                                              # il fondo come andrebbe se lo SPY si eseguisse al prezzo di riferimento: in un giro vero si rifa' dopo
        finte = copy.deepcopy(parti)
        for sim in pl:
            ripartisci(finte, pl[sim]["volute"], pl[sim]["finale"], prezzi[sim], ferme)
        pl[PARCHEGGIO], guaio = fondo_sicuro(finte, pesi, prezzi, pos_t[PARCHEGGIO], potere, valore_conto, ferme)
        if prova and guaio:
            per_sim[PARCHEGGIO].append(guaio)
    for sim in simboli:
        if sim == PARCHEGGIO:
            continue
        note += pl[sim]["note"]
        vive = [s for s in di(sim) if not chiusa_e_vuota(s, parti[s])]
        if vive and all(s in ferme for s in vive):
            perche = "; ".join(f"{s}: {', '.join(ferme[s])}" for s in vive)
            if pl[sim]["tagliate"] and pl[sim]["lato"] == "sell":
                note.append(f"tutte le strategie su {sim} ferme oggi ({perche}): passa solo la vendita che riporta la leva a "
                            f"{min(LEVA, LEVA_MASSIMA):g}")
            else:
                per_sim[sim].append(f"tutte le strategie su {sim} ferme oggi ({perche})")

    righe_giro = []
    for sim in simboli:
        p = pl[sim]
        di_chi = PARCHEGGIANO if sim == PARCHEGGIO else di(sim)
        righe_giro.append({"data": str(g.date()), "ora_ny": adesso.strftime("%H:%M:%S"), "minuti_alla_chiusura": f"{minuti:.1f}", "simbolo": sim,
                           "pesi": "|".join(f"{s[:2]} soldi fermi" for s in di_chi) if sim == PARCHEGGIO else
                                   "|".join(f"{s[:2]}={pesi[s]:.0f}" + (" ferma" if s in ferme else "") for s in di_chi),
                           "quote_volute": "|".join(f"{s[:2]}={p['volute'][s]:.4f}" for s in di_chi),
                           "quantita_voluta": testo_quantita(p["finale"]), "posizione_prima": testo_quantita(pos_t[sim]),
                           "ordine": f"{p['lato']} {p['qta']}" if p["qta"] else "nessuno", "id_ordine": "",
                           "prezzo_riferimento": "" if sim in senza_prezzo else f"{prezzi[sim]:.4f}", "prezzo_eseguito": "", "quantita_eseguita": "",
                           "valore_conto": f"{valore_conto:.2f}"})

    if prova:
        stampa(f"PROVA giro per la chiusura del {g.date()} (ora {adesso:%H:%M} New York, {minuti:.0f} minuti alla chiusura)")
        stampa(f"conto {valore_conto:,.2f} USD, contante {contante:,.2f}, potere d'acquisto della notte {potere:,.2f}, leva {LEVA:g}, posizioni {pos_prima}, prezzi "
               + ", ".join(f"{s} {prezzi[s]:.2f}" for s in simboli))
        for s, x in STRATEGIE.items():
            stampa(f"  {s} ({x}): peso {pesi[s]:.0f}, parte {valore_parte(parti[s], prezzi[x], prezzi.get(PARCHEGGIO)):,.2f}, quote volute {pl[x]['volute'][s]:.4f}"
                   + (f", soldi fermi: {pl[PARCHEGGIO]['volute'][s]:.4f} {PARCHEGGIO}" if con_fondo and s in PARCHEGGIANO else ""))
        if con_fondo:
            note += pl[PARCHEGGIO]["note"]
        for r in righe_giro:
            b = blocchi + motivi(r["simbolo"])
            r["stato"] = "prova: nessun ordine" + (f" (lo rifiuterebbe: {'; '.join(b)})" if b else "")
            stampa(f"{r['simbolo']}: voluta {r['quantita_voluta']}, ordine che manderebbe: {r['ordine']} a mercato «day» - {r['stato']}")
        for x in note:
            stampa("  - " + x)
        return {"righe": righe_giro, "note": note, "pesi": pesi, "piano": pl, "blocchi": blocchi, "per_simbolo": {s: motivi(s) for s in simboli}, "ordini": []}

    ordini = []
    if not blocchi:
        stato["pesi"] = pesi
        stato.setdefault("decisioni_56", {}).update(nuove56)
    for r in righe_giro:
        sim = r["simbolo"]
        if sim == PARCHEGGIO:                                  # dopo lo SPY, con le parti come sono davvero adesso
            speso = sum(float(pl[x]["qta"]) * prezzi[x] for x in pl if x != sim and pl[x]["lato"] == "buy")
            pl[sim], guaio = fondo_sicuro(parti, pesi, prezzi, pos_t[sim], potere - speso, valore_conto, ferme)
            p = pl[sim]
            note += p["note"]
            per_sim[sim] += [guaio] if guaio else []
            r.update(quantita_voluta=testo_quantita(p["finale"]), ordine=f"{p['lato']} {p['qta']}" if p["qta"] else "nessuno",
                     quote_volute="|".join(f"{s[:2]}={p['volute'][s]:.4f}" for s in PARCHEGGIANO))
        p = pl[sim]
        b = blocchi + motivi(sim)
        if not b and p["qta"]:
            # subito prima dell'ordine: orologio, posizione e interruttore riletti (lo scarico dei dati puo' durare minuti)
            orologio2 = cliente.leggi("/v2/clock")
            _, _, g2, minuti2 = _orario(orologio2)
            b2 = _blocchi_orario(orologio2, minuti2)
            if g2 != g:
                b2.append("il giorno di borsa e' cambiato durante il giro")
            if _posizioni(cliente.leggi("/v2/positions"))[sim] != pos_f[sim]:
                b2.append(f"la posizione di {sim} e' cambiata durante il giro")
            if (cartella / FERMO).exists():
                b2.append("interruttore FERMO presente")
            if b2:
                b.append("finestra scaduta durante lo scarico dei dati: " + "; ".join(b2))
        if b:
            r["stato"] = "nessun ordine: " + "; ".join(b)
            continue
        if not p["qta"]:
            note += ripartisci(parti, p["volute"], pos_prima[sim], prezzi[sim], ferme, campo_di(sim))
            r["stato"] = "nessun ordine: posizione gia' giusta"
            continue
        lato, qta, idc = p["lato"], p["qta"], id_del_giorno(g, sim)
        r["stato"] = "mandato, esito non ancora letto"
        stato["in_volo"][sim] = {"id_cliente": idc, "data": r["data"], "volute": p["volute"], "pos_prima": pos_prima[sim], "lato": lato,
                                 "quantita": qta, "ferme": sorted(s for s in ferme if s in p["volute"]), "riga": {**r, "note": " | ".join(note)}}
        scrivi_stato(stato, f_stato)                          # su disco PRIMA di mandare: un giro interrotto lascia traccia
        try:
            ordine = cliente.ordina(sim, qta, lato, idc)
            ordini.append(ordine)
            r["id_ordine"] = ordine.get("id", "")
            o = aspetta(cliente, ordine["id"], dormi)
        except Exception as e:                                 # noqa: BLE001 - sul fondo il giro finisce lo stesso: la vendita dello SPY va scritta nel giornale
            if sim != PARCHEGGIO:
                raise
            r["stato"] = f"esito non letto ({type(e).__name__}: {str(e)[:120]}): si riconcilia al giro dopo"
            note.append(f"{sim}: {r['stato']}")
            stato["in_volo"][sim]["riga"] = {**r, "note": " | ".join(note)}
            continue
        q = _esito(r, o)
        if o.get("status") in TERMINALI:
            if q > 0:
                note += ripartisci(parti, p["volute"], pos_prima[sim] + (q if lato == "buy" else -q), float(o["filled_avg_price"]), ferme, campo_di(sim))
            if q < float(qta) - 1e-9:
                note.append(f"{sim}: ordine eseguito in parte: {q:g} su {qta}")
            del stato["in_volo"][sim]
        else:
            stato["in_volo"][sim]["riga"] = {**r, "note": " | ".join(note)}
            note.append(f"{sim}: ordine non chiuso dopo {ATTESA_ESECUZIONE_S} s: si chiude al giro dopo")
    if not blocchi:
        stato.setdefault("giri", {})[str(g.date())] = {r["simbolo"]: {"stato": r["stato"], "id_ordine": r["id_ordine"]} for r in righe_giro}

    for r in righe_giro:
        r["note"] = " | ".join(note)
        _metti_riga(righe, r)
    completa_chiusure(righe, dati, adesso)
    scrivi_giornale(righe, f_giornale)                         # prima il giornale, poi lo stato (vedi README: giro interrotto)
    scrivi_stato(stato, f_stato)
    scrivi_md(righe_giro, parti, prezzi, pesi, note, f_md)
    for r in righe_giro:
        stampa(f"giro {g.date()} {r['simbolo']}: {r['stato']} (voluta {r['quantita_voluta']}, prima {r['posizione_prima']}, ordine {r['ordine']})")
    for x in note:
        stampa("  - " + x)
    return {"righe": righe_giro, "note": note, "pesi": pesi, "piano": pl, "blocchi": blocchi, "per_simbolo": {s: motivi(s) for s in simboli}, "ordini": ordini}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Secondo conto demo: 20, 50, 56, 96 su SPY e 88 su IEF; i soldi fermi della 20 in BOXX")
    ap.add_argument("--prova", action="store_true", help="calcola e stampa, senza ordini e senza scrivere file")
    a = ap.parse_args(argv)
    try:
        giro(prova=a.prova)
    except Rifiuto as e:
        print(f"RIFIUTATO, nessun ordine: {e}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
