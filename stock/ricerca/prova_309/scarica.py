"""Prova 309: comunicati 8-K con voce 2.06 (anche «/A») fino al 31/12/2024 da submissions.zip della SEC (una richiesta sola; lo zip si cancella).
Stessa logica di stock/ricerca/scarica_depositi.py. Uso: python3 -m stock.ricerca.prova_309.scarica  ->  dati/p309/depositi.parquet e societa.parquet"""
import json, re, zipfile
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_depositi import URL, UA, limite

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p309"); ZIP = D / "submissions.zip"


def scarica():
    D.mkdir(parents=True, exist_ok=True)
    if ZIP.exists(): return
    with requests.get(URL, headers=UA, stream=True, timeout=600) as r:
        r.raise_for_status()
        with open(D / "parziale", "wb") as f:
            for c in r.iter_content(1 << 20): f.write(c)
    (D / "parziale").rename(ZIP); print("scaricato", ZIP.stat().st_size, flush=True)


def leggi():
    R, S, fine = [], [], limite()
    L = pd.read_parquet(D.parent / "legame_tutte.parquet", columns=["cik"]); serve = set(L.cik.astype(int))
    with zipfile.ZipFile(ZIP) as z:
        for n in z.namelist():
            m = re.match(r"CIK(\d{10})(-submissions-\d+)?\.json$", n)
            if not m: continue
            cik, testo = int(m.group(1)), z.read(n)
            voce = b"2.06" in testo
            if not voce and not (cik in serve and not m.group(2)): continue
            j = json.loads(testo)
            if not m.group(2):
                S.append((cik, j.get("name") or "", str(j.get("sic") or ""))); j = j["filings"]["recent"]
            if not voce: continue
            for acc, form, voci, t in zip(j["accessionNumber"], j["form"], j["items"], j["acceptanceDateTime"]):
                voci = voci or ""
                if form in ("8-K", "8-K/A") and "2.06" in voci.split(",") and t and t[:4] >= "2015" and t[:19] < fine:
                    R.append((cik, form, voci, acc, t[:19]))
    d = pd.DataFrame(R, columns=["cik", "form", "voci", "acc", "utc"]).drop_duplicates(["cik", "acc"]); d["utc"] = pd.to_datetime(d.utc)
    d.sort_values(["utc", "cik"]).to_parquet(D / "depositi.parquet", index=False)
    pd.DataFrame(S, columns=["cik", "nome", "settore"]).drop_duplicates("cik").to_parquet(D / "societa.parquet", index=False)
    print("società", len(S), "comunicati 2.06", len(d), d.utc.min(), d.utc.max())
    print("per anno", d.utc.dt.year.value_counts().sort_index().to_dict(), "moduli", d.form.value_counts().to_dict())
    print("ora (come scritta)", d.utc.dt.hour.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    scarica(); leggi(); ZIP.unlink(); print("finito")
