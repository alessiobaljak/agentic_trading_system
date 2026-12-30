"""Controllo della data del segnale: c'e' un modulo 425 di una delle due societa' PIU' VECCHIO di quello letto (fino a 45 giorni prima) che porta gia' il rapporto? Se si', vale quello."""
import json, re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_247 import documenti as C
from stock.ricerca.prova_247.accordi import base
D = C.D; OUT = D / "anticipo.jsonl"
def main():
    T = base(); I = pd.read_parquet(D / "indice.parquet"); I = I[I.form == "425"].copy(); I["data"] = pd.to_datetime(I.data)
    S = {json.loads(l)["i"]: json.loads(l) for l in (D / "segni.jsonl").open()}; fatti = {json.loads(l)["i"] for l in OUT.open()} if OUT.exists() else set()
    with OUT.open("a") as o:
        for r in T.itertuples():
            if r.i in fatti or r.i >= 9000: continue
            x = S[r.i]; ciks = {s["cik"] for k in ("soggetto", "da_chi", "filer") for s in x[k]} | {int(r.file.split("/")[2])}
            quando = pd.Timestamp(r.acc[:8]); y = I[I.cik.isin(ciks) & (I.data < quando) & (I.data >= quando - pd.Timedelta(45, "D"))].drop_duplicates("acc").sort_values(["data", "acc"]).drop_duplicates("data")
            v = f"{r.rapporto:g}"; v = v if "." in v else v + ".0"; v = v.lstrip("0"); trovato = None
            for q in y.head(4).itertuples():
                t = C.prendi(q.file); z = C.netto(t[t.find("</SEC-HEADER>"):])[:500_000]
                m = re.search(r"(?<![\d.$])0?" + re.escape(v) + r"0{0,3}(?![\d%])", z) if len(v) > 3 or not v.startswith("1.0") else None
                if m and re.search(r"share|unit|exchange ratio", z[max(0, m.start() - 150): m.end() + 150], re.I):
                    trovato = dict(acc=re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", t).group(1), file=q.file, brano=z[max(0, m.start() - 150): m.end() + 120]); break
            o.write(json.dumps(dict(i=int(r.i), quanti=len(y), trovato=trovato)) + "\n"); o.flush()
    print("fatto")
if __name__ == "__main__": main()
