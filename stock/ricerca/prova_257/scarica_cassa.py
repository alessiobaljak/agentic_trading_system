"""Prova 257: voci di cassa, flusso operativo e azioni dai «Financial Statement Data Sets» della SEC, 2014-2024 (stesso metodo di scarica_conti.py).
Uno zip alla volta, tenuto solo in memoria e quindi cancellato; solo 10-Q e 10-K depositati entro il 31/12/2024. Scrive ricerca/dati/p257/sec/AAAAqN.parquet."""
import io
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p257/sec")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/dera/data/financial-statement-data-sets/{}.zip"
VOCI = {"CashAndCashEquivalentsAtCarryingValue", "ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesCurrent",
        "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
        "EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic",
        "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfDilutedSharesOutstanding"}


def uno(t):
    f = D / f"{t}.parquet"
    if f.exists():
        return None
    for k in range(4):
        time.sleep(3)
        r = requests.get(URL.format(t), headers=UA, timeout=300)
        if r.ok:
            break
        time.sleep(10 * (k + 1))
    r.raise_for_status()
    z = zipfile.ZipFile(io.BytesIO(r.content))
    s = pd.read_csv(z.open("sub.txt"), sep="\t", dtype=str, keep_default_na=False, quoting=3, encoding="utf-8", encoding_errors="replace",
                    usecols=["adsh", "cik", "name", "sic", "form", "period", "fy", "fp", "fye", "filed"])
    s = s[s.form.isin(["10-Q", "10-K"]) & (s.filed <= "20241231")]
    buoni = set(s.adsh)
    P = []
    with z.open("num.txt") as h:
        nomi = h.readline().decode().rstrip("\r\n").split("\t")
        assert nomi[1] == "tag" and nomi[0] == "adsh", nomi
        k = [nomi.index(c) for c in ("adsh", "tag", "version", "ddate", "qtrs", "uom", "value")]
        vuote = [nomi.index(c) for c in ("coreg", "segments") if c in nomi]
        for riga in h:
            x = riga.decode("utf-8", "replace").rstrip("\r\n").split("\t", len(nomi) - 1)
            if x[1] in VOCI and x[0] in buoni and not any(x[v] for v in vuote if v < len(x)):
                P.append([x[c] for c in k])
    n = pd.DataFrame(P, columns=["adsh", "tag", "version", "ddate", "qtrs", "uom", "value"])
    n = n[~(n.version == n.adsh)]  # fuori le voci inventate dalla societa' con lo stesso nome
    n["value"] = pd.to_numeric(n.value, errors="coerce")
    n["qtrs"] = pd.to_numeric(n.qtrs, errors="coerce").astype("Int16")
    n = n[n.value.notna()].drop(columns="version").merge(s, on="adsh", how="inner")
    n["cik"] = n.cik.astype("int64")
    n.to_parquet(D / f"{t}.parziale", index=False)
    (D / f"{t}.parziale").rename(f)
    return len(n), n.cik.nunique(), round(len(r.content) / 1e6)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    for t in [f"{y}q{q}" for y in range(2014, 2025) for q in (1, 2, 3, 4)]:
        e = uno(t)
        if e:
            print(t, "righe", e[0], "societa", e[1], "MB", e[2], flush=True)
    print("FINITO", len(list(D.glob("*.parquet"))), "trimestri", flush=True)
