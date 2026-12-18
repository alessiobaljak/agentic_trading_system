"""Secondo conto demo di Alpaca: le strategie promosse su ETF (decisioni del proprietario del 17 e del 18 dicembre 2026): 20-vigilia,
50-VIX9D, 56-incertezza e 96-volatilità tengono SPY o zero, 88-IEF-fine-mese tiene IEF o zero. Ognuna ha una parte fissa di 10.000 $
(18/12: «ognuno usi 10k al massimo»); il resto del conto resta in contanti e non si usa.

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
import csv
import hashlib
import json
import math
import sys
import time
from datetime import date, datetime, timedelta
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
SIMBOLI = ("SPY", "IEF")                                # lista chiusa: ogni altro simbolo e' rifiutato
CAPITALE_PARTE = 10_000.0                               # parte fissa di ogni strategia al primo giro (USD); il resto del conto non si usa
MINUTI_MIN, MINUTI_MAX = 5, 30                          # si ordina solo se mancano fra 5 e 30 minuti alla chiusura
TETTO_ORDINE = 1.10                                     # valore di un ordine <= 110% del valore del conto
MARGINE_CONTANTE = 0.995                                # si compra fino al 99,5% del contante (lo scarto di prezzo di un ordine a mercato)
ATTESA_ESECUZIONE_S = 60
PASSO_ATTESA_S = 2
TIMEOUT_S = 30
PREZZO_VECCHIO_MIN = 10                                 # un prezzo di riferimento piu' vecchio di 10 minuti blocca l'ordine
PREFISSO_ID = "demo2-"
TERMINALI = {"filled", "canceled", "expired", "rejected", "done_for_day", "replaced"}

STRATEGIE = {"20-vigilia": "SPY", "50-VIX9D": "SPY", "56-incertezza": "SPY", "88-IEF-fine-mese": "IEF", "96-volatilità": "SPY"}
assert set(STRATEGIE.values()) <= set(SIMBOLI)
V20 = next(x for x in G20.griglia() if x["nome"] == A.V20["20-vigilia"])
V50 = next(x for x in P50.VARIANTI if x["nome"] == A.V50["50-VIX9D"])
V56 = A.V56["56-incertezza"]
V88 = A.V88["88-IEF-fine-mese"]
V96 = A.V96["96-volatilità"]
PARTENZA = A.INIZIO_NUOVE                               # 18/12/2026: prima chiusura con un ordine possibile (come il paper)
NON_BLOCCANTI = {"IEF"}                                 # i prezzi dell'IEF di Yahoo servono solo per la misura nel giornale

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


def controlla_simbolo(simbolo: str) -> str:
    if simbolo not in SIMBOLI:
        raise Rifiuto(f"simbolo non permesso: {simbolo!r} (solo {', '.join(SIMBOLI)})")
    return simbolo


class Rifiuto(RuntimeError):
    """Un controllo di sicurezza ha detto no."""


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

    def ordina(self, simbolo: str, quantita: int, lato: str, id_cliente: str) -> dict:
        """L'UNICO ordine che questo modulo sa mandare: SPY o IEF, a mercato, valido per il giorno («day», mai «cls»), quantita' intera."""
        controlla_simbolo(simbolo)
        if lato not in ("buy", "sell") or not (isinstance(quantita, int) and quantita > 0):
            raise Rifiuto("ordine non previsto")
        corpo = {"symbol": simbolo, "qty": str(quantita), "side": lato, "type": "market", "time_in_force": "day", "client_order_id": id_cliente}
        url = controlla_url(self.base + "/v2/orders")
        return self._risposta(self.http.post(url, json=corpo, timeout=TIMEOUT_S, allow_redirects=False), "ordine")


# ------------------------------------------------------------------ dati dei segnali (stesse fonti del paper)
def scarica_dati() -> dict:
    """Ogni fonte per conto suo; gli errori si raccolgono in dati["errori"] (un errore vero ferma gli ordini del giorno)."""
    out, errori = {}, {}
    for k, f in (("SPY", lambda: A._yahoo("SPY", A.DA_SCARICARE_96)), ("IEF", lambda: A._yahoo("IEF")), ("VIX9D", lambda: A._cboe("VIX9D")),
                 ("VIX", lambda: A._cboe("VIX")), ("EPU", A._fred_epu), ("VIX_Y", lambda: A._yahoo("^VIX", A.DA_SCARICARE_56))):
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
    Alla chiusura di `g` la quota e' 1 se una finestra ha entrata <= g < uscita. Le finestre dipendono solo dalle date (prezzi tutti a 1)."""
    if A.FINE_FESTIVI - g.date() < timedelta(days=45):
        raise Rifiuto("20: il calendario delle feste (FESTIVI del paper) finisce fra meno di 45 giorni: va allungato")
    uni = pd.Series(1.0, index=cal)
    _, fin = A.linea_20(uni, V20, A.INIZIO_NUOVE, A.futuri(cal[-1]))
    dentro = [(e, x) for e, x in fin if e <= g < x]
    if dentro:
        e, x = dentro[0]
        return 1.0, f"20: dentro la finestra {e.date()} -> {x.date()}"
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


