"""Secondo giro: coppie senza brano col rapporto. Si leggono i moduli 425 di ciascuna delle due societa' (anche quelli depositati su se stessa) da -3 a +420 giorni, uno per data, al massimo 6."""
import json, re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_247 import documenti as C
D = C.D; OUT = D / "doc2.jsonl"
def main():
    E = pd.read_parquet(D / "episodi.parquet"); I = pd.read_parquet(D / "indice.parquet"); nomi = I.drop_duplicates("cik", keep="last").set_index("cik").nome
    F = set(I[I.form.isin(["S-4", "F-4", "DEFM14A", "PREM14A"])].cik); I = I[I.form == "425"].copy(); I["data"] = pd.to_datetime(I.data); per = {c: x for c, x in I.groupby("cik")}
    fatti = {json.loads(l)["i"] for l in OUT.open()} if OUT.exists() else set(); gia = set()
    for l in (D / "doc.jsonl").open():
        x = json.loads(l); gia |= {d["file"] for d in x["docs"]}
    with OUT.open("a") as o:
        for l in (D / "doc.jsonl").open():
            x = json.loads(l); i = x["i"]
            if i in fatti or E.n[i] != 2 or any(d["br"] for d in x["docs"]) or not set(x["ciks"]) & F: continue
            if re.search(r"acquisition|capital corp [ivx]+", " ".join(str(nomi.get(k, "")) for k in x["ciks"]), re.I): continue
            y = pd.concat([per[c] for c in x["ciks"] if c in per]); da = E.da[i]; y = y[(y.data >= da - pd.Timedelta(3, "D")) & (y.data <= da + pd.Timedelta(420, "D")) & ~y.file.isin(gia)].sort_values(["data", "acc"]).drop_duplicates("data")
            docs = []
            for r in y.head(6).itertuples():
                t = C.prendi(r.file)
                if not t: continue
                fine = max(t.find("</SEC-HEADER>"), t.find("</IMS-HEADER>")); h = t[: fine + 14]; z = C.netto(t[fine:])[:600_000]; acc = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", h)
                br, last = [], -999
                for m in sorted((m for p in C.RAP for m in p.finditer(z)), key=lambda m: m.start()):
                    if m.start() - last > 300: br.append(z[max(0, m.start() - 250): m.end() + 250]); last = m.start()
                    if len(br) >= 5: break
                br = [b for b in br if re.search(r"for (each|every)|exchange ratio|will receive|converted into", b, re.I)]
                if br:
                    docs.append(dict(file=r.file, data=str(r.data.date()), acc=acc.group(1) if acc else "", soggetto=C.blocco(h, "SUBJECT COMPANY"), da_chi=C.blocco(h, "FILED BY"), tk=list(dict.fromkeys(C.TK.findall(z)))[:10], br=br, testa="")); break
            o.write(json.dumps(dict(i=i, ciks=x["ciks"], docs=docs)) + "\n"); o.flush()
    print("fatto")
if __name__ == "__main__": main()
