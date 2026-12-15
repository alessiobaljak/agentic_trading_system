"""Prova 64: scarica l'elenco Alpaca (attivi e usciti, TUTTE le borse: ARCA e BATS comprese) e i prezzi giornalieri dei fondi del campione.
Nessun rendimento calcolato qui. Dati in stock/ricerca/dati/p64_*. Fino al 31/12/2024 (vault).
    python3 -m stock.ricerca.prova_064.scarica elenco     # elenco intero -> dati/p64_elenco.csv
    python3 -m stock.ricerca.prova_064.scarica prezzi     # prezzi dei simboli del campione (campione.py) -> dati/p64_prezzi.csv.gz
"""
from __future__ import annotations
import sys
import pandas as pd
import requests
from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI, _barre_molti

URL = "https://paper-api.alpaca.markets/v2/assets"
ELENCO = DATI / "p64_elenco.csv"
PREZZI = DATI / "p64_prezzi.csv.gz"


def elenco() -> pd.DataFrame:
    if ELENCO.exists():
        return pd.read_csv(ELENCO, dtype=str, keep_default_na=False)
    righe = []
    for stato in ("active", "inactive"):
        r = requests.get(URL, params={"status": stato, "asset_class": "us_equity"}, timeout=120)
        r.raise_for_status()
        for a in r.json():
            righe.append({"simbolo": a["symbol"], "borsa": a.get("exchange", ""), "stato": stato, "nome": a.get("name", "")})
    d = pd.DataFrame(righe).drop_duplicates(["simbolo", "stato"])
    d.to_csv(ELENCO, index=False)
    return d


def prezzi(simboli: list[str]) -> pd.DataFrame:
    if PREZZI.exists():
        return pd.read_csv(PREZZI, parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
    righe = []
    for i in range(0, len(simboli), 50):
        righe += _barre_molti(simboli[i:i + 50], "1Day", "2015-01-01", "2024-12-31")
    d = pd.DataFrame(righe)
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    d = vault.taglia(d.set_index("ora")).reset_index()
    d.to_csv(PREZZI, index=False)
    return d


if __name__ == "__main__":
    if sys.argv[1] == "elenco":
        e = elenco(); print(len(e), e.groupby(["stato", "borsa"]).size().to_dict())
    else:
        from stock.ricerca.prova_064.campione import scegli
        c = scegli(elenco())
        p = prezzi(sorted(c["simbolo"].unique())); print(len(c), "simboli nel campione;", p["simbolo"].nunique(), "con prezzi;", len(p), "righe")
