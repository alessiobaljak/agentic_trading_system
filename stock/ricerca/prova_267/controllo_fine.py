"""Prova 267: perché finiscono le serie (8-K) e i rapporti di cambio delle seconde fasi tenute in portafoglio.  -> dati/p267/fine.txt"""
import re
from stock.ricerca.prova_267.completamento import testo
from stock.ricerca.prova_267.elenco import D, depositi

SPARITE = [(1667944, "2019-07-25"), (1675192, "2020-06-30"), (1668340, "2020-08-25"), (1699018, "2019-12-20"), (1734875, "2023-08-11"),
           (1787005, "2023-02-03"), (1823365, "2024-10-04"), (1845799, "2024-07-19"), (1850398, "2024-08-01"), (1787384, "2023-02-13"),
           (1742089, "2021-10-29"), (1691337, "2022-12-30")]
CAMBI = [(1787384, "2020-01-16"), (1847360, "2021-07-14")]


def main():
    out = []
    import pandas as pd
    for cik, u in SPARITE:
        j = depositi(cik)
        u = pd.Timestamp(u)
        ks = [d for d in j["depositi"] if d["form"] in ("8-K", "DEFM14A") and -200 <= (pd.Timestamp(d["filingDate"]) - u).days <= 60]
        out.append(f"## {cik} {j['nome']} ultima {u.date()} depositi {len(ks)}")
        for d in sorted(ks, key=lambda d: d["filingDate"]):
            if d["form"] == "DEFM14A" or re.search(r"1\.01|2\.01|3\.01|5\.01", d["items"] or ""):
                t = testo(cik, d["accessionNumber"]) if d["form"] == "8-K" else ""
                m = [t[max(0, x.start() - 130):x.end() + 170] for x in re.finditer(r"OTCQ|OTC Pink|over-the-counter|Agreement and Plan of Merger|plan of liquidation|dissolution", t)][:1]
                out.append(f"  {d['filingDate']} {d['form']} {d['items']} :: {m[0] if m else ''}")
    for cik, g in CAMBI:
        for d in depositi(cik)["depositi"]:
            if d["form"] == "8-K" and d["filingDate"] == g:
                t = testo(cik, d["accessionNumber"])
                out.append(f"## cambio {cik} {g}: " + " // ".join(t[max(0, x.start() - 100):x.end() + 200] for x in list(re.finditer(r"converted into", t))[:2]))
    (D / "fine.txt").write_text("\n".join(out), encoding="utf-8")
    print(len(out))


if __name__ == "__main__":
    main()
