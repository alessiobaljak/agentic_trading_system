"""Secondo conto demo di Alpaca: le tre strategie promosse su ETF (decisione del proprietario del 17 dicembre 2026), 20-vigilia, 50-VIX9D e
56-incertezza. Tutte e tre tengono SPY o zero e decidono per la chiusura.

    python3 -m stock.demo2.esegui            # un giro (pensato per le 15:40 di New York dei giorni di borsa): al massimo UN ordine su SPY
    python3 -m stock.demo2.esegui --prova    # calcola tutto e stampa cosa farebbe: nessun ordine, nessun file scritto

Le regole e i segnali NON sono copiati qui: si importano dal paper a tavolino (stock/paper/aggiorna.py) e dalle prove (prova_020, prova_050,
prova_056), senza modificarli. Qui c'e' solo: la quota di SPY di ogni strategia alla chiusura di oggi, il capitale diviso in tre parti, un
ordine a mercato «day» per la differenza, il giornale.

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

# ------------------------------------------------------------------ costanti di sicurezza (non sono parametri di ricerca)
INDIRIZZO_DEMO = "https://paper-api.alpaca.markets"     # l'UNICO conto su cui si ordina
INDIRIZZO_DATI = "https://data.alpaca.markets"
HOST_PERMESSI = {"paper-api.alpaca.markets", "data.alpaca.markets"}
HOST_VIETATO = "api.alpaca.markets"                     # soldi veri: rifiutato sempre
SIMBOLO = "SPY"
MINUTI_MIN, MINUTI_MAX = 5, 30                          # si ordina solo se mancano fra 5 e 30 minuti alla chiusura
TETTO_ORDINE = 1.10                                     # valore di un ordine <= 110% del valore del conto
MARGINE_CONTANTE = 0.995                                # si compra fino al 99,5% del contante (lo scarto di prezzo di un ordine a mercato)
ATTESA_ESECUZIONE_S = 60
PASSO_ATTESA_S = 2
TIMEOUT_S = 30
PREZZO_VECCHIO_MIN = 10                                 # un prezzo di riferimento piu' vecchio di 10 minuti blocca l'ordine
PREFISSO_ID = "demo2-"
TERMINALI = {"filled", "canceled", "expired", "rejected", "done_for_day", "replaced"}

STRATEGIE = ("20-vigilia", "50-VIX9D", "56-incertezza")
V20 = next(x for x in G20.griglia() if x["nome"] == A.V20["20-vigilia"])
V50 = next(x for x in P50.VARIANTI if x["nome"] == A.V50["50-VIX9D"])
V56 = A.V56["56-incertezza"]
PARTENZA = A.INIZIO_NUOVE                               # 18/12/2026: prima chiusura con un ordine possibile per tutte e tre (come il paper)

QUI = Path(__file__).parent
F_STATO = QUI / "stato.json"
F_GIORNALE = QUI / "giornale.csv"
F_STATO_MD = QUI / "STATO_DEMO2.md"
FERMO = "FERMO"                                         # interruttore manuale: se il file stock/demo2/FERMO esiste, nessun ordine
COLONNE = ["data", "ora_ny", "minuti_alla_chiusura", "peso_20", "peso_50", "peso_56", "quote_20", "quote_50", "quote_56", "quantita_voluta",
           "posizione_prima", "ordine", "id_ordine", "prezzo_riferimento", "prezzo_eseguito", "quantita_eseguita", "stato", "valore_conto",
           "chiusura_del_giorno", "scarto_pb_su_chiusura", "note"]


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

    def ultimo_prezzo(self) -> tuple[float, pd.Timestamp | None]:
        """(prezzo, ora dello scambio) dell'ultimo scambio di SPY sul circuito IEX."""
        url = controlla_url(f"{INDIRIZZO_DATI}/v2/stocks/{SIMBOLO}/trades/latest")
        j = self._risposta(self.http.get(url, params={"feed": "iex"}, timeout=TIMEOUT_S, allow_redirects=False), "ultimo prezzo")
        ora = j["trade"].get("t")
        return float(j["trade"]["p"]), (pd.Timestamp(ora) if ora else None)

    def ordina(self, quantita: int, lato: str, id_cliente: str) -> dict:
        """L'UNICO ordine che questo modulo sa mandare: SPY, a mercato, valido per il giorno («day», mai «cls»), quantita' intera."""
        if lato not in ("buy", "sell") or not (isinstance(quantita, int) and quantita > 0):
            raise Rifiuto("ordine non previsto")
        corpo = {"symbol": SIMBOLO, "qty": str(quantita), "side": lato, "type": "market", "time_in_force": "day", "client_order_id": id_cliente}
        url = controlla_url(self.base + "/v2/orders")
        return self._risposta(self.http.post(url, json=corpo, timeout=TIMEOUT_S, allow_redirects=False), "ordine")


