"""Prova 269: il numero SEC di ogni candidato (legame dai prezzi, poi elenco di oggi della SEC). Nessun rendimento."""
import json
import time
import urllib.request

import pandas as pd

from stock.ricerca.dati_comuni import DATI
from stock.ricerca.legame import attacca
from stock.ricerca.prova_269.universo import P, nomi

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def leggi_sec(url):
    time.sleep(1.05)
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


def main():
    f = P / "company_tickers.json"
    if not f.exists():
        f.write_bytes(leggi_sec("https://www.sec.gov/files/company_tickers.json"))
    oggi = {v["ticker"].replace("-", "."): v["cik_str"] for v in json.loads(f.read_text()).values()}
    c = pd.read_parquet(P / "candidati.parquet")
    c["posto"] = c.groupby("mese").dol3.rank(ascending=False)
    c = c[c.posto <= 800].copy()
    c["g"] = (pd.PeriodIndex(c.mese, freq="M").to_timestamp(how="end")).normalize()
    c = attacca(c, g="g", sim="sim")
    nl = c.cik.notna().mean()
    # dove il legame tace: lo stesso simbolo in un altro mese, poi l'elenco di oggi
    c = c.sort_values(["sim", "g"])
    c["cik"] = c.groupby("sim").cik.transform(lambda s: s.ffill().bfill())
    n = nomi()
    attivi = set(n.index[n.stato == "active"])
    manca = c.cik.isna()
    c.loc[manca, "cik"] = c.loc[manca, "sim"].map(lambda s: oggi.get(s) if (s in attivi or s not in n.index) else oggi.get(s)).astype("Int64")
    c[["mese", "sim", "cik", "dol3", "posto"]].to_parquet(P / "candidati_cik.parquet")
    x = c[c.cik.isna() & (c.posto <= 600)].sim.unique()
    (P / "senza_cik.txt").write_text(" ".join(sorted(x)))
    print("righe", len(c), "legame diretto", round(nl, 3), "con numero", round(c.cik.notna().mean(), 3), "simboli senza numero nei primi 600:", len(x))
    print(" ".join(sorted(x)))


if __name__ == "__main__":
    main()
