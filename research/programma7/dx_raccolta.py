"""Prova 170 (DX), raccolta in avanti (CENTOOTTAVA.md, «Chiusura delle ambiguita'», punto 2).

Nessun segnale, nessuno scarto con il perpetuo, nessun rendimento: dei perpetui si leggono solo i NOMI (elenco dei simboli del
pannello), mai i prezzi. Si scrivono due file:
  dx_pool_scelti.json  la scelta dei pool, fatta UNA volta (la prima volta che lo script gira) e poi sempre riletta
  dx_pool_giorni.json  per moneta e giorno UTC: [chiusura della barra aperta alle 22:00 o null, barre presenti nelle 24 ore
                       aperte dalle 23:00 del giorno prima alle 22:00]; i giorni gia' salvati non si riscrivono
Uso:  python3 -m research.programma7.dx_raccolta        (ogni lunedi', dal 2 dicembre 2026)
"""
import json
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import requests

QUI = Path(__file__).resolve().parent
SCELTI = QUI / "dx_pool_scelti.json"
GIORNI = QUI / "dx_pool_giorni.json"
ELENCO = "https://www.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/cex/alpha/all/token/list"
GT = "https://api.geckoterminal.com/api/v2"
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
RETI = {"56": "bsc", "1": "eth", "CT_501": "solana", "8453": "base", "CT_784": "sui-network",
        "42161": "arbitrum", "59144": "linea", "CT_195": "tron"}
SOGLIA_RISERVA = 100_000.0
PAUSA, ATTESA_429, TENTATIVI = 3.0, 25.0, 5
fallite = 0
_ultima = [0.0]


def chiama(url, params=None, ok401=False):
    """GET con 3 secondi fra le chiamate e 25 secondi dopo un 429. Restituisce (json|None, stato)."""
    global fallite
    stato = None
    for _ in range(TENTATIVI):
        att = PAUSA - (time.time() - _ultima[0])
        if att > 0:
            time.sleep(att)
        try:
            r = requests.get(url, params=params, headers=UA, timeout=40)
            stato = r.status_code
        except requests.RequestException:
            _ultima[0] = time.time()
            stato = "rete"
            time.sleep(ATTESA_429)
            continue
        _ultima[0] = time.time()
        if stato == 200:
            return r.json(), 200
        if stato == 429:
            time.sleep(ATTESA_429)
            continue
        if stato == 401 and ok401:
            return None, 401
        if stato == 404:
            return None, 404
        break
    fallite += 1
    return None, stato


def _leggi(p, difetto):
    return json.loads(p.read_text()) if p.exists() else difetto


def _scrivi(p, obj):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    tmp.replace(p)


def scegli_pool():
    """Elenco Alpha -> perpetuo (cexCoinName+USDT, poi symbol+USDT) -> un pool per moneta, il piu' grande, >= 100.000 dollari."""
    from research.programma6 import seconda
    nomi = set(seconda.pannello()["simboli"])          # solo i nomi dei perpetui
    r = requests.get(ELENCO, headers=UA, timeout=40).json()
    elenco = [t for t in r["data"] if t.get("listingCex")]
    out = {"data_scelta": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "n_elenco": len(elenco),
           "monete": {}, "non_trovate": [], "senza_pool": [], "sotto_soglia": []}
    for t in elenco:
        perp = None
        for cand in (t.get("cexCoinName"), t.get("symbol")):
            if cand and f"{cand}USDT".upper() in nomi:
                perp = f"{cand}USDT".upper()
                break
        if perp is None:
            out["non_trovate"].append(t.get("symbol"))
            continue
        rete = RETI.get(str(t["chainId"]))
        contratto = t["contractAddress"]
        if rete is None:
            out["senza_pool"].append([perp, f"rete sconosciuta {t['chainId']}"])
            continue
        j, st = chiama(f"{GT}/networks/{rete}/tokens/{contratto}/pools", {"page": 1})
        if not j or not j.get("data"):
            out["senza_pool"].append([perp, f"stato {st}"])
            continue
        best = max(j["data"], key=lambda p: float(p["attributes"].get("reserve_in_usd") or 0))
        riserva = float(best["attributes"].get("reserve_in_usd") or 0)
        base_id = best["relationships"]["base_token"]["data"]["id"].lower()
        lato = "base" if base_id.endswith(str(contratto).lower()) else "quote"
        voce = {"simbolo": t.get("symbol"), "rete": rete, "contratto": contratto, "pool": best["attributes"]["address"],
                "lato": lato, "riserva_usd": riserva, "pool_nato": best["attributes"].get("pool_created_at"),
                "offline": bool(t.get("offline")), "fullyDelisted": bool(t.get("fullyDelisted"))}
        if riserva < SOGLIA_RISERVA:
            out["sotto_soglia"].append([perp, riserva])
            continue
        if perp in out["monete"]:                      # un pool per moneta: tiene quello con piu' riserva
            if riserva <= out["monete"][perp]["riserva_usd"]:
                continue
        out["monete"][perp] = voce
    return out


