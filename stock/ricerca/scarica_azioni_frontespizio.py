"""Il numero di azioni scritto sul frontespizio dei bilanci (SEC, voce `dei:EntityCommonStockSharesOutstanding`), un trimestre con una richiesta sola («frames»).
Serve perché in `ricerca/dati/conti/` manca per 300-650 società l'anno, anche grandi (visto nella prova 253). Non tocca `conti/`.

Uso: python3 -m stock.ricerca.scarica_azioni_frontespizio
Scrive `ricerca/dati/azioni_frontespizio.parquet`: cik, data (a cui si riferisce il numero), azioni, adsh, depositato.
`depositato` viene da `conti/` tramite il numero del documento; dove il documento lì non c'è resta vuoto, e chi usa il dato deve aspettare almeno 75 giorni dalla `data` per non guardare avanti.
Chi ha più classi di azioni spesso scrive un numero per classe e qui non compare: il dato aiuta, non copre tutti."""
import time
from pathlib import Path

import pandas as pd
import requests

DATI = Path(__file__).with_name("dati")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/CY{}Q{}I.json"
FINE = "2024-12-31"


def trimestre(anno: int, q: int) -> pd.DataFrame:
    for k in range(4):
        r = requests.get(URL.format(anno, q), headers=UA, timeout=120)
        if r.ok or r.status_code == 404:
            break
        time.sleep(10 * (k + 1))
    if r.status_code == 404:
        return pd.DataFrame(columns=["cik", "data", "azioni", "adsh"])
    r.raise_for_status()
    d = pd.DataFrame(r.json()["data"]).rename(columns={"end": "data", "val": "azioni", "accn": "adsh"})
    return d[["cik", "data", "azioni", "adsh"]]


def main() -> None:
    parti = []
    for anno in range(2015, 2025):
        for q in (1, 2, 3, 4):
            d = trimestre(anno, q)
            parti.append(d)
            print(anno, q, len(d), flush=True)
            time.sleep(2)
    d = pd.concat(parti, ignore_index=True).drop_duplicates(["cik", "data", "adsh"])
    d = d[(d.data <= FINE) & (d.azioni > 0)]
    s = pd.concat([pd.read_parquet(f, columns=["adsh", "accettato"]).drop_duplicates("adsh") for f in sorted((DATI / "conti").glob("*.parquet"))]).drop_duplicates("adsh")
    d = d.merge(s.rename(columns={"accettato": "depositato"}), on="adsh", how="left").sort_values(["cik", "data"])
    d = d[~(d.depositato > pd.Timestamp("2024-12-31 23:59:59"))]
    d.to_parquet(DATI / "azioni_frontespizio.parquet", index=False)
    print("righe", len(d), "società", d.cik.nunique(), "con la data di deposito", round(d.depositato.notna().mean(), 3))


if __name__ == "__main__":
    main()