# ------------------------------------------------------------------ dati dei segnali (stesse fonti del paper)
def scarica_dati() -> dict:
    """Ogni fonte per conto suo: se una manca, la strategia che ne dipende tiene la quota di prima (le altre no)."""
    out, errori = {}, {}
    for k, f in (("SPY", lambda: A._yahoo("SPY")), ("VIX9D", lambda: A._cboe("VIX9D")), ("VIX", lambda: A._cboe("VIX")),
                 ("EPU", A._fred_epu), ("VIX_Y", lambda: A._yahoo("^VIX", A.DA_SCARICARE_56))):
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


def quote_strategie(dati: dict, g: pd.Timestamp, adesso: datetime, stato: dict) -> tuple[dict, list, dict, list]:
    """Peso di SPY (0 o 1) di ognuna alla chiusura di `g`. Ritorna (pesi, note, decisioni nuove della 56, errori veri).
    Errore vero = una fonte non arrivata, un calcolo fallito, la 50 senza il segnale del giorno prima: quel giorno NESSUN ordine (decisione
    della sessione principale, 17/12). L'attesa normale del dato FRED della 56 NON e' un errore: la 56 tiene il peso di prima, le altre vanno."""
    prima = stato.get("pesi", {})
    err = dati.get("errori", {})
    errori = [f"fonte {k} non arrivata: {v}" for k, v in err.items()]
    cal, note = calendario(dati, g, adesso)
    pesi, nuove56 = {}, {}
    try:
        pesi["20-vigilia"], n = quota_20(cal, g)
    except Rifiuto:
        raise
    except Exception as e:                                   # noqa: BLE001
        pesi["20-vigilia"], n = None, f"20: calcolo fallito {e!r}"[:200]
        errori.append(n)
    note.append(n)
    if "VIX9D" in dati and "VIX" in dati:
        try:
            pesi["50-VIX9D"], n = quota_50(cal, dati["VIX9D"], dati["VIX"], g, adesso)
            if pesi["50-VIX9D"] is None:
                errori.append(n)
        except Exception as e:                               # noqa: BLE001
            pesi["50-VIX9D"], n = None, f"50: calcolo fallito {e!r}"[:200]
            errori.append(n)
    else:
        pesi["50-VIX9D"], n = None, "50: dati del Cboe non arrivati"
    note.append(n)
    if "EPU" in dati and "VIX_Y" in dati:
        try:
            pesi["56-incertezza"], n, nuove56 = quota_56(cal, dati["EPU"], dati["VIX_Y"], g, adesso, stato.get("decisioni_56", {}))
        except Exception as e:                               # noqa: BLE001
            pesi["56-incertezza"], n = None, f"56: calcolo fallito {e!r}"[:200]
            errori.append(n)
    else:
        pesi["56-incertezza"], n = None, "56: indice o VIX non arrivati"
    note.append(n)
    for s in STRATEGIE:
        if pesi[s] is None:
            pesi[s] = float(prima.get(s, 0.0))
            note.append(f"{s}: peso di prima ({pesi[s]:.0f}) solo per il calcolo: nessun ordine oggi")
    return pesi, note, nuove56, errori


