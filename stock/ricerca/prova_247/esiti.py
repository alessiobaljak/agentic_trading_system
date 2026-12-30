"""Per ogni accordo, dai moduli 8-K dopo il segnale: rotture dell'accordo (voce 1.02) e modifiche (voce 1.01 con nuovo rapporto). Salva il testo utile; la scelta e' in correzioni_esiti.txt."""
import json, re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_247 import documenti as C
from stock.ricerca.prova_247.depositi import ciks_di
QUI = Path(__file__).parent; D = C.D
def main():
    T = pd.read_csv(QUI / "accordi.csv", dtype={"acc": str}); K = ciks_di(); P = {json.loads(l)["cik"]: json.loads(l) for l in (D / "depositi.jsonl").open()}
    F = D / "esiti.jsonl"; fatti = {(x["i"], x["acc"]) for x in map(json.loads, F.open())} if F.exists() else set()
    ultimo = {}
    for r in T.itertuples():
        d = pd.read_parquet(D / "prezzi" / f"{r.sim}_{r.simc}_{r.acc[:8]}.parquet"); x = d[(d.sim == r.sim) & (d.v_raw > 0)]; ultimo[r.i] = x.g.max().replace("-", "") if len(x) else ""
    with F.open("a") as o:
        for r in T.itertuples():
            fine = ultimo[r.i]
            if not fine: continue
            lim = str((pd.Timestamp(fine) + pd.Timedelta(3, "D")).strftime("%Y%m%d")); visti = []
            for c in K[r.i]:
                for acc, form, voci, ny, doc in P.get(c, {}).get("righe", []):
                    v = voci.split(",")
                    if form.startswith("8-K") and r.acc < ny and ny[:8] <= lim and ("1.02" in v or "1.01" in v) and "2.01" not in v: visti.append((ny, acc, c, voci, doc))
            for ny, acc, c, voci, doc in sorted(set(visti))[:14]:
                if (r.i, acc) in fatti: continue
                t = C.prendi(f"edgar/data/{c}/{acc.replace('-', '')}/{doc}") if doc else C.prendi(f"edgar/data/{c}/{acc}.txt"); z = C.netto(t)[:200_000]
                rott = [z[max(0, m.start() - 200): m.end() + 200] for m in list(re.finditer(r"(terminat\w+)[^.]{0,120}(Merger Agreement|Arrangement Agreement|Transaction Agreement|Business Combination Agreement|Agreement and Plan|Combination Agreement|Implementation Agreement|Exchange Agreement)|(Merger Agreement|Arrangement Agreement|Transaction Agreement|Business Combination Agreement|Combination Agreement)[^.]{0,60}(was|has been|were|been mutually|is hereby) terminated", z, re.I))[:3]]
                mod = [z[max(0, m.start() - 250): m.end() + 250] for m in list(re.finditer(r"(amendment|amended)[^.]{0,400}?(exchange ratio|merger consideration)[^.]{0,200}?(?<![\d$])\d+\.\d{3,}", z, re.I))[:2]]
                o.write(json.dumps(dict(i=int(r.i), acc=acc, ny=ny, cik=c, voci=voci, rott=rott, mod=mod)) + "\n"); o.flush()
    print("fatto")
if __name__ == "__main__": main()
