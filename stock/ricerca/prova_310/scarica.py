"""Scarica i file annuali delle emissioni tossiche (EPA, «TRI basic data files»), uno alla volta, tiene le colonne che servono e cancella il CSV.
Uso: python3 -m stock.ricerca.prova_310.scarica"""
import time
from pathlib import Path
import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p310")
URL = "https://data.epa.gov/efservice/downloads/tri/mv_tri_basic_download/{}_US/csv"


def colonna(nomi, finale):
    x = [c for c in nomi if c.upper().split(". ", 1)[-1].strip() == finale]
    assert len(x) == 1, (finale, x, list(nomi)[:40])
    return x[0]


def uno(anno):
    f = D / f"tri_{anno}.parquet"
    if f.exists():
        return
    g = D / f"tri_{anno}.csv"
    for k in range(4):
        try:
            with requests.get(URL.format(anno), stream=True, timeout=600, headers={"User-Agent": "ricerca-azioni contatto@example.com"}) as r:
                r.raise_for_status()
                with open(g, "wb") as h:
                    for pezzo in r.iter_content(1 << 20):
                        h.write(pezzo)
            break
        except requests.RequestException as e:
            if k == 3:
                raise
            print("riprovo", anno, type(e).__name__, flush=True); time.sleep(20 * (k + 1))
    testa = pd.read_csv(g, nrows=0).columns
    nomi = {colonna(testa, "YEAR"): "anno", colonna(testa, "STANDARD PARENT CO NAME"): "capo_standard", colonna(testa, "PARENT CO NAME"): "capo",
            colonna(testa, "UNIT OF MEASURE"): "unita", colonna(testa, "TOTAL RELEASES"): "rilasci", colonna(testa, "TRIFD"): "impianto"}
    d = pd.read_csv(g, usecols=list(nomi), dtype=str, index_col=False).rename(columns=nomi)
    d["rilasci"] = pd.to_numeric(d.rilasci, errors="coerce")
    assert (d.anno.astype(int) == anno).all() and len(d) > 50000, (anno, len(d), d.anno.unique()[:5])
    mb = g.stat().st_size / 1e6
    d.to_parquet(f, index=False); g.unlink()
    print(anno, "righe", len(d), "MB", round(mb), "unita", d.unita.value_counts().to_dict(), flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    for a in range(2014, 2024):
        uno(a); time.sleep(2)
    print("FINITO")
