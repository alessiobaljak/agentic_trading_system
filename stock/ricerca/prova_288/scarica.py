"""Scarico dei moduli da lda.gov senza chiave (limite 15 richieste al minuto). Riprende da dati/p288/avanzamento.json.
Per ogni anno Y (2014-2023) e trimestre: solo moduli con importo, depositati entro il 31 marzo di Y+1. Si tengono solo i campi che servono."""
import json, sys, time, fcntl, datetime as dt
from pathlib import Path
import requests

DIR = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p288")
DIR.mkdir(parents=True, exist_ok=True)
STATO = DIR / "avanzamento.json"
URL = "https://lda.gov/api/v1/filings/"
ANNI = range(2015, 2024)      # Y=2014 servirebbe solo alla scelta di aprile 2015, che non si può fare: i prezzi cominciano il 4/1/2016 (AMBIGUITA.md)
PERIODI = ["first_quarter", "second_quarter", "third_quarter", "fourth_quarter"]
PASSO = 4.2          # secondi fra l'inizio di due richieste: 14,3 al minuto


def diario(testo):
    with open(DIR / "diario.txt", "a") as f:
        f.write(f"{dt.datetime.utcnow():%Y-%m-%d %H:%M:%S} {testo}\n")


def riga(x):
    r, c = x.get("registrant") or {}, x.get("client") or {}
    return [x["filing_uuid"], x["filing_type"], x["filing_year"], x["filing_period"], x["income"], x["expenses"], x["dt_posted"],
            r.get("id"), r.get("name"), c.get("id"), c.get("name")]


def main():
    serratura = open(DIR / "serratura", "w")
    fcntl.flock(serratura, fcntl.LOCK_EX | fcntl.LOCK_NB)
    stato = json.loads(STATO.read_text()) if STATO.exists() else {}
    s = requests.Session(); s.headers["User-Agent"] = "ricerca-azioni contatto@example.com"
    prima, errori = 0.0, 0
    for anno in ANNI:
        for periodo in PERIODI:
            k = f"{anno}_{periodo}"
            st = stato.setdefault(k, {"pagina": 1, "fine": False, "totale": None})
            while not st["fine"]:
                time.sleep(max(0.0, prima + PASSO - time.time())); prima = time.time()
                q = {"filing_year": anno, "filing_period": periodo, "filing_amount_reported_min": 1,
                     "filing_dt_posted_before": f"{anno + 1}-04-01", "page": st["pagina"], "page_size": 25}
                try:
                    r = s.get(URL, params=q, timeout=120)
                    if r.status_code == 429:
                        attesa = int(r.headers.get("Retry-After", 60)) + 2; diario(f"429, attesa {attesa}s"); time.sleep(attesa); continue
                    r.raise_for_status(); d = r.json()
                except (requests.RequestException, ValueError) as e:
                    errori += 1; diario(f"errore {k} pagina {st['pagina']}: {type(e).__name__} {str(e)[:150]}")
                    if errori > 30: diario("troppi errori di fila, mi fermo"); sys.exit(1)
                    time.sleep(min(30 * errori, 600)); continue
                errori = 0
                with open(DIR / f"moduli_{anno}.jsonl", "a") as f:
                    f.write("".join(json.dumps(riga(x)) + "\n" for x in d["results"]))
                st["totale"] = d["count"]; st["fine"] = d["next"] is None; st["pagina"] += 1
                tmp = STATO.with_suffix(".tmp"); tmp.write_text(json.dumps(stato)); tmp.replace(STATO)
            diario(f"finito {k}: {st['totale']} moduli")
    diario("SCARICO COMPLETO")


if __name__ == "__main__":
    main()
