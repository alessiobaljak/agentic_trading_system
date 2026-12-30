"""Prova 252: estrae 40 depositi a caso (seme dato) e mostra i passaggi su cui giudicare a mano il lettore.
Uso: python3 -m stock.ricerca.prova_252.controllo_a_mano <seme> <da> <quanti>"""
import gzip, re, sys
import pandas as pd
from stock.ricerca.prova_252.lettore import D


def campione(seme):
    L = pd.read_csv(D / "letti.csv").sort_values("acc")
    return L.sample(40, random_state=seme)


CHIAVE = re.compile(r"(?i)(notices? of (?:\w+ )?redemption|redemption notice|will (?:\w+ )?redeem|called? (?:\w+ ){0,6}for redemption|redemption date|to redeem (?:all|\$))")


def main(seme, da, quanti):
    for n, x in enumerate(campione(seme).iloc[da:da + quanti].itertuples(), da + 1):
        print(f"\n## {n}. {x.acc} {x.nome[:45]} {x.data} | lettore: {x.stato} {x.rimborso} {x.prezzo_conv}")
        testi = sorted((D / "testi").glob(f"{x.acc}__*.gz"))
        for f in testi[:3]:
            t = re.sub(r"\s+", " ", gzip.open(f, "rt", encoding="utf-8").read())
            M = list(CHIAVE.finditer(t))
            print(f"   [{f.name.split('__')[1][-34:-7]} {len(t)} car, {len(M)} passaggi] {t[:90]}")
            scelti, fine = [], -1
            annunci = [m for m in M if re.search(r"(?i)\b(announc\w+|issued|delivered|has (?:elected|called)|hereby|on (?:January|February|March|April|May|June|July|August|September|October|November|December))\b", t[max(0, m.start() - 130):m.end() + 60])]
            for m in (annunci + M):
                if len(scelti) == (2 if len(testi) > 1 else 3): break
                if all(abs(m.start() - s) > 500 for s in scelti):
                    scelti.append(m.start()); print("     -", t[max(0, m.start() - 130):m.start() + 190])


if __name__ == "__main__":
    main(*map(int, sys.argv[1:4]))
