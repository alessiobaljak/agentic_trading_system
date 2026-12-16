"""Scarico dei dati pubblici di Bitfinex per le prove 234, 235 e 236 (regole: DUECENTOTRENTAQUATTRESIMA.md, sezione Dati; 236 per il prestito).

* corti e lunghi a margine ogni ora: GET /v2/stats1/pos.size:1h:<COPPIA>:<LATO>/hist, 23 monete x 2 lati, da 1614013200000 (24 feb 2021);
* prestito in dollari: GET /v2/funding/stats/fUSD/hist, da 1546300800000 (1 gen 2019).
Si scarica SOLO fino al 31 dicembre 2024: ogni richiesta porta `end=1735689599999`, quindi nemmeno una riga del periodo chiuso
(da 1735689600000) viene ricevuta; in piu' si scartano per sicurezza le righe con ms >= 1735689600000.
Una richiesta ogni 6 secondi (qui 6,2). Errore o codice diverso da 200: attesa 60 secondi, fino a 5 tentativi, poi la serie e' "mancante".
Riprende da dove si e' fermato (stato in research/data/bitfinex/stato.json; file .pkl fuori da git).

Differenze dalle regole (non cambiano i numeri): l'indirizzo del prestito ignora `sort=1` e `start`, risponde dal piu' recente al piu' vecchio
e accetta al massimo 250 righe per richiesta (con 300 o piu' risponde 500), quindi si pagina all'indietro con `end` (l'ultimo ms ricevuto meno 1) finche' la pagina e' vuota o arriva a `start`; poi si ordina.

Uso: python3 -m research.programma7.scarico_bitfinex
"""
from __future__ import annotations

import hashlib
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import requests

RADICE = Path(__file__).resolve().parents[2]
DATI = RADICE / "research" / "data" / "bitfinex"
IMPRONTE = RADICE / "research" / "programma7" / "risultati_duecentotrentaquattresima" / "impronte_bitfinex.json"
BASE = "https://api-pub.bitfinex.com/v2"
FINE_MS = 1735689600000          # 1 gennaio 2025: da qui il periodo chiuso, mai ricevuto
INIZIO_POS = 1614013200000
INIZIO_PRESTITO = 1546300800000
PAUSA = 6.2
MONETE = {"tBTCUSD": "BTCUSDT", "tETHUSD": "ETHUSDT", "tLTCUSD": "LTCUSDT", "tXRPUSD": "XRPUSDT", "tADAUSD": "ADAUSDT",
          "tLINK:USD": "LINKUSDT", "tDOTUSD": "DOTUSDT", "tUNIUSD": "UNIUSDT", "tTRXUSD": "TRXUSDT", "tXLMUSD": "XLMUSDT",
          "tFILUSD": "FILUSDT", "tXMRUSD": "XMRUSDT", "tETCUSD": "ETCUSDT", "tZECUSD": "ZECUSDT", "tBCHN:USD": "BCHUSDT",
          "tIOTUSD": "IOTAUSDT", "tALGUSD": "ALGOUSDT", "tDSHUSD": "DASHUSDT", "tDOGE:USD": "DOGEUSDT", "tSOLUSD": "SOLUSDT",
          "tAVAX:USD": "AVAXUSDT", "tSHIB:USD": "1000SHIBUSDT", "tAPTUSD": "APTUSDT"}
LIMITE = 10000
LIMITE_PRESTITO = 250           # l'indirizzo del prestito risponde 500 con un limite sopra 250 (provato il 16 dicembre 2026)
_ultima = [0.0]


def _get(url: str):
    """Una richiesta con il ritmo e i tentativi delle regole. Restituisce (lista, tentativi) o (None, tentativi)."""
    for tent in range(1, 6):
        d = PAUSA - (time.time() - _ultima[0])
        if d > 0:
            time.sleep(d)
        _ultima[0] = time.time()
        try:
            r = requests.get(url, timeout=40)
            if r.status_code == 200:
                return r.json(), tent
            print(f"  codice {r.status_code} (tentativo {tent})", flush=True)
        except Exception as e:  # noqa: BLE001
            print(f"  errore {type(e).__name__} (tentativo {tent})", flush=True)
        time.sleep(60)
    return None, 5


def _stato() -> dict:
    f = DATI / "stato.json"
    return json.loads(f.read_text()) if f.exists() else {"serie": {}}


def _salva_stato(st: dict) -> None:
    (DATI / "stato.json.tmp").write_text(json.dumps(st, indent=1))
    (DATI / "stato.json.tmp").replace(DATI / "stato.json")


def _scrivi(f: Path, a: np.ndarray) -> None:
    t = f.with_suffix(".tmp")
    with t.open("wb") as fh:
        pickle.dump(a, fh, protocol=4)
    t.replace(f)


