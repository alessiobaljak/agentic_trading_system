"""Prova 295, controllo dei casi scartati: rilegge (senza salvarli) i documenti dei candidati detti «no» dalla regola e tiene i pezzi dove un giudizio potrebbe essere sfuggito.
Uso: python3 -m stock.ricerca.prova_295.controllo_negati"""
import json, re
import pandas as pd
from stock.ricerca.prova_295 import dati as dt, testi

F = dt.D / "negati.jsonl"
LARGA = re.compile(r"(?:prepared|presented)\s+assuming[^.]{0,250}going[\s-]+concern|(?:explanatory|emphasis)[^.]{0,60}going[\s-]+concern|substantial\s+doubt\s+(?:about|regarding|as to)\s+(?:the\s+)?(?:compan|its|entity|group|partnership|trust)[^.]{0,200}\.\s*(?:our opinion|management.s plans)")


def main():
    c = pd.read_parquet(dt.D / "candidati.parquet"); L = testi.letti(); d = dt.trovati()
    righe = {k: list(x.itertuples()) for k, x in d[d.cik.isin(set(c.cik))].groupby(["cik", "adsh"])}
    gia = {json.loads(x)["adsh"] for x in F.read_text().splitlines()} if F.exists() else set()
    n = 0
    with F.open("a") as out:
        for r in c.sort_values(["data", "cik"]).itertuples():
            if L[r.adsh]["vale"] or r.adsh in gia:
                continue
            pezzi = []; nuovo = False
            for x in righe[(r.cik, r.adsh)][:6]:
                f = x.id.split(":", 1)[1]
                if f.lower().endswith(".pdf"):
                    continue
                y = dt.prendi(f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.adsh.replace('-', '')}/{f}")
                if y is None:
                    continue
                t = testi.piano(y.content.decode("utf-8", "replace"))
                nuovo = nuovo or testi.giudica(t)[0]
                fine = -1
                for m in LARGA.finditer(t):
                    if m.start() > fine and len(pezzi) < 4:
                        pezzi.append(t[max(0, m.start() - 400):m.end() + 600]); fine = m.end() + 600
            out.write(json.dumps(dict(adsh=r.adsh, cik=int(r.cik), nuovo=nuovo, pezzi=pezzi)) + "\n"); out.flush(); n += 1
            if n % 100 == 0:
                print("letti", n, flush=True)
    print("fatto", n)


if __name__ == "__main__":
    main()
