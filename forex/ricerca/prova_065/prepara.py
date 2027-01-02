"""Prova 065: scarica le posizioni degli speculatori (CFTC, fino al 31/12/2024) e le controlla."""
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path
import pandas as pd

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p065"
CODICI = {"EUR": "099741", "GBP": "096742", "JPY": "097741", "CHF": "092741", "AUD": "232741", "NZD": "112741", "CAD": "090741", "MXN": "095741"}
COLONNE = ["noncomm_positions_long_all", "noncomm_positions_short_all", "open_interest_all"]


def scarica():
    pezzi = []
    for v, codice in CODICI.items():
        q = urllib.parse.urlencode({"$where": f"cftc_contract_market_code='{codice}' and report_date_as_yyyy_mm_dd between '2012-01-01' and '2024-12-31'",
                                    "$select": ",".join(["report_date_as_yyyy_mm_dd"] + COLONNE), "$limit": 2000, "$order": "report_date_as_yyyy_mm_dd"})
        with urllib.request.urlopen("https://publicreporting.cftc.gov/resource/6dca-aqww.json?" + q, timeout=60) as r:
            pezzi.append(pd.DataFrame(json.load(r)).assign(valuta=v))
        time.sleep(2)
    d = pd.concat(pezzi).rename(columns={"report_date_as_yyyy_mm_dd": "data"})
    d["data"] = pd.to_datetime(d["data"])
    d[COLONNE] = d[COLONNE].astype(float)
    return d


def main():
    DATI.mkdir(parents=True, exist_ok=True)
    f = DATI / "cot.csv"
    if not f.exists():
        scarica().to_csv(f, index=False)
    d = pd.read_csv(f, parse_dates=["data"])
    for v, g in d.groupby("valuta"):
        passi = g["data"].sort_values().diff().dt.days.dropna()
        print(v, len(g), g["data"].min().date(), g["data"].max().date(), "doppi", int(g["data"].duplicated().sum()), "passo", int(passi.min()), int(passi.max()),
              "nulli", int(g[COLONNE].isna().sum().sum()), "aperte<=0", int((g["open_interest_all"] <= 0).sum()),
              "oltre", int(((g[COLONNE[0]] > g[COLONNE[2]]) | (g[COLONNE[1]] > g[COLONNE[2]])).sum()), "lun", int((g["data"].dt.dayofweek == 0).sum()), "altri", int((~g["data"].dt.dayofweek.isin([0, 1])).sum()))


if __name__ == "__main__":
    main()
