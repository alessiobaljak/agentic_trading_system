"""Prova 326: scarica le tabelle degli indici S&P 500, 400 e 600 come erano su Wikipedia a ogni inizio anno (2016-2024).

Solo dati, nessun rendimento. Una richiesta ogni 10 secondi (il limite per chi non si identifica e' 10 al minuto),
con rispetto dell'attesa chiesta dal sito dopo un rifiuto. Uso: python3 -m stock.ricerca.prova_326.scarica_liste
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CARTELLA = Path(__file__).resolve().parents[1] / "dati" / "p326" / "liste"
NOME = "ricerca-azioni/1.0 (script)"
PAUSA = 60.0          # Wikimedia: al massimo 10 richieste al minuto a chi non si identifica; a 10 e poi a 20 secondi il 1° gennaio 2027 rifiutava dodici volte di seguito; a 40 secondi lo ha rifatto il 2 gennaio dopo 50 voci
PAGINE = {"500": "List of S&P 500 companies", "400": "List of S&P 400 companies", "600": "List of S&P 600 companies"}
_ultima = [0.0]


def chiedi(url: str, tentativi: int = 120) -> bytes | None:
    """Una richiesta educata: pausa fissa, attesa chiesta dal sito dopo un rifiuto, niente per una pagina che non c'e'."""
    for n in range(tentativi):
        time.sleep(max(0.0, PAUSA - (time.time() - _ultima[0])))
        _ultima[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": NOME}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            attesa = e.headers.get("Retry-After")
            time.sleep(int(attesa) + 5 if attesa and attesa.isdigit() else 60 * (n + 1))      # l'attesa chiesta dal sito, per intero
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(30 * (n + 1))
    raise RuntimeError("troppi rifiuti di seguito: mi fermo")


def main() -> None:
    CARTELLA.mkdir(parents=True, exist_ok=True)
    elenco = CARTELLA / "revisioni.json"
    fatte = json.loads(elenco.read_text()) if elenco.exists() else {}
    for indice, titolo in PAGINE.items():
        for anno in range(2016, 2025):
            chiave = f"{indice}_{anno}"
            if chiave not in fatte:
                q = urllib.parse.urlencode({"action": "query", "prop": "revisions", "titles": titolo, "rvlimit": 1,
                                            "rvstart": f"{anno}-01-01T00:00:00Z", "rvdir": "older", "rvprop": "ids|timestamp", "format": "json"})
                pagina = next(iter(json.loads(chiedi("https://en.wikipedia.org/w/api.php?" + q))["query"]["pages"].values()))
                r = pagina.get("revisions")
                fatte[chiave] = {"id": r[0]["revid"], "quando": r[0]["timestamp"]} if r else None
                elenco.write_text(json.dumps(fatte, indent=1))
            r, testo = fatte[chiave], CARTELLA / f"{chiave}.txt"
            if r and not testo.exists():
                q = urllib.parse.urlencode({"title": titolo, "oldid": r["id"], "action": "raw"})
                testo.write_bytes(chiedi("https://en.wikipedia.org/w/index.php?" + q))
            print(chiave, r, testo.stat().st_size if testo.exists() else "non esiste", flush=True)
    print("LISTE COMPLETE", flush=True)


if __name__ == "__main__":
    main()
