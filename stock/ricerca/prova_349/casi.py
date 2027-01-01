"""Elenco dei casi: moduli 8-A12B 2016-2024 di società già quotate, privilegiati e obbligazioni da 25 $ (come otto.py, classe.py, filtro.py dello scout). Si interrompe e riprende.
Uso: python3 -m stock.ricerca.prova_349.casi"""
import html, json, re
import pandas as pd
from stock.ricerca.prova_349.indici import D, sec

LETTI = D / "otto.jsonl"


def testo(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x)))


def copertina(x):
    b = x.lower()
    i = b.find("12(b) of the act")
    if i < 0: i = b.find("to be so registered")
    if i < 0: return x[800:2800]
    j = re.search(r"if this (form|registration)|12\(g\) of the act|information required", b[i + 40:])
    return x[max(0, i - 100):i + 40 + (j.start() if j else 900)][:1600]


def tipo(t):
    """privilegiato, obbligazione oppure il motivo dello scarto."""
    if re.search(r"Purchase Rights|Subscription Rights|Rights to Purchase", t, re.I): return "diritti"
    if re.search(r"convertible|exchangeable", t, re.I): return "convertibile"
    if re.search(r"(liquidation (preference|amount|value)[^)]{0,30}\$ ?(50|100|1,000|10,000)(\.00)?\b)|\$ ?(50|100)(\.00)? (liquidation|per (share|unit))", t, re.I): return "taglio diverso"
    if re.search(r"€|£|¥|\bEuro\b|Sterling|\bCHF\b|Canadian dollar|Australian dollar", t): return "altra valuta"
    if re.search(r"Preferred|Preference", t, re.I): return "privilegiato"
    if re.search(r"(Notes?|Debentures?|Bonds?)\b[^.]{0,30}\bdue\b|(Senior|Subordinated) Notes", t, re.I):
        return "obbligazione" if re.search(r"\d ?%", t) else "obbligazione variabile"
    return "altro"


def moduli_8a():
    m = pd.read_parquet(D / "moduli.parquet")
    conti = m[m.forma.isin(["10-K", "10-Q", "10-K405", "20-F", "40-F"])].groupby("cik").data.apply(list).to_dict()
    a = m[(m.forma == "8-A12B") & (m.data >= "2016-01-01") & (m.data <= "2024-12-31")].drop_duplicates(["cik", "file"])
    a = a[[any(330 <= (t - y).days <= 760 for y in conti.get(c, [])) for c, t in zip(a.cik, a.data)]]
    return a.sort_values(["data", "file"])


def main():
    a = moduli_8a()
    fatti = {json.loads(l)["file"] for l in LETTI.open()} if LETTI.exists() else set()
    a = a.assign(o=(a.data.dt.year != 2019).astype(int)).sort_values(["o", "data"])
    print("moduli", len(a), "già letti", len(fatti), flush=True)
    with LETTI.open("a") as f:
        for n, r in enumerate(a[~a.file.isin(fatti)].itertuples()):
            c = copertina(testo(sec("https://www.sec.gov/Archives/" + r.file, 150000)))
            f.write(json.dumps(dict(cik=int(r.cik), data=str(r.data.date()), file=r.file, nome=r.nome, copertina=c)) + "\n"); f.flush()
            if n % 250 == 0: print(n, r.data.date(), flush=True)
    print("fatto", flush=True)


def casi():
    o = pd.DataFrame([json.loads(l) for l in LETTI.open()]).drop_duplicates("file")
    o["tipo"] = o.copertina.map(tipo)
    return o


if __name__ == "__main__":
    main()
