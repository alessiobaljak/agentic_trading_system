"""Prova 327: 50 casi con data buona presi a caso (seme 327), riscaricati, con i pezzi del documento da leggere. Uso: python3 -m stock.ricerca.prova_327.controllo50
Scrive dati/p327/tmp/controllo50.txt. I pezzi si scelgono senza usare il lettore delle date: ogni punto in cui «annual meeting» o «held» sta vicino a un mese con il giorno."""
import re
import pandas as pd

from stock.ricerca.prova_327.comune import QUI, TMP
from stock.ricerca.prova_327.scarica import primo_documento, testo_visibile

MESE = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}"


def main():
    e = pd.read_csv(QUI / "estratti.csv"); e = e[e.esito == "buona"].sample(50, random_state=327).sort_values(["data", "cik"])
    e[["cik", "societa", "simbolo", "data", "assemblea", "percorso"]].to_csv(QUI / "controllo50.csv", index=False)
    with (TMP / "controllo50.txt").open("w") as h:
        for i, x in enumerate(e.itertuples(), 1):
            t = testo_visibile(primo_documento("https://www.sec.gov/Archives/" + x.percorso))
            pezzi, fine = [], 0
            for m in re.finditer(MESE, t, re.I):
                intorno = t[max(0, m.start() - 170):m.end() + 40]
                if m.start() < fine or not re.search(r"(?i)annual meeting|\bheld\b|meeting date|date and time|when", intorno): continue
                if re.search(r"(?i)record", t[max(0, m.start() - 60):m.start()]): continue
                pezzi.append(intorno); fine = m.end() + 300
                if len(pezzi) == 2: break
            h.write(f"#{i} {x.societa} | depositato {x.data} | estratta {str(x.assemblea)[:10]}\n" + "".join(f"  - {p}\n" for p in pezzi))
    print("scritto", len(e))


if __name__ == "__main__":
    main()
