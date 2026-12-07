"""Prova 181, i dati: le descrizioni delle monete da CoinGecko (interfaccia pubblica, gratuita, senza chiave, andando piano).

Uso: python3 -m research.programma7.centottantunesima_dati
Scrive in research/data/p7_181_descrizioni.json (fuori da git) e in research/programma7/risultati_centottantunesima/mappa_id.csv.
Si riprende da dove era arrivato (cache su file). Nessuna chiave, nessun servizio a pagamento.

Lettura delle regole (CENTOTTANTUNESIMA.md non dice come si passa dal simbolo di Binance all'id di CoinGecko): il simbolo base (senza USDT e
senza il prefisso 1000 o 1000000) si cerca in /coins/list; fra gli id con quel simbolo si prende quello con il rango di capitalizzazione
migliore (/coins/markets); se nessuno ha un rango, la moneta resta senza descrizione e fuori dalla prova. I contratti `_prima_del_`
(vecchie monete con lo stesso simbolo) restano fuori: non e' la moneta di oggi.
"""
from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantunesima"
DATI = QUI.parent / "data"
FILE = DATI / "p7_181_descrizioni.json"
BASE = "https://api.coingecko.com/api/v3"
PAUSA = 13.0                                 # secondi fra due richieste: piano, per stare sotto il limite gratuito


def chiama(percorso: str, **par) -> object:
    url = f"{BASE}{percorso}?{urllib.parse.urlencode(par)}"
    for tentativo in range(8):
        try:
            rq = urllib.request.Request(url, headers={"User-Agent": "ricerca-client", "Accept": "application/json"})
            with urllib.request.urlopen(rq, timeout=60) as r:
                out = json.loads(r.read())
            time.sleep(PAUSA)
            return out
        except urllib.error.HTTPError as e:
            attesa = 65 if e.code == 429 else 20 * (tentativo + 1)
            print(f"  http {e.code} su {percorso}, attendo {attesa}s", flush=True)
            time.sleep(attesa)
        except Exception as e:  # noqa: BLE001
            print(f"  errore {e!r} su {percorso}, attendo 20s", flush=True)
            time.sleep(20)
    raise RuntimeError(f"CoinGecko non risponde: {percorso}")


def base_di(simbolo: str) -> str | None:
    if "_prima_del_" in simbolo:
        return None
    b = simbolo[:-4] if simbolo.endswith("USDT") else simbolo
    b = re.sub(r"^(1000000|1000|1M)", "", b) if len(b) > 4 and re.match(r"^(1000000|1000|1M)", b) else b
    return b.lower()


def main() -> int:
    from research.programma6 import seconda as sc, terza as te
    RIS.mkdir(exist_ok=True)
    DATI.mkdir(exist_ok=True)
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    ever = ps["U"].any(axis=0)
    simboli = [s for s, e in zip(pan["simboli"], ever) if e]
    cache = json.loads(FILE.read_text()) if FILE.exists() else {"mappa": {}, "coins": {}}
    # 1) elenco degli id
    if "lista" not in cache:
        cache["lista"] = chiama("/coins/list")
        FILE.write_text(json.dumps(cache))
    per_simbolo: dict = {}
    for c in cache["lista"]:
        per_simbolo.setdefault(c["symbol"].lower(), []).append(c["id"])
    # 2) rango per candidato
    basi = {s: base_di(s) for s in simboli}
    cand_tot = sorted({i for b in basi.values() if b for i in per_simbolo.get(b, [])})
    rango = cache.setdefault("rango", {})
    da_fare = [i for i in cand_tot if i not in rango]
    print(f"simboli {len(simboli)}, candidati {len(cand_tot)}, rango da chiedere {len(da_fare)}", flush=True)
    for k in range(0, len(da_fare), 100):
        blocco = da_fare[k:k + 100]
        r = chiama("/coins/markets", vs_currency="usd", ids=",".join(blocco), per_page=250, page=1)
        visti = {x["id"]: x.get("market_cap_rank") for x in r}
        for i in blocco:
            rango[i] = visti.get(i)
        FILE.write_text(json.dumps(cache))
    # 3) mappa simbolo -> id
    mappa = {}
    for s in simboli:
        b = basi[s]
        c = [i for i in per_simbolo.get(b, [])] if b else []
        c = [i for i in c if rango.get(i)]
        mappa[s] = min(c, key=lambda i: (rango[i], i)) if c else None
    cache["mappa"] = mappa
    FILE.write_text(json.dumps(cache))
    ids = sorted({i for i in mappa.values() if i})
    print(f"con id {len(ids)} su {len(simboli)}", flush=True)
    # 4) descrizioni
    coins = cache.setdefault("coins", {})
    for n, i in enumerate(ids):
        if i in coins:
            continue
        r = chiama(f"/coins/{i}", localization="false", tickers="false", market_data="false", community_data="false",
                   developer_data="false", sparkline="false")
        coins[i] = {"description": (r.get("description") or {}).get("en", ""), "categories": r.get("categories") or [],
                    "name": r.get("name"), "symbol": r.get("symbol")}
        if n % 20 == 0:
            FILE.write_text(json.dumps(cache))
            print(f"  {n}/{len(ids)}", flush=True)
    cache["scaricato_il"] = time.strftime("%Y-%m-%d", time.gmtime())
    FILE.write_text(json.dumps(cache))
    with open(RIS / "mappa_id.csv", "w") as f:
        f.write("simbolo,id,rango,nome\n")
        for s in simboli:
            i = mappa[s]
            f.write(f"{s},{i or ''},{rango.get(i, '') if i else ''},{(coins.get(i, {}).get('name') or '').replace(',', ' ') if i else ''}\n")
    print("fatto", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
