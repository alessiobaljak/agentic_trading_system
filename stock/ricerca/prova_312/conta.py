"""Prova 312: solo conteggio dei casi (2016-2024). Nessun rendimento. Legge l'indice della SEC e le barre."""
import gzip
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"
AGENTE = "ricerca-azioni contatto@example.com"
MODULI = {"S-3", "S-3/A", "424B5", "F-3", "F-3/A"}


def moduli():
    f = DATI / "p312" / "moduli_scaffale.csv"
    if f.exists():
        return pd.read_csv(f, parse_dates=["depositato"])
    righe = []
    for anno in range(2013, 2025):
        for q in range(1, 5):
            url = f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/form.gz"
            r = urllib.request.Request(url, headers={"User-Agent": AGENTE})
            testo = gzip.decompress(urllib.request.urlopen(r, timeout=120).read()).decode("latin-1")
            for riga in testo.splitlines():
                p = riga.split()
                if len(p) > 4 and p[0] in MODULI:
                    righe.append((p[0], int(p[-3]), p[-2]))
            time.sleep(2.5)
    d = pd.DataFrame(righe, columns=["modulo", "cik", "depositato"])
    d.to_csv(f, index=False)
    return pd.read_csv(f, parse_dates=["depositato"])


def main():
    s = moduli()
    b = pd.read_parquet(DATI / "barre_tutte.parquet", filters=[("data", "<=", pd.Timestamp("2024-12-31"))])
    b = b.sort_values(["col", "data"], ignore_index=True)
    g = b.groupby("col", sort=False)
    prima = g["c_a"].shift()
    b["salto"] = b["o_a"] / prima - 1
    b["apertura_vera"] = g["c_r"].shift() * (b["o_a"] / prima)
    b["med"] = g["dollari"].transform(lambda x: x.rolling(20).median().shift())
    base = (b["med"] >= 5e5) & (b["med"] <= 5e7) & (b["apertura_vera"] >= 5) & (b["data"] >= "2016-02-01")
    leg = pd.read_parquet(DATI / "legame_tutte.parquet")[["col", "cik", "da", "a"]]
    date_s = {c: np.sort(x["depositato"].values) for c, x in s.groupby("cik")}
    for soglia in (0.15, 0.20, 0.30):
        e = b.loc[base & (b["salto"] >= soglia), ["col", "data"]]
        m = e.merge(leg, on="col", how="left")
        m = m[(m["data"] >= pd.to_datetime(m["da"])) & (m["data"] <= pd.to_datetime(m["a"]))]
        m = m.drop_duplicates(["col", "data"])
        ok = []
        for cik, giorno in zip(m["cik"], m["data"]):
            d = date_s.get(int(cik)) if pd.notna(cik) else None
            if d is None:
                ok.append(False)
                continue
            i = np.searchsorted(d, np.datetime64(giorno)) - 1
            ok.append(bool(i >= 0 and (giorno - pd.Timestamp(d[i])).days <= 1095))
        m = m.assign(scaffale=ok)
        a = m[m["scaffale"]].groupby(m["data"].dt.year).size().to_dict()
        print(soglia, "salti", len(e), "col legame", len(m), "con scaffale", int(sum(ok)), a)
    print("moduli", len(s))


if __name__ == "__main__":
    main()
