"""Prova 304: i primi 2.000 destinatari di contratti (tipi A, B, C, D) per ogni trimestre solare, da USAspending. Al massimo 1 richiesta al secondo.
Uso: python3 -m stock.ricerca.prova_304.scarica  ->  stock/ricerca/dati/p304/destinatari.parquet"""
import time
from pathlib import Path

import pandas as pd
import requests

D = Path(__file__).resolve().parents[1] / "dati" / "p304"
URL = "https://api.usaspending.gov/api/v2/search/spending_by_category/recipient/"
PRIMO, ULTIMO = "2013Q3", "2024Q1"  # quelli che servono ai segnali da marzo 2016 a dicembre 2024 (vedi AMBIGUITA.md)


def trimestre(s, t):
    righe = []
    for pagina in range(1, 21):
        corpo = {"filters": {"award_type_codes": ["A", "B", "C", "D"], "time_period": [{"start_date": str(t.start_time.date()), "end_date": str(t.end_time.date())}]}, "limit": 100, "page": pagina}
        for prova in range(6):
            time.sleep(1.1)
            try:
                r = s.post(URL, json=corpo, timeout=180)
                if r.ok:
                    break
                errore = r.status_code
            except requests.RequestException as e:
                errore = type(e).__name__
            print(t, pagina, "riprovo", errore, flush=True)
            time.sleep(10 * (prova + 1))
        else:
            raise SystemExit(f"{t} pagina {pagina}: niente risposta")
        j = r.json()
        righe += [(str(t), x["recipient_id"], x["name"], x["code"], x["uei"], x["amount"]) for x in j["results"]]
        if not j["page_metadata"]["hasNext"]:
            break
    return pd.DataFrame(righe, columns=["trimestre", "recipient_id", "nome", "duns", "uei", "impegni"])


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers["User-Agent"] = "ricerca-azioni"
    tutti = pd.period_range(PRIMO, ULTIMO, freq="Q")
    for t in tutti:
        f = D / f"{t}.parziale"
        if not f.exists():
            x = trimestre(s, t)
            x.to_parquet(f, index=False)
            print(t, len(x), flush=True)
    P = pd.concat([pd.read_parquet(D / f"{t}.parziale") for t in tutti], ignore_index=True)
    P.to_parquet(D / "destinatari.parquet", index=False)
    for t in tutti:
        (D / f"{t}.parziale").unlink()
    print("FINITO", len(P), P.trimestre.nunique(), flush=True)
