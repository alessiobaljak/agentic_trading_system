"""Prova 278, primo passo: la disoccupazione com'era pubblicata a ogni fine mese (ALFRED), IEF da Yahoo, DTB3 1993-2005.
Ogni file si salva una volta sola e non si richiede di nuovo. Al massimo una richiesta al secondo."""
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

RADICE = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
CASA = RADICE / "p278"
VERSIONI = CASA / "unrate"
VERSIONI.mkdir(parents=True, exist_ok=True)
TESTATA = {"User-Agent": "Mozilla/5.0"}  # solo Yahoo: ALFRED e FRED chiudono la connessione con questa intestazione


SERRATURA, ULTIMA = threading.Lock(), [0.0]


def turno():
    """Una partenza ogni 1,2 secondi al più, anche con più richieste in attesa (l'archivio risponde in circa 10 secondi)."""
    with SERRATURA:
        time.sleep(max(0.0, ULTIMA[0] + 1.2 - time.time()))
        ULTIMA[0] = time.time()


def chiedi(url, file, controllo):
    if file.exists():
        return True
    for tentativo in range(4):
        time.sleep(20 * tentativo)
        turno()
        try:
            r = requests.get(url, timeout=60, headers=TESTATA if "yahoo" in url else None)
            if r.status_code == 200 and controllo(r.text):
                file.write_text(r.text)
                return True
        except requests.RequestException:
            pass
    return False


def fine_mesi():
    s = pd.read_csv(RADICE / "SPY.csv", parse_dates=["Date"])["Date"]
    u = s.groupby(s.dt.to_period("M")).max()
    return [d for d in u if "1993-11-01" <= str(d.date()) <= "2024-11-30"]


def main():
    def un_mese(d):
        g = str(d.date())
        inizio = str((d - pd.DateOffset(years=2)).date())[:8] + "01"
        url = f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=UNRATE&cosd={inizio}&vintage_date={g}"
        ok = chiedi(url, VERSIONI / f"{g}.csv", lambda t: (t.startswith("observation_date") or t.startswith("DATE")) and t.endswith("\n"))
        return None if ok else g

    with ThreadPoolExecutor(8) as gruppo:
        mancanti = [g for g in gruppo.map(un_mese, fine_mesi()) if g]
    ok_ief = chiedi("https://query1.finance.yahoo.com/v8/finance/chart/IEF?period1=1025481600&period2=1735689599&interval=1d&events=div",
                    CASA / "IEF_yahoo.json", lambda t: '"adjclose"' in t)
    ok_tasso = chiedi("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=1993-01-01&coed=2005-12-31",
                      CASA / "DTB3_1993_2005.csv", lambda t: "DTB3" in t[:40])
    print(json.dumps({"mesi_chiesti": len(fine_mesi()), "mancanti": mancanti, "IEF": ok_ief, "DTB3": ok_tasso}))


if __name__ == "__main__":
    main()