def scarica_avanti(nome: str, st: dict) -> None:
    """Corti/lunghi: pagine crescenti (sort=1, start); l'ultima pagina e' quella piu' corta del limite che arriva alla fine."""
    f = DATI / f"{nome}.pkl"
    cop, lato = nome.rsplit("_", 1)
    righe = pickle.loads(f.read_bytes()) if f.exists() else np.zeros((0, 2))
    s = st["serie"].setdefault(nome, {"richieste": 0, "stato": "in_corso"})
    if s["stato"] in ("finita", "mancante"):
        return
    while True:
        start = int(righe[-1, 0]) + 1 if len(righe) else INIZIO_POS
        url = f"{BASE}/stats1/pos.size:1h:{cop}:{lato}/hist?limit={LIMITE}&sort=1&start={start}&end={FINE_MS - 1}"
        dati, tent = _get(url)
        s["richieste"] += tent
        if dati is None or not isinstance(dati, list):
            s["stato"] = "mancante"
            _salva_stato(st)
            print(f"{nome}: MANCANTE", flush=True)
            return
        if not dati:
            break
        p = np.array(dati, dtype=float).reshape(len(dati), -1)
        p = p[p[:, 0] < FINE_MS]
        p = p[np.argsort(p[:, 0])]
        righe = np.vstack([righe, p]) if len(righe) else p
        _scrivi(f, righe)
        _salva_stato(st)
        if len(dati) < LIMITE and len(p) and p[-1, 0] >= FINE_MS - 2 * 3600 * 1000 * 12:
            break
        if len(p) == 0:
            break
    s["stato"] = "finita"
    _salva_stato(st)
    print(f"{nome}: {len(righe)} righe, richieste {s['richieste']}", flush=True)


def scarica_prestito(st: dict) -> None:
    nome = "fUSD_funding"
    f = DATI / f"{nome}.pkl"
    s = st["serie"].setdefault(nome, {"richieste": 0, "stato": "in_corso", "fine_corrente": FINE_MS - 1})
    if s["stato"] == "finita":
        return
    s["stato"] = "in_corso"                      # una serie mancante si riprova a ogni avvio
    righe = pickle.loads(f.read_bytes()) if f.exists() else np.zeros((0, 12))
    while True:
        end = int(s["fine_corrente"])
        url = f"{BASE}/funding/stats/fUSD/hist?limit={LIMITE_PRESTITO}&sort=1&start={INIZIO_PRESTITO}&end={end}"
        dati, tent = _get(url)
        s["richieste"] += tent
        if dati is None or not isinstance(dati, list):
            s["stato"] = "mancante"
            _salva_stato(st)
            print(f"{nome}: MANCANTE", flush=True)
            return
        if not dati:
            break
        p = np.array([[np.nan if v is None else v for v in r] for r in dati], dtype=float)
        p = p[p[:, 0] < FINE_MS]
        righe = np.vstack([righe, p]) if len(righe) else p
        s["fine_corrente"] = int(p[:, 0].min()) - 1
        _scrivi(f, righe)
        _salva_stato(st)
        if p[:, 0].min() <= INIZIO_PRESTITO:
            break
    o = np.argsort(righe[:, 0], kind="stable")
    righe = righe[o]
    righe = righe[righe[:, 0] >= INIZIO_PRESTITO]
    _, u = np.unique(righe[:, 0], return_index=True)
    righe = righe[np.sort(u)]
    _scrivi(f, righe)
    s["stato"] = "finita"
    _salva_stato(st)
    print(f"{nome}: {len(righe)} righe, richieste {s['richieste']}", flush=True)


def impronte(st: dict) -> dict:
    out = {"scritto": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "fine_ms_esclusa": FINE_MS, "pausa_secondi": PAUSA, "file": {}}
    for f in sorted(DATI.glob("*.pkl")):
        a = pickle.loads(f.read_bytes())
        s = st["serie"].get(f.stem, {})
        out["file"][f.name] = {"sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "righe": int(len(a)),
                               "primo_ms": int(a[0, 0]) if len(a) else None, "ultimo_ms": int(a[-1, 0]) if len(a) else None,
                               "richieste": s.get("richieste"), "stato": s.get("stato")}
    out["richieste_totali"] = int(sum(v.get("richieste", 0) for v in st["serie"].values()))
    out["mancanti"] = [k for k, v in st["serie"].items() if v.get("stato") == "mancante"]
    return out


def main() -> None:
    DATI.mkdir(parents=True, exist_ok=True)
    st = _stato()
    for cop in MONETE:
        for lato in ("long", "short"):
            scarica_avanti(f"{cop}_{lato}", st)
    scarica_prestito(st)
    IMPRONTE.parent.mkdir(parents=True, exist_ok=True)
    IMPRONTE.write_text(json.dumps(impronte(st), indent=1))
    print("SCARICO FINITO", flush=True)


if __name__ == "__main__":
    sys.exit(main())
