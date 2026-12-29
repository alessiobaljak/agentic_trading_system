"""Passo 2: scarica i documenti dei fondi chiusi (testo senza marcatori, compresso)."""
import gzip, html, re, sys
import pandas as pd
from stock.ricerca.prova_212.comune import DATI, fondi, prendi

DOC = DATI / "doc"


def testo(cik, ident):
    DOC.mkdir(parents=True, exist_ok=True)
    adsh, nome = ident.split(":", 1)
    f = DOC / f"{cik}_{adsh}_{re.sub(r'[^A-Za-z0-9._-]', '_', nome)}.gz"
    if f.exists():
        return gzip.decompress(f.read_bytes()).decode()
    r = prendi(f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{nome}")
    t = r.text[:3_000_000] if r.status_code == 200 else ""
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", t)
    t = re.sub(r"(?i)</(p|div|tr|h\d|li)>|<br\s*/?>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", "", t)).replace("\xa0", " ")
    t = re.sub(r"[ \t\r]+", " ", t); t = re.sub(r"\n\s*\n+", "\n", t)
    f.write_bytes(gzip.compress(t[:600_000].encode()))
    return t[:600_000]


if __name__ == "__main__":
    F = fondi(); d = pd.read_parquet(DATI / "finali.parquet"); d = d[d.cik.isin(F)].drop_duplicates(["cik", "id"])
    for k, x in enumerate(d.itertuples()):
        testo(x.cik, x.id)
        if k % 100 == 0:
            print(k, len(d), flush=True)
    print("fatto", len(d))
