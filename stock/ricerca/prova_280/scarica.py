"""Prova 280: scarica i file delle mancate consegne della SEC, li riduce in memoria e li scrive in dati/p280/. Al massimo 1 richiesta ogni 2 secondi.
Uso: python3 -m stock.ricerca.prova_280.scarica"""
import io, re, time, zipfile
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.serie_complete import pulito

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p280"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
PAGINA = "https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data"


def prendi(url):
    for k in range(6):
        time.sleep(2)
        r = requests.get(url, headers=UA, timeout=120)
        if r.status_code == 429 or (r.status_code == 403 and "Request Rate" in r.text):
            print("troppe richieste: aspetto 10 minuti", flush=True); time.sleep(600); continue
        if r.status_code >= 500:
            time.sleep(10); continue
        r.raise_for_status(); return r.content
    raise RuntimeError("non scaricato " + url)


def indirizzi():
    h = prendi(PAGINA).decode("utf-8", "replace")
    U = {}
    for u in re.findall(r'href="([^"]*cnsfails(?:20)\d{4}[ab][^"]*\.zip)"', h):
        k = re.search(r"cnsfails(\d{6}[ab])", u).group(1)
        U.setdefault(k, u if u.startswith("http") else "https://www.sec.gov" + u)
    return U


def riduci(k, grezzo, split):
    z = zipfile.ZipFile(io.BytesIO(grezzo))
    righe = z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]
    R = []
    for x in righe:
        p = x.split("|")
        if len(p) >= 6 and p[0].isdigit():
            R.append((p[0], p[1], p[2], p[3], p[-1]))
    d = pd.DataFrame(R, columns=["g", "cusip", "sim", "q", "p"])
    d["g"] = pd.to_datetime(d.g, format="%Y%m%d"); d["q"] = pd.to_numeric(d.q, errors="coerce"); d["p"] = pd.to_numeric(d.p, errors="coerce")
    d = d.dropna(subset=["q"]); d["sim"] = d.sim.map({s: pulito(s) for s in d.sim.unique()})
    giorni = sorted(d.g.unique()); fine = giorni[-1]
    # quantita' portate nelle azioni di fine meta' mese se c'e' un frazionamento dentro
    d["qn"] = d.q.astype(float)
    s = split[(split.g > giorni[0]) & (split.g <= fine)]
    for r in s.itertuples():
        d.loc[(d.sim == r.sim) & (d.g < r.g), "qn"] *= r.molt
    d["val"] = d.q * d.p
    d = d.sort_values(["cusip", "sim", "g"])
    G = d.groupby(["cusip", "sim"], sort=False)
    a = G.agg(q=("qn", "sum"), n=("g", "size"), val=("val", "max"), prezzo=("p", "median")).reset_index()
    a["meta"] = k; a["giorni"] = len(giorni); a["inizio"] = giorni[0]; a["fine"] = fine
    # fino a 4 campioni (giorno, prezzo) per il legame
    i = G.cumcount(); n = G.g.transform("size")
    scelti = (i == 0) | (i == n - 1) | (i == n // 3) | (i == 2 * n // 3)
    c = d.loc[scelti & (d.p > 0), ["cusip", "sim", "g", "p"]]
    return a, c


def main():
    C.mkdir(exist_ok=True)
    split = pd.read_parquet(D / "p253" / "frazionamenti.parquet"); split["g"] = pd.to_datetime(split.g)
    split["sim"] = split.sim.fillna("").map(pulito); split = split[(split.molt > 0) & (split.molt != 1)].drop_duplicates(["sim", "g", "molt"])
    U = indirizzi()
    voluti = [f"{a}{m:02d}{h}" for a in range(2016, 2025) for m in range(1, 13) for h in "ab" if not (a == 2024 and m == 12)]
    mancano = [k for k in voluti if k not in U]
    print("file elencati", len(U), "voluti", len(voluti), "mancanti", mancano, flush=True)
    for j, k in enumerate(voluti):
        fa, fc = C / f"a_{k}.parquet", C / f"c_{k}.parquet"
        if k in mancano or (fa.exists() and fc.exists()):
            continue
        a, c = riduci(k, prendi(U[k]), split)
        c.to_parquet(fc, index=False, compression="zstd"); a.to_parquet(fa, index=False, compression="zstd")
        if j % 40 == 0:
            print(k, len(a), len(c), flush=True)
    print("fatto", len(list(C.glob("a_*.parquet"))), "MB", round(sum(f.stat().st_size for f in C.glob("*.parquet")) / 1e6))


if __name__ == "__main__":
    main()
