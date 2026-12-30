"""Prova 250, passo 0: dai «Financial Statement and Notes Data Sets» della SEC (un archivio alla volta, poi cancellato) solo le voci di ricavo
dei 10-K, senza assi oppure con il solo asse geografico. Uso: python3 -m stock.ricerca.prova_250.scarica -> ricerca/dati/p250/{sub,num}_AAAAqN.parquet"""
import io, json, time, zipfile
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).parents[1] / "dati" / "p250"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/{}_notes.zip"
TRIM = [f"{y}q{q}" for y in range(2015, 2025) for q in (1, 2, 3, 4)]
VOCI = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax",
        "SalesRevenueNet", "SalesRevenueGoodsNet"]


def righe(z, nome):
    h = io.TextIOWrapper(z.open(nome), encoding="utf-8", errors="replace", newline="\n")
    return h.readline().rstrip("\r\n").split("\t"), h


def estrai(f, t):
    z = zipfile.ZipFile(f)
    info = {i.filename: round(i.file_size / 1e6, 1) for i in z.infolist()}
    sub = pd.read_csv(z.open("sub.tsv"), sep="\t", dtype=str, keep_default_na=False, quoting=3, encoding_errors="replace",
                      usecols=["adsh", "cik", "name", "sic", "countryba", "countryinc", "form", "period", "filed", "accepted"])
    sub = sub[sub.form.isin(["10-K", "10-K/A"])]
    chi = set(sub.adsh)
    col, h = righe(z, "dim.tsv")
    geo, a, b = {"0x00000000": ""}, col.index("dimhash"), col.index("segments")
    for r in h:
        if "Geographical=" not in r:
            continue
        x = r.rstrip("\r\n").split("\t")
        parti = [p for p in x[b].split(";") if p]
        if len(parti) == 1 and parti[0].startswith("Geographical="):
            geo[x[a]] = parti[0][13:]
    col, h = righe(z, "num.tsv")
    k = [col.index(c) for c in ("adsh", "tag", "version", "ddate", "qtrs", "uom", "dimh", "coreg", "iprx", "value")]
    massimo, voci, P = max(k), set(VOCI), []
    for r in h:
        x = r.rstrip("\r\n").split("\t")
        if len(x) <= massimo or x[k[1]] not in voci or x[k[0]] not in chi:
            continue
        ad, tg, ver, dd, q, u, dh, co, ip, v = (x[i] for i in k)
        if q == "4" and not co and dh in geo and ver.startswith("us-gaap") and v:
            P.append((ad, tg, dd, u, geo[dh], int(ip or 0), float(v)))
    num = pd.DataFrame(P, columns=["adsh", "tag", "ddate", "uom", "membro", "iprx", "value"])
    num.to_parquet(D / f"num_{t}.parquet", index=False)
    sub.to_parquet(D / f"sub_{t}.parquet", index=False)
    return {"file_MB": info, "moduli_10K": len(sub), "righe_ricavo": len(num), "righe_con_paese": int((num.membro != "").sum()),
            "moduli_con_paese": int(num.adsh[num.membro != ""].nunique())}


def scarica(nome, f):
    for k in range(5):
        time.sleep(1.1)
        try:
            with requests.get(URL.format(nome), headers=UA, timeout=300, stream=True) as r:
                if r.status_code == 404:
                    return False
                r.raise_for_status()
                with open(f, "wb") as o:
                    for c in r.iter_content(1 << 20):
                        o.write(c)
            zipfile.ZipFile(f).namelist()
            return True
        except Exception as e:
            print(nome, "errore", e, flush=True)
            f.unlink(missing_ok=True)
            time.sleep(15 * (k + 1))
    raise SystemExit(f"{nome}: non si scarica")


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    diario = D / "passo0_archivi.jsonl"
    for t in TRIM:
        y, q = int(t[:4]), int(t[5])
        pezzi = [t]
        if (D / f"sub_{t}.parquet").exists():
            continue
        f = D / "passaggio.zip"
        f.unlink(missing_ok=True)
        if not scarica(t, f):                                   # trimestre assente: i tre mesi
            pezzi = [f"{y}_{m:02d}" for m in range(3 * q - 2, 3 * q + 1)]
        S, N = [], []
        for p in pezzi:
            if p != t and not scarica(p, f):
                raise SystemExit(f"{p}: archivio mancante")
            mb = f.stat().st_size / 1e6
            try:
                esito = estrai(f, t)
            finally:
                f.unlink(missing_ok=True)
            with open(diario, "a") as o:
                o.write(json.dumps({"archivio": p, "zip_MB": round(mb), **esito}) + "\n")
            print(p, round(mb), "MB", {k: v for k, v in esito.items() if k != "file_MB"}, flush=True)
            if len(pezzi) > 1:
                S.append(pd.read_parquet(D / f"sub_{t}.parquet"))
                N.append(pd.read_parquet(D / f"num_{t}.parquet"))
                (D / f"sub_{t}.parquet").unlink()
        if len(pezzi) > 1:
            pd.concat(N).to_parquet(D / f"num_{t}.parquet", index=False)
            pd.concat(S).to_parquet(D / f"sub_{t}.parquet", index=False)
    print("FINITO", len(list(D.glob("sub_*.parquet"))), "trimestri", flush=True)
