"""Prova 341, controllo dell'ora: 20 depositi a caso contro la pagina indice della SEC. Uso: python3 -m stock.ricerca.prova_341.ora"""
import re, time
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).resolve().parents[1] / "dati"; QUI = Path(__file__).parent; SEME = 341
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def depositi():
    """8-K con voce 1.01, 7.01 o 8.01 senza 2.02, 2016-2024; `ora` di New York (ora salvata letta come universale)."""
    d = pd.read_parquet(D / "p184" / "depositi.parquet", columns=["cik", "form", "items", "acc", "utc"])
    d = d[(d.form == "8-K") & ~d.cik.between(1068125, 1068128)]
    v = d["items"].fillna("")
    d = d[v.str.contains(r"(?:^|,)(?:1\.01|7\.01|8\.01)(?:,|$)") & ~v.str.contains(r"(?:^|,)2\.02(?:,|$)")]
    d["ora"] = d.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    d["giorno"] = d.ora.dt.normalize()
    return d[(d.giorno >= "2016-01-01") & (d.giorno <= "2024-12-31")].drop_duplicates(["cik", "acc"])


def in_finestra(d):
    s = (d.ora - d.giorno).dt.total_seconds()
    return d[(s >= 9.5 * 3600) & (s <= 15 * 3600)]


if __name__ == "__main__":
    d = in_finestra(depositi()).sort_values(["cik", "acc"]).sample(20, random_state=SEME)
    R = []
    for r in d.itertuples():
        time.sleep(2)
        u = f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.acc.replace('-', '')}/{r.acc}-index.htm"
        t = requests.get(u, headers=UA, timeout=60); t.raise_for_status()
        m = re.search(r"Accepted</div>\s*<div class=\"info\">([^<]+)<", t.text)
        pagina = pd.Timestamp(m.group(1)) if m else pd.NaT
        R.append((r.cik, r.acc, r.utc, r.ora, pagina, (r.ora - pagina).total_seconds() if m else None))
    x = pd.DataFrame(R, columns=["cik", "acc", "salvata", "new_york", "pagina_sec", "scarto_secondi"])
    x.to_csv(QUI / "controllo_ora.csv", index=False)
    print("casi", len(x), "coincidono", int((x.scarto_secondi.abs() <= 1).sum()), "scarti", x.scarto_secondi.value_counts(dropna=False).to_dict())
