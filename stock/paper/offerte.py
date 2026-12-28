"""Sentinella delle offerte con la precedenza ai pacchetti sotto 100 azioni (prove 143, 210 e 211): ogni giro cerca nei testi SEC i moduli SC TO-I nuovi e li scrive in offerte_viste.csv.
Solo lettura, nessun ordine. «scambio» = la societa' da' azioni di una controllata (il caso della 210); «contanti» = riacquisto in dollari. Le parole sono solo un filtro: il documento va letto dalla sessione.
Uso: python3 -m stock.paper.offerte"""
import html, re, time
from datetime import date
from pathlib import Path
import pandas as pd, requests

FILE = Path(__file__).parent / "offerte_viste.csv"; INIZIO = "2026-12-14"          # niente prima: periodo chiuso (stock/VAULT.md)
TESTA = {"User-Agent": "ricerca-azioni contatto@example.com"}; COL = ["data", "societa", "cik", "tipo", "modulo", "indirizzo"]


def tipo(testo: str) -> str:
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", testo))).lower()
    if not re.search(r"odd[- ]lot", t): return "senza precedenza"
    return "scambio" if re.search(r"(split-off|exchange offer|offer(ing)? to exchange)", t) and re.search(r"(exchange ratio|for each share of|upper limit)", t) else "contanti"


def cerca(da=INIZIO, a=None, prendi=requests.get) -> pd.DataFrame:
    R, visti = [], set(); a = a or f"{date.today():%Y-%m-%d}"
    for q in ('"odd lot"', '"odd lots"', '"odd-lot"'):
        r = prendi("https://efts.sec.gov/LATEST/search-index", params=dict(q=q, forms="SC TO-I", dateRange="custom", startdt=da, enddt=a), headers=TESTA, timeout=30); r.raise_for_status(); time.sleep(.5)
        for h in r.json()["hits"]["hits"]:
            s = h["_source"]; n = s["adsh"]
            if n in visti or s.get("form", "SC TO-I") != "SC TO-I": continue          # solo il primo modulo, non le modifiche
            visti.add(n); cik = s["ciks"][0].lstrip("0"); R.append(dict(data=s["file_date"], societa=s["display_names"][0].split("  (CIK")[0], cik=cik, tipo="", modulo=n, indirizzo=f"https://www.sec.gov/Archives/edgar/data/{cik}/{n.replace('-', '')}/{h['_id'].split(':')[1]}"))
    return pd.DataFrame(R, columns=COL)


def main(prendi=requests.get, file=FILE):
    v = pd.read_csv(file, dtype=str, keep_default_na=False) if file.exists() else pd.DataFrame(columns=COL); n = cerca(prendi=prendi); n = n[~n.modulo.isin(v.modulo)].copy()
    for i, r in n.iterrows():
        x = prendi(r.indirizzo, headers=TESTA, timeout=30); time.sleep(.5); n.loc[i, "tipo"] = tipo(x.text) if x.status_code == 200 else "da leggere"
    if len(n) or not file.exists(): pd.concat([v, n], ignore_index=True).sort_values(["data", "modulo"]).to_csv(file, index=False)
    print("offerte nuove:", len(n), "| scambi:", int((n.tipo == "scambio").sum())); return n


if __name__ == "__main__": print(main().to_string())
