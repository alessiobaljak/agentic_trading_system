"""Prova 210: eventi.csv, con i valori letti a mano e, per ogni valore, due frasi copiate da due documenti SEC diversi.
Uso: python3 -m stock.ricerca.prova_210.eventi"""
import csv, glob, re
from pathlib import Path
from stock.ricerca.prova_210.scarica import D

QUI = Path(__file__).resolve().parent
# nome, madre, ricevuta, primo modulo, scadenze [(nota dal, data)], sconto, tetto [(noto dal, valore)], rapporto finale, classe B, dividendo straordinario
E = [
    ("MCD", "MCD", "CMG", "2006-09-08", "2006-10-05", "0.10", "0.9157", "0.8879", 0.95, ""),
    ("HAL", "HAL", "KBR", "2007-03-02", "2007-03-29|2007-03-29:2007-04-02", "0.075", "1.5905", "1.5905", 1, ""),
    ("PG08", "PG", "SJM", "2008-10-08", "2008-11-05", "0.12", "1.7213", "1.6342", 1, ""),
    ("PFE", "PFE", "ZTS", "2013-05-22", "2013-06-19|2013-06-19:2013-06-21", "0.07", "0.9898", "0.9898", 1, ""),
    ("DHR", "DHR", "NTCT", "2015-05-14", "2015-07-08|2015-06-25:2015-07-09|2015-07-09:2015-07-13", "0.07", "2.2522|2015-06-25:2.4000", "2.4000", 1, ""),
    ("GE", "GE", "SYF", "2015-10-19", "2015-11-16", "0.07", "1.1308", "1.0505", 1, ""),
    ("BAX16", "BAX", "BXLT", "2016-04-21", "2016-05-18", "0.07", "1.4026", "1.1591", 1, ""),
    ("LMT16", "LMT", "LDOS", "2016-07-11", "2016-08-16", "0.10", "8.2136", "8.2136", 1, "13.64"),
    ("PG16", "PG", "COTY", "2016-09-01", "2016-09-29", "0.07", "3.9033", "3.9033", 1, ""),
    ("CBS17", "CBS", "ETM", "2017-10-19", "2017-11-16", "0.07", "5.7466", "5.6796", 1, ""),
    ("FTV18", "FTV", "AIMC", "2018-08-28", "2018-09-26", "0.08", "2.3203", "2.2117", 1, ""),
    ("LLY19", "LLY", "ELAN", "2019-02-08", "2019-03-08", "0.07", "4.5262", "4.5121", 1, ""),
    ("DHR19", "DHR", "NVST", "2019-11-15", "2019-12-13", "0.07", "5.5784", "5.5784", 1, ""),
    ("MCK20", "MCK", "CHNG", "2020-02-10", "2020-03-09", "0.07", "11.4086", "11.4086", 1, ""),
    ("ECL20", "ECL", "CHX", "2020-05-01", "2020-06-03", "0.10", "24.6667", "24.6667", 1, ""),
    ("DD20", "DD", "IFF", "2020-12-31", "2021-01-29", "0.07", "0.7180", "0.7180", 1, ""),
    ("MMM22", "MMM", "NEOG", "2022-08-04", "2022-08-31", "0.07", "7.3515", "6.7713", 1, ""),
    ("JNJ23", "JNJ", "KVUE", "2023-07-24", "2023-08-18", "0.07", "8.0549", "8.0324", 1, ""),
    ("CMI24", "CMI", "ATMU", "2024-02-14", "2024-03-13", "0.07", "13.3965", "12.0298", 1, ""),
]
MESI = "January February March April May June July August September October November December".split()
SCONTO = {"0.10": r"10 ?(%|percent) discount|discount of 10|\$ ?1\.11|\$ ?111\b", "0.075": r"7\.5% discount", "0.12": r"discount of 12|\$1\.14",
          "0.07": r"7 ?% discount|discount of 7|\$ ?107\.5|\$1\.075|\$1\.08 of", "0.08": r"8% discount|\$108\.70"}


def data_en(s):
    a, m, g = s.split("-")
    return rf"{MESI[int(m) - 1]} {int(g)} ?, {a}"


def frasi(nome, schema, quante=2):
    """Prime frasi trovate in documenti diversi (testo copiato)."""
    out = []
    for f in sorted(glob.glob(str(D / "sec" / f"{nome}_*.txt"))):
        t = re.sub(r"\s+", " ", open(f).read())
        m = re.search(schema, t, re.I)
        if m:
            out.append(f"[{Path(f).name}] " + t[max(0, m.start() - 140):m.end() + 100].strip())
        if len(out) == quante:
            break
    return out


if __name__ == "__main__":
    mancanti = []
    with open(QUI / "eventi.csv", "w", newline="") as h:
        w = csv.writer(h)
        w.writerow("nome madre ricevuta primo_modulo scadenze sconto tetto rapporto_finale sconto_classe dividendo_straordinario campo frase_1 frase_2".split())
        for r in E:
            n, scad, tetto, finale = r[0], r[4], r[6], r[7]
            ultima = scad.split("|")[-1].split(":")[-1]
            campi = {"scadenza": rf"(expir)[^.]{{0,160}}{data_en(ultima)}|{data_en(ultima)}[^.]{{0,100}}expir",
                     "rapporto_finale": rf"(?<![\d.]){re.escape(finale)}(?!\d)",
                     "tetto": rf"limit(?:ed)? (?:on the exchange ratio )?(?:of|to) (?:an aggregate of )?{re.escape(tetto.split(':')[-1])}",
                     "precedenza": r"(fewer|less) than 100 shares[^.]{0,200}|odd.lot[^.]{0,120}prorat",
                     "sconto": SCONTO[r[5]]}
            for c, p in campi.items():
                fr = frasi("PG" if n == "PG08" else n, p)
                if len(fr) < 2 and r[3] < "2016":
                    mancanti.append((n, c, len(fr)))
                w.writerow([*r[:4], scad, r[5], tetto, finale, r[8], r[9], c, *(fr + ["", ""])[:2]])
    print("valori 2006-2015 con meno di due frasi:", mancanti)
    righe = list(csv.DictReader(open(QUI / "eventi.csv")))
    print("righe", len(righe), "| campi senza alcuna frase:", [(x["nome"], x["campo"]) for x in righe if not x["frase_1"]])
