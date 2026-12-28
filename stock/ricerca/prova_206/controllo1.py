"""Controllo 1: 30 eventi a caso riletti nel testo grezzo delle pagine salvate (senza il lettore di tabelle), con il volume della seduta E-1. Nessun rendimento."""
import re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_206 import eventi as V

QUI = Path(__file__).parent
FILE = {500: "p67_wikipedia_sp500.txt", 400: "p78_wikipedia_sp400.txt", 600: "p78_wikipedia_sp600.txt"}


def main():
    cal = V.calendario(); R = []
    s = pd.read_csv(QUI / "risultati" / "controllo1_campione.csv", parse_dates=["E"])
    for k, r in enumerate(s.itertuples()):
        t = (V.DATI / FILE[r.indice]).read_text(encoding="utf-8"); t = t[max(t.find('id="changes"'), t.find("Selected changes")):]
        blocchi = t.split("\n|-")
        d = f"{r.E:%B} {r.E.day}, {r.E.year}"
        hit = [i for i, b in enumerate(blocchi) if re.search(r"(?<![A-Za-z.])" + re.escape(r.esce) + r"(?![A-Za-z])", re.sub(r"<ref[^>]*?/>|<ref[^>]*?>.*?</ref>", "", b, flags=re.S))]
        trovato, data_vista, testo = False, "", ""
        for i in hit:
            for j in range(i, max(i - 6, -1), -1):                      # la data puo' essere ereditata (rowspan) da una riga sopra
                m = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}|\d{4}-\d{2}-\d{2}", re.sub(r"<ref[^>]*?/>|<ref[^>]*?>.*?</ref>", "", blocchi[j], flags=re.S))
                if m: break
            if m and pd.Timestamp(m[0]) == r.E: trovato, data_vista, testo = True, m[0], re.sub(r"<ref[^>]*?/>|<ref[^>]*?>.*?</ref>", "", blocchi[i], flags=re.S).replace("\n", " "); break
        a = V.leggi(r.esce, "raw").reindex(cal); i = int(cal.searchsorted(r.E))
        vol = a.Volume.iat[i - 1] / a.Volume.iloc[i - 21:i - 1].median()
        R.append(dict(n=k, E=r.E.date(), indice=r.indice, simbolo=r.esce, nome=r.nome, data_nella_pagina=trovato, volume_E1_su_mediana=round(float(vol), 1), legame=r.legame, nome_alpaca=r.nome_alpaca, testo=testo[:400]))
        print(k, r.E.date(), r.indice, r.esce, "|", trovato, "| vol E-1 x", round(float(vol), 1), "|", testo[:230])
    pd.DataFrame(R).to_csv(QUI / "risultati" / "controllo1.csv", index=False)


if __name__ == "__main__": main()
