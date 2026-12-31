"""Prova 267, passo 2 bis: per i casi in cui il primo candidato non è la conclusione, mostra gli 8-K successivi (controllo a mano)."""
import re, sys
import pandas as pd
from stock.ricerca.prova_267.elenco import D, depositi
from stock.ricerca.prova_267.completamento import testo

CASI = [1682593, 1700175, 1699018, 1367859, 1716188, 1751783, 1751700, 1769725, 1778784, 1787414, 1787384, 1847360, 1846017, 1849670, 1881592, 1943802,
        1302387, 1951276, 1979332, 1978811, 2013792, 2033615]


def main():
    c = pd.read_csv(D / "candidati.csv").set_index("cik")
    out = []
    for cik in CASI:
        x = c.loc[cik]
        da = x.ora if isinstance(x.ora, str) else x.prima
        j = depositi(cik)
        k = sorted((d for d in j["depositi"] if d["form"] in ("8-K", "8-K12B", "8-K12G3") and d["acceptanceDateTime"] > da and d["filingDate"] <= "2024-12-31"), key=lambda d: d["acceptanceDateTime"])
        out.append(f"## {cik} {x.nome} | candidato {x.get('data')} | oggi {x.tickers} | borse {j['borse']}")
        if cik == 1367859:
            continue
        for d in k[:4]:
            t = testo(cik, d["accessionNumber"])
            i = t.find("||")
            p = t[i:] if i >= 0 else t
            fr = [f for f in re.split(r"(?<=\.) ", p) if re.search(r"complet|consummat|closed|closing", f, re.I) and re.search(r"conversion|offering|reorganization", f, re.I)][:2]
            sim = [f for f in re.split(r"(?<=\.) ", t) if re.search(r"begin trading|to trade|be quoted|symbol", f, re.I)][:1]
            out.append(f"  {d['filingDate']} {d['items']} :: " + " // ".join(f[:230] for f in fr) + (" ## " + sim[0][:220] if sim else ""))
    (D / "seguito.txt").write_text("\n".join(out), encoding="utf-8")
    print(len(out))


if __name__ == "__main__":
    main()
