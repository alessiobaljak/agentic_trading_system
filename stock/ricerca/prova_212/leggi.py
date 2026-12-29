"""Passo 3: da ogni documento la scadenza scritta e se la copertina è di un'offerta di diritti."""
import re
import pandas as pd
from stock.ricerca.prova_212.comune import DATI, fondi
from stock.ricerca.prova_212.documenti import testo

MESI = "January|February|March|April|May|June|July|August|September|October|November|December"
DATA = rf"((?:{MESI})\s+\d{{1,2}},?\s+20\d\d)"
SCAD = [rf"(?:offer|offering|subscription period|subscription offer|rights)\s+(?:will\s+)?expires?\b[^.]{{0,30}}?(?:\d(?:\:\d\d)?\s*[ap]\.\s?m\.|at|on)[^;\n]{{0,90}}?{DATA}",
        rf"(?:offer|offering|subscription period|rights)\s+(?:will\s+)?expires?\s+on\s+(?:\w+day,\s+)?{DATA}",
        rf"expiration\s+(?:date\s+of\s+the\s+(?:offer|offering|rights offering)|of\s+the\s+(?:offer|offering|subscription period))[^.\n]{{0,60}}?{DATA}",
        rf"expiration\s+date(?:\s+of\s+the\s+offer)?[\s:.\*]{{1,40}}(?:\w+day,\s+)?{DATA}",
        rf"{DATA},?\s*\(?(?:\w+\s){{0,6}}?\(?the\s+[“\"]Expiration\s+Date"]
COPERTA = r"(?i)(transferable|non-transferable|nontransferable|subscription)\s+rights|rights\s+(to\s+)?(subscribe|purchase|acquire)|issuing\s+[^.]{0,80}rights|rights\s+offering\s+for"


def leggi(t):
    piatto = re.sub(r"\s+", " ", t)
    date = []
    for p in SCAD:
        for m in re.finditer(p, piatto, re.I):
            date.append(pd.Timestamp(m.group(1).replace(",", "")))
    testa = piatto[:6000]
    return date, bool(re.search(COPERTA, testa))


def tabella():
    F = fondi(); d = pd.read_parquet(DATI / "finali.parquet"); d = d[d.cik.isin(F)].drop_duplicates(["cik", "id"])
    R = []
    for x in d.itertuples():
        date, cop = leggi(testo(x.cik, x.id))
        dep = pd.Timestamp(x.data)
        buone = [g for g in date if dep - pd.Timedelta(10, "D") <= g <= dep + pd.Timedelta(150, "D")]
        E = max(pd.Series(buone).value_counts().items(), key=lambda k: (k[1], k[0]))[0] if buone else pd.NaT
        R.append((x.cik, F[x.cik], x.form, dep, x.id, cop, E, len(buone)))
    return pd.DataFrame(R, columns=["cik", "nome", "form", "dep", "id", "copertina", "E", "n"])


if __name__ == "__main__":
    t = tabella(); t.to_csv(DATI / "letti.csv", index=False)
    print(len(t), "copertina", int(t.copertina.sum()), "con E", int(t.E.notna().sum()), "tutte e due", int((t.copertina & t.E.notna()).sum()))
    print("copertina senza E", t[t.copertina & t.E.isna()].cik.nunique(), "E senza copertina", int((~t.copertina & t.E.notna()).sum()))
