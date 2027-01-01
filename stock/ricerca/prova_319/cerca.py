"""Prova 319: tutti i documenti 8-K, 10-Q, 10-K (2012-2024) con una delle tre frasi. Uso: python3 -m stock.ricerca.prova_319.cerca"""
from pathlib import Path
from urllib.parse import quote
import pandas as pd
from stock.ricerca.prova_319.sec import get

D = Path(__file__).resolve().parent.parent / "dati" / "p319"
FRASI = ["received a subpoena", "issued a subpoena", "formal order of investigation"]


def main():
    righe, conti = [], []
    for q in FRASI:
        for anno in range(2012, 2025):
            for modulo in ("8-K", "10-Q", "10-K"):
                da = 0
                while True:
                    url = ("https://efts.sec.gov/LATEST/search-index?q=%s&forms=%s&dateRange=custom&startdt=%d-01-01&enddt=%d-12-31&from=%d"
                           % (quote(f'"{q}" "Securities and Exchange Commission"'), modulo, anno, anno, da))
                    r = get(url)
                    if r is None: raise RuntimeError("ricerca senza risposta " + url)
                    j = r.json()["hits"]; tot = j["total"]["value"]
                    if tot >= 10000: raise RuntimeError("troppi risultati " + url)
                    for h in j["hits"]:
                        s = h["_source"]
                        for k, c in enumerate(s["ciks"]):
                            nomi = s.get("display_names") or []
                            righe.append(dict(id=h["_id"], data=s["file_date"], modulo=s.get("form"), radice=modulo, tipo=s.get("file_type"), cik=int(c),
                                              primo_cik=int(s["ciks"][0]), nome=nomi[k] if k < len(nomi) else "", frase=q))
                    da += len(j["hits"])
                    if not j["hits"] or da >= tot: break
                conti.append((q, anno, modulo, tot, da))
        pd.DataFrame(righe).to_csv(D / "ricerca.csv", index=False)
        print(q, len(righe), flush=True)
    d = pd.DataFrame(righe); assert d.data.max() <= "2024-12-31"
    d.to_csv(D / "ricerca.csv", index=False)
    c = pd.DataFrame(conti, columns=["frase", "anno", "modulo", "totale", "letti"]); c.to_csv(D / "ricerca_conti.csv", index=False)
    print("documenti", d.id.nunique(), "società", d.cik.nunique(), "dichiarati", c.totale.sum(), "letti", c.letti.sum(), flush=True)


if __name__ == "__main__":
    main()
