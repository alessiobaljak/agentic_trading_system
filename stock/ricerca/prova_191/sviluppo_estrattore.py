"""Prova 191: messa a punto dell'estrattore su documenti a caso (seme 7, diversi dal campione di controllo)."""
import gzip, random, sys
import pandas as pd
from stock.ricerca.prova_191 import eventi as E

def prova(n, seme):
    d = pd.read_csv(E.D / "trovati.csv").drop_duplicates(["acc", "file"])
    F = [x for x in d.itertuples() if (E.T / f"{x.acc}__{x.file}.txt.gz").exists()]
    random.seed(seme)
    for x in random.sample(F, n):
        t = gzip.open(E.T / f"{x.acc}__{x.file}.txt.gz", "rt").read()
        giorno = pd.Timestamp(x.data_file)
        t2, tr = E.date_in(t, giorno)
        az = x.nome.split("  (")[0]
        if not tr:
            m = E.ANCORA.search(t2)
            print("--", az[:25], giorno.date(), "NESSUNA:", t2[max(0, m.start() - 100):m.end() + 100] if m else "senza ancora")
        for anc, a, b, g in tr:
            print("OK", az[:25], giorno.date(), "->", g.date(), "|", E.farmaci(t2, anc, a, az)[0], "|", t2[max(0, min(anc, a) - 90):max(anc + 30, b) + 40])

if __name__ == "__main__":
    prova(int(sys.argv[1]), int(sys.argv[2]))
