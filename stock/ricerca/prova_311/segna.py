"""Passo 4: segna i documenti in cui l'avviso (primi 30.000 caratteri) sembra chiedere l'approvazione del piano. Le frasi si leggono poi a mano. Nessun prezzo."""
import gzip, json, re
import pandas as pd
from stock.ricerca.prova_311.comune import DATI, QUI

PIANO = r"plan of (?:complete |voluntary )?(?:liquidation|dissolution)(?: and (?:complete )?(?:dissolution|liquidation|distribution))?"
RE = re.compile(rf"(?i)(?:approv|adopt|authoriz)[^.;]{{0,300}}?{PIANO}|{PIANO}[^.;]{{0,60}}?proposal|(?:proposal|vote)[^.;]{{0,120}}?(?:to (?:liquidate and )?dissolve|voluntary dissolution)")
INGIRO = re.compile(r"(?i)change (?:in|of) control|awards?\b|optionee|participant")


def testo(adsh):
    f = DATI / "testi" / f"{adsh}.json.gz"
    if not f.exists():
        return None
    with gzip.open(f, "rt", encoding="utf-8") as z:
        return json.load(z)


if __name__ == "__main__":
    c = pd.read_parquet(DATI / "candidati.parquet").drop_duplicates(["cik", "adsh"]).sort_values(["cik", "data", "adsh"])
    R = []
    mancano = 0
    for r in c.itertuples():
        j = testo(r.adsh)
        if j is None:
            mancano += 1
            continue
        t = j["testo"][:30000]
        M = [m for m in RE.finditer(t) if not INGIRO.search(t[max(0, m.start() - 150):m.end() + 80])]
        if M:
            m = M[0]
            R.append(dict(cik=r.cik, adsh=r.adsh, data=r.data, form=r.form, nome=r.nome, col=r.col, passa=r.passa, n=len(M), pos=m.start(),
                          fusione=bool(re.search(r"(?i)agreement and plan of (?:merger|reorganization)", t[:12000])),
                          frase=t[max(0, m.start() - 90):m.end() + 130]))
    d = pd.DataFrame(R).sort_values(["cik", "data"])
    d.to_csv(QUI / "segnati.csv", index=False)
    print("documenti", len(c), "mancanti", mancano, "segnati", len(d), "società", d.cik.nunique())