def raccogli(perp, v, giorni_m, ora):
    """Scarica le barre orarie all'indietro; aggiunge solo i giorni nuovi e completi. Restituisce (n_nuovi, ok)."""
    barre = {}
    prima = None
    ultimo = max(giorni_m) if giorni_m else None
    stop_ts = None
    if ultimo:                                          # basta arrivare alle 23:00 del giorno prima dell'ultimo salvato
        d = datetime.strptime(ultimo, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        stop_ts = int((d - timedelta(hours=1)).timestamp())
    while True:
        par = {"aggregate": 1, "limit": 1000, "currency": "usd", "token": v["contratto"]}
        if prima:
            par["before_timestamp"] = prima
        j, st = chiama(f"{GT}/networks/{v['rete']}/pools/{v['pool']}/ohlcv/hour", par, ok401=bool(prima))
        if st == 401:
            break                                       # limite dei 180 giorni
        if j is None:
            return 0, False
        lista = j["data"]["attributes"]["ohlcv_list"]
        if not lista:
            break
        for b in lista:
            barre[int(b[0])] = float(b[4])
        t_min = min(int(b[0]) for b in lista)
        if len(lista) < 1000 or (stop_ts is not None and t_min <= stop_ts):
            break
        prima = t_min
    if not barre:
        return 0, True
    t_min = min(barre)
    nuovi = 0
    d0 = datetime.fromtimestamp(t_min, timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    d = d0
    while True:
        fine_finestra = int(d.timestamp()) + 22 * 3600           # apertura della barra delle 22:00
        inizio = fine_finestra - 23 * 3600                        # apertura delle 23:00 del giorno prima
        if fine_finestra + 3600 > ora:                            # barra delle 22:00 non ancora chiusa
            break
        chiave = d.strftime("%Y-%m-%d")
        if inizio >= t_min and chiave not in giorni_m:
            presenti = sum(1 for k in range(24) if inizio + 3600 * k in barre)
            giorni_m[chiave] = [barre.get(fine_finestra), presenti]
            nuovi += 1
        d += timedelta(days=1)
    return nuovi, True


def main():
    scelti = _leggi(SCELTI, None)
    if scelti is None:
        scelti = scegli_pool()
        _scrivi(SCELTI, scelti)
    giorni = _leggi(GIORNI, {})
    ora = int(time.time())
    for perp, v in sorted(scelti["monete"].items()):
        gm = giorni.setdefault(perp, {})
        raccogli(perp, v, gm, ora)
        _scrivi(GIORNI, giorni)                                   # dopo ogni moneta: un'interruzione non perde niente
    tutti = sorted(g for m in giorni.values() for g in m)
    conta = sorted(len(m) for m in giorni.values())
    print(f"monete: {len(giorni)} (non trovate {len(scelti['non_trovate'])}, senza pool {len(scelti['senza_pool'])}, "
          f"sotto soglia {len(scelti['sotto_soglia'])})")
    if conta:
        print(f"giorni salvati: {sum(conta)}; per moneta min {conta[0]}, mediana {conta[len(conta) // 2]}, max {conta[-1]}")
        print(f"primo giorno {tutti[0]}, ultimo giorno {tutti[-1]}")
    print(f"chiamate fallite: {fallite}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
