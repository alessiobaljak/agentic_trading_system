"""Passo 3: scarica il documento di ogni deposito dei candidati e tiene i primi 60.000 caratteri di testo. Riparte da dove era. Nessun prezzo."""
import gzip, html, json, re
import pandas as pd
from stock.ricerca.prova_311.comune import DATI, sec

TESTI = DATI / "testi"


def pulisci(t):
    t = t[:3_000_000]
    t = re.sub(r"(?is)<(style|script|ix:header)\b.*?</\1>", " ", t)
    t = re.sub(r"<[^>]*>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return re.sub(r"\s+", " ", t).strip()


if __name__ == "__main__":
    TESTI.mkdir(parents=True, exist_ok=True)
    c = pd.read_parquet(DATI / "candidati.parquet")
    tutti = pd.read_parquet(DATI / "ricerca.parquet")
    principali = {a: g for a, g in tutti[tutti.tipo == tutti.form].groupby("adsh").id.first().items()}
    u = c.drop_duplicates(["adsh"]).sort_values(["data", "cik"])
    for n, r in enumerate(u.itertuples()):
        f = TESTI / f"{r.adsh}.json.gz"
        if f.exists():
            continue
        base = f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.adsh.replace('-', '')}/"
        accettato = ""
        x = None
        if r.adsh in principali:
            x = sec(base + principali[r.adsh].split(":", 1)[1])
        if x is None:
            x = sec(base + r.adsh + ".txt")
            if x is None:
                print("manca", r.cik, r.adsh, flush=True)
                continue
        t = x.text
        m = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", t[:3000])
        if m:
            accettato = m.group(1)
            d = re.search(r"(?s)<DOCUMENT>(.*?)</DOCUMENT>", t)
            t = d.group(1) if d else t
        with gzip.open(f, "wt", encoding="utf-8") as z:
            json.dump({"accettato": accettato, "testo": pulisci(t)[:60000]}, z)
        if n % 200 == 0:
            print(n, len(u), flush=True)
    print("finito", len(u))