def quote_strategie(dati: dict, g: pd.Timestamp, adesso: datetime, stato: dict) -> tuple[dict, list, dict, list]:
    """Peso (0 o 1) del suo simbolo per ognuna alla chiusura di `g`. Ritorna (pesi, note, decisioni nuove della 56, errori veri).
    Errore vero = una fonte non arrivata, un calcolo fallito, la 50 senza il segnale del giorno prima: quel giorno NESSUN ordine (decisione
    della sessione principale, 17/12). L'attesa normale del dato FRED della 56 NON e' un errore: la 56 tiene il peso di prima, le altre vanno."""
    prima = stato.get("pesi", {})
    err = dati.get("errori", {})
    errori = [f"fonte {k} non arrivata: {v}" for k, v in err.items() if k not in NON_BLOCCANTI]
    note = [f"fonte {k} non arrivata (serve solo alla misura del giornale): {v}" for k, v in err.items() if k in NON_BLOCCANTI]
    cal, n0 = calendario(dati, g, adesso)
    note += n0
    pesi, nuove56 = {}, {}

    def prova(nome, f, servono=()):
        if any(k not in dati for k in servono):
            pesi[nome] = None
            note.append(f"{nome}: dati non arrivati ({', '.join(k for k in servono if k not in dati)})")
            return None
        try:
            out = f()
        except Rifiuto:
            raise
        except Exception as e:                               # noqa: BLE001
            pesi[nome] = None
            n = f"{nome}: calcolo fallito {e!r}"[:200]
            errori.append(n)
            note.append(n)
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
            errori.append(n)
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
            note.append(f"{s}: peso di prima ({pesi[s]:.0f}) solo per il calcolo: nessun ordine oggi")
    return pesi, note, nuove56, errori


# ------------------------------------------------------------------ le parti (10.000 $ ciascuna) e le quantita'
def parti_iniziali(valore_conto: float) -> dict:
    """Lettura scelta (18/12): al primo giro ogni strategia riceve CAPITALE_PARTE in contanti; poi ogni parte e' un conto virtuale (contanti +
    quote frazionarie del suo simbolo) che segue solo i suoi ordini. Il resto del conto non si usa."""
    if valore_conto < CAPITALE_PARTE * len(STRATEGIE):
        raise Rifiuto(f"conto di {valore_conto:,.2f}: servono almeno {CAPITALE_PARTE * len(STRATEGIE):,.0f} per {len(STRATEGIE)} parti")
    return {s: {"simbolo": x, "capitale_iniziale": CAPITALE_PARTE, "contanti": CAPITALE_PARTE, "quote": 0.0} for s, x in STRATEGIE.items()}


def valore_parte(p: dict, prezzo: float) -> float:
    return p["contanti"] + p["quote"] * prezzo