# ------------------------------------------------------------------ capitale in tre parti e quantita'
def parti_iniziali(valore_conto: float) -> dict:
    """Lettura scelta: al primo giro il valore del conto si divide in tre parti uguali, tutte in contanti; poi ogni parte e' un conto virtuale
    (contanti + quote frazionarie di SPY) che segue solo i suoi ordini."""
    terzo = valore_conto / 3.0
    return {s: {"capitale_iniziale": terzo, "contanti": terzo, "quote": 0.0} for s in STRATEGIE}


def valore_parte(p: dict, prezzo: float) -> float:
    return p["contanti"] + p["quote"] * prezzo


def piano(parti: dict, pesi: dict, prezzo: float, pos_prima: int, contante: float, valore_conto: float) -> dict:
    """Quote volute per parte (frazionarie), somma in quote intere (per difetto), limiti: niente corti, niente leva (al massimo quanto si
    compra con il contante), valore dell'ordine <= TETTO_ORDINE * valore del conto."""
    if not (prezzo > 0 and math.isfinite(prezzo)):
        raise Rifiuto("prezzo di SPY non valido")
    if not (valore_conto > 0):
        raise Rifiuto("valore del conto non positivo")
    vol = {s: max(pesi[s], 0.0) * max(valore_parte(parti[s], prezzo), 0.0) / prezzo for s in STRATEGIE}
    somma = sum(vol.values())
    voluta = int(math.floor(somma + 1e-9))
    note = []
    massimo = pos_prima + int(math.floor(max(contante, 0.0) * MARGINE_CONTANTE / prezzo))
    finale = min(max(voluta, 0), max(massimo, 0))
    if finale != voluta:
        note.append(f"limite del contante: {voluta} -> {finale}")
    diff = finale - pos_prima
    tetto = int(math.floor(TETTO_ORDINE * valore_conto / prezzo))
    if abs(diff) > tetto:
        note.append(f"tetto dell'ordine ({TETTO_ORDINE:.0%} del conto): {abs(diff)} -> {tetto}")
        diff = tetto if diff > 0 else -tetto
        finale = pos_prima + diff
    if finale < 0:                                            # mai corti
        finale, diff = 0, -pos_prima
    return {"volute": vol, "somma": somma, "voluta": voluta, "finale": finale, "diff": diff, "note": note}


