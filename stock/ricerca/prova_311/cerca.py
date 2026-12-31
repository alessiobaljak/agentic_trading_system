"""Passo 1: ricerca a testo pieno della SEC, 2016-2024, due frasi, quattro moduli. Nessun prezzo, nessun rendimento."""
import pandas as pd
from stock.ricerca.prova_311.comune import DATI, sec

BASE = "https://efts.sec.gov/LATEST/search-index?q={q}&forms={f}&dateRange=custom&startdt={a}&enddt={b}&from={n}"
FRASI = ("%22plan+of+liquidation%22",)       # la frase aggiunta dalla «Nota della sessione»; le prime due stanno in ricerca_due_frasi.parquet
MODULI = "PRE+14A,PREM14A,DEF+14A,DEFM14A"
DATI.mkdir(parents=True, exist_ok=True)
righe = []
for q in FRASI:
    for anno in range(2016, 2025):
        for a, b in ((f"{anno}-01-01", f"{anno}-03-31"), (f"{anno}-04-01", f"{anno}-06-30"), (f"{anno}-07-01", f"{anno}-09-30"), (f"{anno}-10-01", f"{anno}-12-31")):
            n = 0
            while True:
                j = sec(BASE.format(q=q, f=MODULI, a=a, b=b, n=n)).json()
                h = j["hits"]
                assert h["total"]["value"] < 10000
                for x in h["hits"]:
                    s = x["_source"]
                    for c, nome in zip(s["ciks"], s.get("display_names") or [""] * len(s["ciks"])):
                        righe.append((q, int(c), s["form"], s["file_date"], x["_id"], s.get("file_type"), s["adsh"], ",".join(s.get("sics") or []), nome))
                n += len(h["hits"])
                if not h["hits"] or n >= h["total"]["value"]:
                    break
        print(q[3:-3], anno, len(righe), flush=True)
d = pd.DataFrame(righe, columns=["frase", "cik", "form", "data", "id", "tipo", "adsh", "sic", "nome"])
d = pd.concat([pd.read_parquet(DATI / "ricerca_due_frasi.parquet"), d], ignore_index=True)
assert d.data.max() <= "2024-12-31"
d.to_parquet(DATI / "ricerca.parquet")
print(len(d), d.adsh.nunique(), "documenti,", d.cik.nunique(), "società", d.form.value_counts().to_dict())