def piano(parti: dict, pesi: dict, prezzi: dict, pos_prima: dict, contante: float, valore_conto: float) -> dict:
    """Per simbolo: quote volute per parte (frazionarie, mai oltre il valore della parte), somma in quote intere (per difetto), limiti: niente
    corti, niente leva (gli acquisti di tutti i simboli insieme al massimo il 99,5% del contante), valore di un ordine <= TETTO_ORDINE * conto."""
    if not (valore_conto > 0):
        raise Rifiuto("valore del conto non positivo")
    resto = max(contante, 0.0) * MARGINE_CONTANTE
    out = {}
    for sim in SIMBOLI:
        prezzo = prezzi[sim]
        if not (prezzo > 0 and math.isfinite(prezzo)):
            raise Rifiuto(f"prezzo di {sim} non valido")
        vol = {s: min(max(pesi[s], 0.0), 1.0) * max(valore_parte(parti[s], prezzo), 0.0) / prezzo for s in di(sim)}
        somma = sum(vol.values())
        voluta = int(math.floor(somma + 1e-9))
        note = []
        pp = pos_prima[sim]
        massimo = pp + int(math.floor(resto / prezzo))
        finale = min(max(voluta, 0), max(massimo, 0))
        if finale != voluta:
            note.append(f"{sim}: limite del contante: {voluta} -> {finale}")
        diff = finale - pp
        tetto = int(math.floor(TETTO_ORDINE * valore_conto / prezzo))
        if abs(diff) > tetto:
            note.append(f"{sim}: tetto dell'ordine ({TETTO_ORDINE:.0%} del conto): {abs(diff)} -> {tetto}")
            diff = tetto if diff > 0 else -tetto
            finale = pp + diff
        if finale < 0:                                        # mai corti
            finale, diff = 0, -pp
        resto -= max(diff, 0) * prezzo
        out[sim] = {"volute": vol, "somma": somma, "voluta": voluta, "finale": finale, "diff": diff, "note": note}
    return out


def ripartisci(parti: dict, volute: dict, q_dopo: float, prezzo: float) -> list:
    """Le parti di un simbolo tengono le loro quote volute scalate perche' la somma sia la posizione vera dopo l'ordine; la differenza di quote
    si paga al prezzo dato (eseguito, o di riferimento se non serviva un ordine). Ritorna le note."""
    somma = sum(volute.values())
    k = q_dopo / somma if somma > 0 else 0.0
    note = []
    if somma <= 0 and q_dopo > 0:
        note.append(f"posizione vera {q_dopo:g} con tutte le parti a zero: non assegnata alle parti")
    for s, v in volute.items():
        nuova = v * k
        parti[s]["contanti"] -= (nuova - parti[s]["quote"]) * prezzo
        parti[s]["quote"] = nuova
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
    p = "\n".join(f"| {s} | {x} | {pesi[s]:.0f} | {parti[s]['quote']:.4f} | {valore_parte(parti[s], prezzi[x]):,.2f} | "
                  f"{parti[s]['capitale_iniziale']:,.2f} |" for s, x in STRATEGIE.items())
    o = "\n".join(f"* **{r['simbolo']}**: voluta {r['quantita_voluta']}, prima {r['posizione_prima']}, ordine {r['ordine']} (stato: **{r['stato']}**), "
                  f"prezzo di riferimento {r['prezzo_riferimento']}, eseguito {r['prezzo_eseguito'] or '-'}." for r in righe_giro)
    testo = (f"# Secondo conto demo: stato del giro\n\nGiro del **{r0['data']}** alle {r0['ora_ny']} di New York "
             f"({r0['minuti_alla_chiusura']} minuti alla chiusura). Scritto da `python3 -m stock.demo2.esegui`.\n\n"
             f"| strategia | simbolo | peso | quote tenute | valore della parte | capitale iniziale |\n|---|---|---|---|---|---|\n{p}\n\n"
             f"{o}\n* Valore del conto: {r0['valore_conto']} USD (le parti usano al massimo {CAPITALE_PARTE:,.0f} $ ciascuna più il loro "
             f"guadagno; il resto resta in contanti).\n\nNote:\n" + "\n".join(f"* {n}" for n in note) + "\n")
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


