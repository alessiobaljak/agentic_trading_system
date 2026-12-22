"""Prova 144: scarica i file dei «fails to deliver» della SEC (data, CUSIP, simbolo, nome, prezzo), 2015-2024, due al mese.
Pubblicati circa 2-6 settimane dopo il giorno: dicono il simbolo di allora. Niente dati dal 2025. Intestazione generica, 3 s di pausa.
Lancio: python3 -B stock/ricerca/prova_144/scarica.py"""
import time
from pathlib import Path
import requests

OUT = Path(__file__).resolve().parent / "dati" / "ftd"
BASI = ("https://www.sec.gov/files/data/fails-deliver-data/",
        "https://www.sec.gov/files/data/frequently-requested-foia-document-fails-deliver-data/")
S = requests.Session()
S.headers.update({"User-Agent": "ricerca-azioni contatto@example.com"})


# file che la SEC tiene a un altro indirizzo (pagina «Fails-to-Deliver Data», letta il 22 dicembre 2026)
ALTRI = {"cnsfails201910a.zip": "data/fails-deliver-data/cnsfails201910a_0.zip"}
ALTRI.update({f"cnsfails2020{m}{h}.zip": f"node/add/data_distribution/cnsfails2020{m}{h}.zip" for m in ("02", "03", "04") for h in "ab"})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mancanti = []
    for a in range(2015, 2025):
        for m in range(1, 13):
            for meta in "ab":
                n = f"cnsfails{a}{m:02d}{meta}.zip"
                if (OUT / n).exists():
                    continue
                preso = False
                prove = ["https://www.sec.gov/files/" + ALTRI[n]] if n in ALTRI else [b + n for b in (BASI if a >= 2018 else BASI[::-1])]
                for url in prove:
                    for _ in range(20):
                        time.sleep(3)
                        r = S.get(url, timeout=120)
                        if r.status_code in (403, 429):
                            print(r.status_code, "attendo 240 s", flush=True)
                            time.sleep(240)
                            continue
                        break
                    if r.status_code == 200 and r.content[:2] == b"PK":
                        (OUT / n).write_bytes(r.content)
                        preso = True
                        break
                if not preso:
                    mancanti.append(n)
                    print("manca", n, flush=True)
            print(a, m, "fatto", flush=True)
    print("FINITO, mancanti:", mancanti, flush=True)


if __name__ == "__main__":
    main()
