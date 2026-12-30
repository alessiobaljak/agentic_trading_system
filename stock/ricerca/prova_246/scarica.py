"""Prova 246: dai «Financial Statement and Notes Data Sets» della SEC (un trimestre alla volta, poi cancellato) solo la parte dei clienti principali.
Uso: python3 -m stock.ricerca.prova_246.scarica   ->   ricerca/dati/p246/{sub,num,tag,pre}_AAAAqN.parquet"""
import io, time, zipfile
from pathlib import Path
import pandas as pd, requests
D = Path(__file__).parents[1] / "dati" / "p246"; UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/{}_notes.zip"
TRIM = ["2014q4"] + [f"{y}q{q}" for y in range(2015, 2025) for q in (1, 2, 3, 4)]


def righe(z, nome):
    h = io.TextIOWrapper(z.open(nome), encoding="utf-8", errors="replace", newline="\n"); return h.readline().rstrip("\r\n").split("\t"), h


def estrai(f, t):
    z = zipfile.ZipFile(f)
    col, h = righe(z, "dim.tsv"); seg = {}
    for r in h:
        if "MajorCustomers=" in r: x = r.rstrip("\r\n").split("\t"); seg[x[0]] = x[1]
    col, h = righe(z, "num.tsv"); k = [col.index(c) for c in ("adsh", "tag", "ddate", "qtrs", "uom", "dimh", "coreg", "value")]; idm = k[5]; P = []
    for r in h:
        x = r.split("\t")
        if len(x) > idm and x[idm] in seg: a, tg, d, q, u, dh, co, v = (x[i] for i in k); P.append((a, tg, d, q, u, seg[dh], co, v))
    num = pd.DataFrame(P, columns=["adsh", "tag", "ddate", "qtrs", "uom", "segments", "coreg", "value"])
    membri = {p[15:] + "Member" for s in seg.values() for p in s.split(";") if p.startswith("MajorCustomers=")}; chi = set(num.adsh)
    col, h = righe(z, "tag.tsv"); E = []
    for r in h:
        x = r.rstrip("\r\n").split("\t")
        if len(x) > 7 and x[0] in membri: E.append((x[0], x[1], x[7]))
    col, h = righe(z, "pre.tsv"); a, tg, lab = col.index("adsh"), col.index("tag"), col.index("plabel"); L = set()
    for r in h:
        x = r.rstrip("\r\n").split("\t")
        if len(x) > lab and x[tg] in membri and x[a] in chi: L.add((x[a], x[tg], x[lab]))
    sub = pd.read_csv(z.open("sub.tsv"), sep="\t", dtype=str, keep_default_na=False, quoting=3, encoding_errors="replace",
                      usecols=["adsh", "cik", "name", "sic", "countryinc", "former", "form", "period", "fye", "filed", "accepted", "instance"])
    num.to_parquet(D / f"num_{t}.parquet", index=False)
    pd.DataFrame(E, columns=["tag", "version", "tlabel"]).to_parquet(D / f"tag_{t}.parquet", index=False)
    pd.DataFrame(sorted(L), columns=["adsh", "tag", "plabel"]).to_parquet(D / f"pre_{t}.parquet", index=False)
    sub.to_parquet(D / f"sub_{t}.parquet", index=False)
    return len(seg), len(num), len(sub)


D.mkdir(parents=True, exist_ok=True)
for t in TRIM:
    if (D / f"sub_{t}.parquet").exists(): continue
    f = D / f"passaggio_{t}.zip"
    for k in range(4):
        if f.exists(): break
        time.sleep(1.1)
        try:
            with requests.get(URL.format(t), headers=UA, timeout=300, stream=True) as r:
                r.raise_for_status()
                with open(f, "wb") as o:
                    for c in r.iter_content(1 << 20): o.write(c)
            zipfile.ZipFile(f).namelist()
        except Exception as e:
            print(t, "errore", e, flush=True); f.unlink(missing_ok=True); time.sleep(10 * (k + 1))
    try: print(t, "dimensioni, righe, moduli:", estrai(f, t), flush=True)
    finally: f.unlink(missing_ok=True)
print("FINITO", len(list(D.glob("sub_*.parquet"))), "trimestri")