def ripartisci(parti: dict, volute: dict, q_dopo: float, prezzo: float) -> list:
    """Le parti tengono le loro quote volute scalate perche' la somma sia la posizione vera dopo l'ordine; la differenza di quote si paga al
    prezzo dato (eseguito, o di riferimento se non serviva un ordine). Ritorna le note."""
    somma = sum(volute.values())
    k = q_dopo / somma if somma > 0 else 0.0
    note = []
    if somma <= 0 and q_dopo > 0:
        note.append(f"posizione vera {q_dopo:g} con tutte le parti a zero: non assegnata alle parti")
    for s in STRATEGIE:
        nuova = volute[s] * k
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
    (Close di Yahoo, non aggiustato) e lo scarto in punti base (positivo = costo: comprato sopra o venduto sotto la chiusura)."""
    spy = dati.get("SPY")
    if spy is None or not len(spy):
        return
    c = spy["Close"].astype(float).dropna()
    c = c[A.giorni_chiusi(c.index, adesso)]
    for r in righe:
        if r.get("chiusura_del_giorno") or not r.get("prezzo_eseguito"):
            continue
        d = pd.Timestamp(r["data"])
        if d in c.index:
            ch = float(c[d])
            segno = 1 if str(r.get("ordine", "")).startswith("buy") else -1
            r["chiusura_del_giorno"] = f"{ch:.4f}"
            r["scarto_pb_su_chiusura"] = f"{segno * (float(r['prezzo_eseguito']) / ch - 1) * 1e4:.2f}"


def scrivi_md(riga: dict, parti: dict, prezzo: float, note: list, f: Path = F_STATO_MD) -> None:
    p = "\n".join(f"| {s} | {riga[f'peso_{s[:2]}']} | {riga[f'quote_{s[:2]}']} | {valore_parte(parti[s], prezzo):,.2f} | "
                  f"{parti[s]['capitale_iniziale']:,.2f} |" for s in STRATEGIE)
    testo = (f"# Secondo conto demo: stato del giro\n\nGiro del **{riga['data']}** alle {riga['ora_ny']} di New York "
             f"({riga['minuti_alla_chiusura']} minuti alla chiusura). Scritto da `python3 -m stock.demo2.esegui`.\n\n"
             f"| strategia | peso SPY | quote volute | valore della parte | capitale iniziale |\n|---|---|---|---|---|\n{p}\n\n"
             f"* Quantità voluta: **{riga['quantita_voluta']}** quote di SPY; posizione prima: {riga['posizione_prima']}.\n"
             f"* Ordine: {riga['ordine']} (stato: **{riga['stato']}**), prezzo di riferimento {riga['prezzo_riferimento']}, eseguito "
             f"{riga['prezzo_eseguito'] or '-'}.\n* Valore del conto: {riga['valore_conto']} USD.\n\nNote:\n"
             + "\n".join(f"* {n}" for n in note) + "\n")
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


def _pos_spy(posizioni: list) -> float:
    pos = [p for p in posizioni if p.get("symbol") == SIMBOLO]
    return float(pos[0]["qty"]) if pos else 0.0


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
    altre = [p["symbol"] for p in posizioni if p.get("symbol") != SIMBOLO]
    if altre:
        note.append(f"ATTENZIONE: il conto ha anche {altre}: non toccate")
    pos_prima_f = _pos_spy(posizioni)
    if pos_prima_f < 0:
        rifiuti.append("posizione corta su SPY nel conto (da guardare a mano)")
    if abs(pos_prima_f - round(pos_prima_f)) > 1e-9:
        rifiuti.append(f"posizione di SPY non intera ({pos_prima_f:g}): da guardare a mano")
    pos_prima = int(round(pos_prima_f))

    # identita' del conto e primo giro
    stato = leggi_stato(f_stato)
    righe = leggi_giornale(f_giornale)
    numero = conto.get("account_number")
    imp = impronta_conto(numero) if numero else None
    if not imp:
        rifiuti.append("Alpaca non da' il numero del conto: non posso controllare di essere sul secondo demo")
    if stato.get("parti"):
        if stato.get("impronta_conto") != imp:
            rifiuti.append("il conto non e' quello del primo giro (impronta diversa): chiavi di un altro conto?")
    else:
        if righe:
            rifiuti.append(f"manca stato.json ma il giornale ha {len(righe)} righe: non riparto da zero")
        if pos_prima_f != 0:
            rifiuti.append(f"primo giro con {pos_prima_f:g} SPY gia' nel conto: non sono quote di queste strategie")
        passati = cliente.leggi("/v2/orders", {"status": "all", "limit": 500, "direction": "desc"})
        if any(o.get("status") not in TERMINALI for o in passati):
            rifiuti.append("primo giro con ordini aperti nel conto")
        if any(str(o.get("client_order_id", "")).startswith(PREFISSO_ID) for o in passati):
            rifiuti.append("manca stato.json ma il conto ha ordini demo2-* passati: non riparto da zero")
        stato = {"creato": adesso.isoformat(), "capitale_iniziale": valore_conto, "parti": parti_iniziali(valore_conto), "pesi": {},
                 "decisioni_56": {}, "giri": {}, "in_volo": None, "impronta_conto": imp}
        note.append(f"primo giro: conto {valore_conto:,.2f} diviso in tre parti da {valore_conto / 3:,.2f}")
    if rifiuti and not prova:
        raise Rifiuto("; ".join(rifiuti))
    parti = stato["parti"]

    # un ordine mandato da un giro prima (interrotto, o non chiuso in 60 s): si riconcilia con l'id del cliente
    volo = stato.get("in_volo")
    if volo:
        o = cliente.ordine_per_id_cliente(volo["id_cliente"])
        rv = dict(volo["riga"])
        if o is None:
            rv["stato"] = "ordine non arrivato ad Alpaca (giro interrotto)"
            note.append(f"ordine in volo {volo['id_cliente']}: non arrivato ad Alpaca")
            stato["in_volo"] = None
        elif o.get("status") in TERMINALI:
            q = _esito(rv, o)
            if q > 0:
                note += ripartisci(parti, volo["volute"], volo["pos_prima"] + (q if volo["lato"] == "buy" else -q), float(o["filled_avg_price"]))
            note.append(f"ordine in volo {volo['id_cliente']}: {o.get('status')}, eseguite {q:g} (chiuso a questo giro)")
            stato["in_volo"] = None
        else:
            blocchi.append(f"ordine in volo {volo['id_cliente']} ancora «{o.get('status')}»")
        if stato["in_volo"] is None:
            rv["note"] = (rv.get("note", "") + " | chiuso al giro dopo").strip(" |")
            _metti_riga(righe, rv)
            if o is not None:                                  # non arrivato: lo stesso giorno si puo' ancora ordinare
                stato.setdefault("giri", {})[volo["data"]] = {"stato": rv["stato"], "id_ordine": rv.get("id_ordine", "")}

    dati = dati if dati is not None else scarica_dati()
    pesi, n, nuove56, errori = quote_strategie(dati, g, adesso, stato)
    note += n
    prezzo, ora_prezzo = cliente.ultimo_prezzo()
    pl = piano(parti, pesi, prezzo, pos_prima, contante, valore_conto)
    note += pl["note"]

    # controlli prima di ordinare
    id_cliente = f"{PREFISSO_ID}{g.date()}"
    blocchi += rifiuti
    blocchi += [f"dati: {e}" for e in errori]
    if (cartella / FERMO).exists():
        blocchi.append("interruttore FERMO presente")
    blocchi += _blocchi_orario(orologio, minuti)
    if ora_prezzo is None or (pd.Timestamp(orologio["timestamp"]) - ora_prezzo) > pd.Timedelta(minutes=PREZZO_VECCHIO_MIN):
        blocchi.append(f"prezzo di riferimento vecchio o senza ora ({ora_prezzo})")
    if str(g.date()) in stato.get("giri", {}):
        blocchi.append("giro gia' fatto oggi")
    aperti = cliente.leggi("/v2/orders", {"status": "open", "symbols": SIMBOLO})
    if aperti:
        blocchi.append(f"{len(aperti)} ordine/i gia' aperti su SPY")
    if cliente.ordine_per_id_cliente(id_cliente):
        blocchi.append(f"ordine {id_cliente} gia' mandato oggi")

    lato = "buy" if pl["diff"] > 0 else "sell"
    testo_ordine = f"{lato} {abs(pl['diff'])}" if pl["diff"] else "nessuno"
    riga = {"data": str(g.date()), "ora_ny": adesso.strftime("%H:%M:%S"), "minuti_alla_chiusura": f"{minuti:.1f}",
            **{f"peso_{s[:2]}": f"{pesi[s]:.0f}" for s in STRATEGIE}, **{f"quote_{s[:2]}": f"{pl['volute'][s]:.4f}" for s in STRATEGIE},
            "quantita_voluta": pl["finale"], "posizione_prima": pos_prima, "ordine": testo_ordine, "id_ordine": "",
            "prezzo_riferimento": f"{prezzo:.4f}", "prezzo_eseguito": "", "quantita_eseguita": "", "valore_conto": f"{valore_conto:.2f}"}

    if prova:
        riga["stato"] = "prova: nessun ordine" + (f" (lo rifiuterebbe: {'; '.join(blocchi)})" if blocchi else "")
        stampa(f"PROVA giro per la chiusura del {g.date()} (ora {adesso:%H:%M} New York, {minuti:.0f} minuti alla chiusura)")
        stampa(f"conto {valore_conto:,.2f} USD, contante {contante:,.2f}, SPY in posizione {pos_prima}, prezzo {prezzo:.2f}")
        for s in STRATEGIE:
            stampa(f"  {s}: peso {pesi[s]:.0f}, parte {valore_parte(parti[s], prezzo):,.2f}, quote volute {pl['volute'][s]:.4f}")
        stampa(f"quantita' voluta {pl['finale']} (somma {pl['somma']:.4f}), ordine che manderebbe: {testo_ordine} a mercato «day»")
        stampa(riga["stato"])
        for x in note:
            stampa("  - " + x)
        return {"riga": riga, "note": note, "pesi": pesi, "piano": pl, "blocchi": blocchi, "ordine": None}

    ordine = None
    if not blocchi and pl["diff"] != 0:
        # subito prima dell'ordine: orologio, posizione e interruttore riletti (lo scarico dei dati puo' durare minuti)
        orologio2 = cliente.leggi("/v2/clock")
        _, _, g2, minuti2 = _orario(orologio2)
        b2 = _blocchi_orario(orologio2, minuti2)
        if g2 != g:
            b2.append("il giorno di borsa e' cambiato durante il giro")
        if _pos_spy(cliente.leggi("/v2/positions")) != pos_prima_f:
            b2.append("la posizione di SPY e' cambiata durante il giro")
        if (cartella / FERMO).exists():
            b2.append("interruttore FERMO presente")
        if b2:
            blocchi.append("finestra scaduta durante lo scarico dei dati: " + "; ".join(b2))
    if blocchi:
        riga["stato"] = "nessun ordine: " + "; ".join(blocchi)
    else:
        stato["pesi"] = pesi
        stato.setdefault("decisioni_56", {}).update(nuove56)
        if pl["diff"] == 0:
            note += ripartisci(parti, pl["volute"], pos_prima, prezzo)
            riga["stato"] = "nessun ordine: posizione gia' giusta"
        else:
            riga["stato"] = "mandato, esito non ancora letto"
            stato["in_volo"] = {"id_cliente": id_cliente, "data": riga["data"], "volute": pl["volute"], "pos_prima": pos_prima, "lato": lato,
                                "quantita": abs(pl["diff"]), "riga": {**riga, "note": " | ".join(note)}}
            scrivi_stato(stato, f_stato)                      # su disco PRIMA di mandare: un giro interrotto lascia traccia
            ordine = cliente.ordina(abs(pl["diff"]), lato, id_cliente)
            riga["id_ordine"] = ordine.get("id", "")
            o = aspetta(cliente, ordine["id"], dormi)
            q = _esito(riga, o)
            if o.get("status") in TERMINALI:
                if q > 0:
                    note += ripartisci(parti, pl["volute"], pos_prima + (q if lato == "buy" else -q), float(o["filled_avg_price"]))
                if q < abs(pl["diff"]):
                    note.append(f"ordine eseguito in parte: {q:g} su {abs(pl['diff'])}")
                stato["in_volo"] = None
            else:
                stato["in_volo"]["riga"] = {**riga, "note": " | ".join(note)}
                note.append(f"ordine non chiuso dopo {ATTESA_ESECUZIONE_S} s: si chiude al giro dopo")
        stato.setdefault("giri", {})[str(g.date())] = {"stato": riga["stato"], "id_ordine": riga["id_ordine"]}

    riga["note"] = " | ".join(note)
    _metti_riga(righe, riga)
    completa_chiusure(righe, dati, adesso)
    scrivi_giornale(righe, f_giornale)                         # prima il giornale, poi lo stato (vedi README: giro interrotto)
    scrivi_stato(stato, f_stato)
    scrivi_md(riga, parti, prezzo, note, f_md)
    stampa(f"giro {g.date()}: {riga['stato']} (voluta {pl['finale']}, prima {pos_prima}, ordine {testo_ordine})")
    for x in note:
        stampa("  - " + x)
    return {"riga": riga, "note": note, "pesi": pesi, "piano": pl, "blocchi": blocchi, "ordine": ordine}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Secondo conto demo: 20-vigilia, 50-VIX9D, 56-incertezza su SPY")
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
