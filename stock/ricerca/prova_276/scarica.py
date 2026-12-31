"""Prova 276: scarica i 40 archivi trimestrali «notes» della SEC (2015-2024), uno alla volta, tiene solo i 10-K e i ricavi per segmento e cancella l'archivio.
Uso: python3 -m stock.ricerca.prova_276.scarica"""
import io, time, zipfile
from pathlib import Path

import pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p276")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/{}_notes.zip"


def tsv(z, nome, colonne, filtro, pezzi=100000):
    """Legge a pezzi un file dentro lo zip, senza estrarlo."""
    R = []
    with z.open(nome) as f:
        for x in pd.read_csv(io.TextIOWrapper(f, encoding="utf-8", errors="replace"), sep="\t", quoting=3, dtype=str,
                             usecols=colonne, chunksize=pezzi, on_bad_lines="skip"):
            R.append(filtro(x))
    return pd.concat(R, ignore_index=True)


def uno(q):
    fs, fn = D / f"sub_{q}.parquet", D / f"ric_{q}.parquet"
    if fs.exists() and fn.exists():
        return
    zf = D / "tmp_notes.zip"
    for giro in range(4):
        try:
            time.sleep(2)
            with requests.get(URL.format(q), headers=UA, stream=True, timeout=120) as r:
                r.raise_for_status()
                atteso = int(r.headers.get("content-length", 0))
                with open(zf, "wb") as f:
                    for b in r.iter_content(1 << 20):
                        f.write(b)
                        assert f.tell() < 1400e6, "archivio troppo grande"
            assert not atteso or zf.stat().st_size == atteso
            break
        except (requests.RequestException, AssertionError):
            if giro == 3:
                raise
            time.sleep(10)
    with zipfile.ZipFile(zf) as z:
        sub = tsv(z, "sub.tsv", ["adsh", "cik", "name", "sic", "form", "period", "filed"], lambda x: x[x.form == "10-K"])
        dim = tsv(z, "dim.tsv", ["dimhash", "segments"], lambda x: x[x.segments.fillna("").str.match(r"^BusinessSegments=[^;=]+;$")])
        veri, ok = dict(zip(dim.dimhash, dim.segments.str[len("BusinessSegments="):-1])), set(sub.adsh)

        def filtro(x):
            x = x[x.tag.str.startswith(("Revenue", "SalesRevenue"), na=False)]
            x = x[x.adsh.isin(ok) & x.dimh.isin(veri) & (x.qtrs == "4") & (x.uom == "USD") & x.coreg.fillna("").eq("") & x.value.notna()]
            return x[["adsh", "tag", "ddate", "dimh", "value"]]

        num = tsv(z, "num.tsv", ["adsh", "tag", "ddate", "qtrs", "uom", "dimh", "value", "coreg"], filtro)
    zf.unlink()
    num = num.merge(sub[["adsh", "period"]], on="adsh")
    num = num[num.ddate == num.period]
    num = num.assign(segmento=num.dimh.map(veri), value=pd.to_numeric(num.value, errors="coerce"))
    sub.to_parquet(fs, index=False)
    num[["adsh", "tag", "segmento", "value"]].to_parquet(fn, index=False)
    print(q, len(sub), len(num), num.adsh.nunique(), flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    f = D / "Siccodes48.zip"
    if not f.exists():
        time.sleep(1)
        r = requests.get("https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/Siccodes48.zip", headers=UA, timeout=60)
        r.raise_for_status()
        f.write_bytes(r.content)
    for a in range(2015, 2025):
        for t in range(1, 5):
            uno(f"{a}q{t}")
    print("fatto")
