"""Prova 351: comunicati delle società dell'universo che mancano in `dati/p184/depositi.parquet` (che si legge soltanto).
Uso: python3 -m stock.ricerca.prova_351.depositi"""
import pandas as pd
from stock.ricerca.prova_351.comune import DATI, D, T, FINE, NY, sec, salva

MODULI = ("8-K", "424B2", "424B4", "424B5")


def scarica():
    u = pd.read_parquet(D / "universo.parquet")
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["cik"])
    mancano = sorted(set(u[~u.estera].cik.astype(int)) - set(d.cik))
    (T / "s").mkdir(parents=True, exist_ok=True)
    for c in mancano:
        f = T / "s" / f"{c}.parquet"
        if f.exists():
            continue
        r = sec(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
        righe = []
        if r.status_code == 200:
            j = r.json()
            pezzi = [j["filings"]["recent"]]
            for x in j["filings"].get("files", []):
                if x["filingTo"] >= "2016-01-01" and x["filingFrom"] <= "2024-12-31":
                    pezzi.append(sec("https://data.sec.gov/submissions/" + x["name"]).json())
            for p in pezzi:
                for m, t, v in zip(p["form"], p["acceptanceDateTime"], p["items"]):
                    if m in MODULI and t[:10] <= "2025-01-01":
                        righe.append((c, m, v or "", t[:19]))
        salva(pd.DataFrame(righe, columns=["cik", "form", "items", "utc"]), f)
    v = [pd.read_parquet(f) for f in (T / "s").glob("*.parquet")]
    n = pd.concat(v) if v else pd.DataFrame(columns=["cik", "form", "items", "utc"])
    n["utc"] = pd.to_datetime(n.utc)
    salva(n, D / "depositi_mancanti.parquet")
    print("società mancanti", len(mancano), "senza nessun comunicato", len(mancano) - n.cik.nunique(), "righe", len(n))


def leggi(ciks):
    """{cik: (ore di New York, modulo, voci)} in ordine di tempo, fino al 31/12/2024 (più la notte dopo)."""
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["cik", "form", "items", "utc"], filters=[("cik", "in", list(ciks))])
    d = pd.concat([d, pd.read_parquet(D / "depositi_mancanti.parquet")])
    d = d[d.form.isin(MODULI) & (d.utc >= "2016-01-01") & (d.utc < "2025-01-02")].copy()
    d["ny"] = pd.to_datetime(d.utc).dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)
    d = d[d.ny < FINE + pd.Timedelta(days=1)].sort_values("ny")
    return {int(c): (x.ny.to_numpy(), x.form.to_numpy(), x["items"].fillna("").to_numpy()) for c, x in d.groupby("cik")}


if __name__ == "__main__":
    scarica()
