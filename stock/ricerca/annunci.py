"""Annunci dei conti: i comunicati 8-K con la voce 2.02 di tutte le società, 2015 - 31/12/2024, con l'ora di accettazione della SEC (file comune alle prove 334, 335 e 336).
Viene dai depositi già in casa (`dati/p184/depositi.parquet`, letti da submissions.zip) più le società di `legame_tutte.parquet` che lì mancano, chieste una per una alla SEC (1 richiesta ogni 2,5 secondi, si può riprendere).
Solo gli 8-K originali, non le correzioni «8-K/A».
Uso: python3 -m stock.ricerca.annunci   ->  dati/p334/annunci.parquet (cik, acc, items, utc, ny)"""
import time
from pathlib import Path
import pandas as pd, requests

DATI = Path(__file__).parent / "dati"; CASA = DATI / "p334"; FUORI = CASA / "annunci.parquet"; PEZZI = CASA / "mancanti"
FINTE = range(1068125, 1068129)          # prove interne della SEC
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}; _ultima = [0.0]


def chiedi(nome):
    """Un file di data.sec.gov/submissions; None se non c'è."""
    for k in range(6):
        time.sleep(max(0.0, 2.5 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try: r = requests.get(f"https://data.sec.gov/submissions/{nome}", headers=UA, timeout=60)
        except requests.RequestException: time.sleep(10 * (k + 1)); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 404: return None
        time.sleep(120 if r.status_code in (403, 429) else 10 * (k + 1))
    raise RuntimeError(f"la SEC non risponde: {nome}")


def righe(cik, b):
    return [(cik, f, i, a, t) for f, i, a, t in zip(b["form"], b["items"], b["accessionNumber"], b["acceptanceDateTime"]) if f == "8-K" and "2015" <= t[:4] <= "2025"]


def una(cik):
    f = PEZZI / f"{cik}.csv"
    if f.exists(): return
    j = chiedi(f"CIK{cik:010d}.json"); R = []
    if j:
        R = righe(cik, j["filings"]["recent"])
        for x in j["filings"]["files"]:
            if x["filingTo"] >= "2015-01-01": R += righe(cik, chiedi(x["name"]) or {"form": [], "items": [], "accessionNumber": [], "acceptanceDateTime": []})
    pd.DataFrame(R, columns=["cik", "form", "items", "acc", "utc"]).to_csv(f, index=False)


def annunci():
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["cik", "form", "items", "acc", "utc"]); d["utc"] = pd.to_datetime(d.utc, utc=True)
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); manca = sorted(set(L.cik.dropna().astype(int)) - set(d.cik)); PEZZI.mkdir(parents=True, exist_ok=True); print("società da chiedere alla SEC:", len(manca), flush=True)
    for n, c in enumerate(manca, 1):
        una(c)
        if n % 50 == 0: print(n, "di", len(manca), flush=True)
    m = pd.concat([pd.read_csv(PEZZI / f"{c}.csv", dtype={"items": str, "acc": str, "utc": str}) for c in manca]); m["utc"] = pd.to_datetime(m.utc, utc=True, format="ISO8601")
    d = pd.concat([d, m]); d = d[(d.form == "8-K") & d["items"].fillna("").str.split(",").map(lambda v: "2.02" in v) & ~d.cik.isin(FINTE)].drop(columns="form")
    d["ny"] = d.utc.dt.tz_convert("America/New_York")
    return d[(d.ny >= pd.Timestamp("2015-01-01", tz="America/New_York")) & (d.ny < pd.Timestamp("2025-01-01", tz="America/New_York"))].drop_duplicates(["cik", "acc"]).sort_values(["cik", "utc"]).reset_index(drop=True)


if __name__ == "__main__":
    a = annunci(); a.to_parquet(FUORI, index=False)
    print("ANNUNCI COMPLETI", len(a), "annunci di", a.cik.nunique(), "società; per anno", a.ny.dt.year.value_counts().sort_index().to_dict(), flush=True)
