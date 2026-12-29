"""Passo 3 bis: i documenti della ricerca 'annunci' nei 180 giorni prima di ogni scadenza -> annunci_letti.csv (per la data del primo annuncio).
Si lancia dopo leggi.py e prima di eventi.py."""
import re
import pandas as pd
from stock.ricerca.prova_212.comune import DATI
from stock.ricerca.prova_212.documenti import testo


def main():
    t = pd.read_csv(DATI / "letti.csv", parse_dates=["dep", "E"])
    g = t[t.copertina & t.E.notna()].sort_values(["cik", "dep"]).copy()
    g["gr"] = (g.cik.ne(g.cik.shift()) | ((g.E - g.E.shift()).dt.days.abs() > 60)).cumsum()
    o = g.groupby("gr").agg(cik=("cik", "first"), E=("E", "max"))
    a = pd.read_parquet(DATI / "annunci.parquet"); a = a[a.cik.isin(o.cik)].drop_duplicates(["cik", "id"]); a["data"] = pd.to_datetime(a.data)
    S = a.merge(o, on="cik"); S = S[(S.data >= S.E - pd.Timedelta(180, "D")) & (S.data <= S.E)].drop_duplicates(["cik", "id"])
    R = []
    for x in S.itertuples():
        testa = re.sub(r"\s+", " ", testo(x.cik, x.id))[:6000]
        R.append((x.cik, x.E, x.data, x.form, x.id, bool(re.search(r"(?i)(transferable|subscription)\s+rights|rights\s+(to\s+)?(subscribe|purchase|acquire)|rights offering", testa)),
                  bool(re.search(r"(?i)from time to time", testa))))
    pd.DataFrame(R, columns=["cik", "E", "data", "form", "id", "cop", "shelf"]).to_csv(DATI / "annunci_letti.csv", index=False)
    print("documenti", len(R))


if __name__ == "__main__":
    main()
