"""Gli elenchi giornalieri di EDGAR 2016-2024: si tengono solo le righe UPLOAD e CORRESP, il resto non si salva. Riparte da dove era."""
import time
from pathlib import Path
import pandas as pd
from sec import prendi, righe_indice

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p300"); DATI.mkdir(exist_ok=True)


def main(minuti=110):
    F, L = DATI / "elenchi.csv", DATI / "giorni_letti.csv"
    letti = set(pd.read_csv(L, dtype=str, names=["giorno", "righe"]).giorno) if L.exists() else set()
    t0 = time.time()
    for g in pd.bdate_range("2016-01-01", "2024-12-31"):
        k = f"{g:%Y%m%d}"
        if k in letti:
            continue
        if time.time() - t0 > minuti * 60:
            break
        r = prendi(f"https://www.sec.gov/Archives/edgar/daily-index/{g.year}/QTR{g.quarter}/form.{k}.idx")
        righe = righe_indice(r.text) if r is not None else []
        if righe:
            pd.DataFrame(righe).assign(g=k).to_csv(F, mode="a", header=False, index=False)
        with open(L, "a") as f:
            f.write(f"{k},{len(righe) if r is not None else -1}\n")
    n = len(pd.read_csv(L, names=["g", "n"]))
    print("giorni letti", n, "su", len(pd.bdate_range("2016-01-01", "2024-12-31")))


if __name__ == "__main__":
    main()
