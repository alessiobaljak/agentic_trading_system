"""30 accordi a caso (seme 247): si rilegge il documento e si stampano societa', ora di accettazione e brano col rapporto."""
import re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_247 import documenti as C
QUI = Path(__file__).parent
T = pd.read_csv(QUI / "accordi.csv", dtype={"acc": str}).sample(30, random_state=247).sort_values("acc")
for r in T.itertuples():
    t = C.prendi(r.file); h = t[: t.find("</SEC-HEADER>")]; z = C.netto(t[len(h):])
    v = f"{r.rapporto:g}"; v = v if "." in v else v + ".0"; k = v.lstrip("0")
    M = [m for m in re.finditer(r"(?<![\d.$])0?" + re.escape(k if not k.endswith(".0") else k[:-2]) + r"0*(?![\d])", z) if re.search(r"shares?|units?|ADS|ratio", z[max(0, m.start() - 100): m.end() + 100])]
    m = next((m for m in M if re.search(r"for (each|every)|exchange ratio", z[max(0, m.start() - 150): m.end() + 200], re.I)), M[0] if M else None)
    n = "/".join(s["nome"][:22] for tit in ("SUBJECT COMPANY", "FILED BY", "FILER") for s in C.blocco(h, tit))
    print(f"{r.sim}<{r.simc} {r.rapporto:g}+{r.contanti:g} {r.acc[:12]} [{n}] {z[max(0, m.start() - 100): m.end() + 80] if m else 'NON TROVATO'}")
