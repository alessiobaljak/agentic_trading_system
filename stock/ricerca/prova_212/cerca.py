"""Passo 1: ricerca testuale EDGAR 2016-2024. Due giri: 'finali' (regole: 424B e 497, tre frasi) e 'annunci' (per la data del primo annuncio)."""
import pandas as pd
from stock.ricerca.prova_212.comune import DATI, prendi

BASE = "https://efts.sec.gov/LATEST/search-index?q={q}&forms={f}&dateRange=custom&startdt={a}&enddt={b}&from={n}"
GIRI = {"finali": ("%22rights+offering%22+%22subscription+price%22+%22expiration+date%22", "424B1,424B2,424B3,424B4,424B5,497", range(2016, 2025)),
        "annunci": ("%22rights+offering%22", "N-2,8-K,497,424B1,424B2,424B3,424B4,424B5", range(2015, 2025))}


def pagina(url):
    for k in range(10):
        r = prendi(url)
        if r.status_code == 200 and "hits" in r.json():
            return r.json()["hits"]
    raise RuntimeError(url)


DATI.mkdir(parents=True, exist_ok=True)
for nome, (q, f, anni) in GIRI.items():
    if (DATI / f"{nome}.parquet").exists():
        continue
    righe = []
    for y in anni:
        for mese in range(1, 13):
            a = pd.Timestamp(y, mese, 1); b = a + pd.offsets.MonthEnd(1); n = 0
            while True:
                h = pagina(BASE.format(q=q, f=f, a=a.date(), b=b.date(), n=n))
                assert h["total"]["value"] < 10000
                for x in h["hits"]:
                    s = x["_source"]
                    for c in s["ciks"]:
                        righe.append((int(c), s["form"], s["file_date"], x["_id"], s.get("file_type"), s["adsh"], ",".join(s.get("file_num") or []), (s.get("display_names") or [""])[0]))
                n += len(h["hits"])
                if not h["hits"] or n >= h["total"]["value"]:
                    break
        print(nome, y, len(righe), flush=True)
    d = pd.DataFrame(righe, columns=["cik", "form", "data", "id", "tipo", "adsh", "file_num", "nome"]).drop_duplicates(["cik", "id"])
    assert d.data.max() <= "2024-12-31"
    d.to_parquet(DATI / f"{nome}.parquet")