def _posizioni(posizioni: list) -> dict:
    out = {s: 0.0 for s in SIMBOLI}
    for p in posizioni:
        if p.get("symbol") in out:
            out[p["symbol"]] = float(p["qty"])
    return out


def _esito(riga: dict, o: dict) -> float:
    q = float(o.get("filled_qty") or 0)
    riga["id_ordine"] = o.get("id", riga.get("id_ordine", ""))
    riga["stato"], riga["quantita_eseguita"] = o.get("status", "?"), f"{q:g}"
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
    note, rifiuti, blocchi = [], [], []
    altre = [p["symbol"] for p in posizioni if p.get("symbol") not in SIMBOLI]
    if altre:
        note.append(f"ATTENZIONE: il conto ha anche {altre}: non toccate")
    pos_f = _posizioni(posizioni)
    for sim, q in pos_f.items():
        if q < 0:
            rifiuti.append(f"posizione corta su {sim} nel conto (da guardare a mano)")
        if abs(q - round(q)) > 1e-9:
            rifiuti.append(f"posizione di {sim} non intera ({q:g}): da guardare a mano")
    pos_prima = {s: int(round(q)) for s, q in pos_f.items()}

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
                note += ripartisci(parti, volo["volute"], volo["pos_prima"] + (q if volo["lato"] == "buy" else -q), float(o["filled_avg_price"]))
            note.append(f"ordine in volo {volo['id_cliente']}: {o.get('status')}, eseguite {q:g} (chiuso a questo giro)")
        else:
            chiuso = False
            blocchi.append(f"ordine in volo {volo['id_cliente']} ancora «{o.get('status')}»")
        if chiuso:
            del stato["in_volo"][sim]
            rv["note"] = (rv.get("note", "") + " | chiuso al giro dopo").strip(" |")
            _metti_riga(righe, rv)                             # il giro di oggi va avanti: l'id del giorno e del simbolo ferma un doppione

    dati = dati if dati is not None else scarica_dati()
    pesi, n, nuove56, errori = quote_strategie(dati, g, adesso, stato)
    note += n
    prezzi, ore_prezzo = {}, {}
    for sim in SIMBOLI:
        prezzi[sim], ore_prezzo[sim] = cliente.ultimo_prezzo(sim)
    pl = piano(parti, pesi, prezzi, pos_prima, contante, valore_conto)
    for sim in SIMBOLI:
        note += pl[sim]["note"]

    # controlli prima di ordinare: per tutto il giro, poi per simbolo
    blocchi += rifiuti
    blocchi += [f"dati: {e}" for e in errori]
    if (cartella / FERMO).exists():
        blocchi.append("interruttore FERMO presente")
    blocchi += _blocchi_orario(orologio, minuti)
    if str(g.date()) in stato.get("giri", {}):
        blocchi.append("giro gia' fatto oggi")
    aperti = cliente.leggi("/v2/orders", {"status": "open", "symbols": ",".join(SIMBOLI)})
    if aperti:
        blocchi.append(f"{len(aperti)} ordine/i gia' aperti su {'/'.join(SIMBOLI)}")
    per_sim = {}
    for sim in SIMBOLI:
        b = []
        t = ore_prezzo[sim]
        if t is None or (pd.Timestamp(orologio["timestamp"]) - t) > pd.Timedelta(minutes=PREZZO_VECCHIO_MIN):
            b.append(f"prezzo di {sim} vecchio o senza ora ({t})")
        if cliente.ordine_per_id_cliente(id_del_giorno(g, sim)):
            b.append(f"ordine {id_del_giorno(g, sim)} gia' mandato oggi")
        if sim in stato["in_volo"]:
            b.append(f"ordine in volo su {sim}")
        per_sim[sim] = b

    righe_giro = []
    for sim in SIMBOLI:
        p = pl[sim]
        lato = "buy" if p["diff"] > 0 else "sell"
        righe_giro.append({"data": str(g.date()), "ora_ny": adesso.strftime("%H:%M:%S"), "minuti_alla_chiusura": f"{minuti:.1f}", "simbolo": sim,
                           "pesi": "|".join(f"{s[:2]}={pesi[s]:.0f}" for s in di(sim)),
                           "quote_volute": "|".join(f"{s[:2]}={p['volute'][s]:.4f}" for s in di(sim)),
                           "quantita_voluta": p["finale"], "posizione_prima": pos_prima[sim],
                           "ordine": f"{lato} {abs(p['diff'])}" if p["diff"] else "nessuno", "id_ordine": "",
                           "prezzo_riferimento": f"{prezzi[sim]:.4f}", "prezzo_eseguito": "", "quantita_eseguita": "",
                           "valore_conto": f"{valore_conto:.2f}"})

    if prova:
        stampa(f"PROVA giro per la chiusura del {g.date()} (ora {adesso:%H:%M} New York, {minuti:.0f} minuti alla chiusura)")
        stampa(f"conto {valore_conto:,.2f} USD, contante {contante:,.2f}, posizioni {pos_prima}, prezzi "
               + ", ".join(f"{s} {prezzi[s]:.2f}" for s in SIMBOLI))
        for s, x in STRATEGIE.items():
            stampa(f"  {s} ({x}): peso {pesi[s]:.0f}, parte {valore_parte(parti[s], prezzi[x]):,.2f}, quote volute {pl[x]['volute'][s]:.4f}")
        for r in righe_giro:
            b = blocchi + per_sim[r["simbolo"]]
            r["stato"] = "prova: nessun ordine" + (f" (lo rifiuterebbe: {'; '.join(b)})" if b else "")
            stampa(f"{r['simbolo']}: voluta {r['quantita_voluta']}, ordine che manderebbe: {r['ordine']} a mercato «day» - {r['stato']}")
        for x in note:
            stampa("  - " + x)
        return {"righe": righe_giro, "note": note, "pesi": pesi, "piano": pl, "blocchi": blocchi, "per_simbolo": per_sim, "ordini": []}

    ordini = []
    if not blocchi:
        stato["pesi"] = pesi
        stato.setdefault("decisioni_56", {}).update(nuove56)
    for r in righe_giro:
        sim = r["simbolo"]
        p = pl[sim]
        b = blocchi + per_sim[sim]
        if not b and p["diff"] != 0:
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
        if p["diff"] == 0:
            note += ripartisci(parti, p["volute"], pos_prima[sim], prezzi[sim])
            r["stato"] = "nessun ordine: posizione gia' giusta"
            continue
        lato, qta, idc = ("buy" if p["diff"] > 0 else "sell"), abs(p["diff"]), id_del_giorno(g, sim)
        r["stato"] = "mandato, esito non ancora letto"
        stato["in_volo"][sim] = {"id_cliente": idc, "data": r["data"], "volute": p["volute"], "pos_prima": pos_prima[sim], "lato": lato,
                                 "quantita": qta, "riga": {**r, "note": " | ".join(note)}}
        scrivi_stato(stato, f_stato)                          # su disco PRIMA di mandare: un giro interrotto lascia traccia
        ordine = cliente.ordina(sim, qta, lato, idc)
        ordini.append(ordine)
        r["id_ordine"] = ordine.get("id", "")
        o = aspetta(cliente, ordine["id"], dormi)
        q = _esito(r, o)
        if o.get("status") in TERMINALI:
            if q > 0:
                note += ripartisci(parti, p["volute"], pos_prima[sim] + (q if lato == "buy" else -q), float(o["filled_avg_price"]))
            if q < qta:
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
    return {"righe": righe_giro, "note": note, "pesi": pesi, "piano": pl, "blocchi": blocchi, "per_simbolo": per_sim, "ordini": ordini}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Secondo conto demo: 20, 50, 56, 96 su SPY e 88 su IEF")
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
