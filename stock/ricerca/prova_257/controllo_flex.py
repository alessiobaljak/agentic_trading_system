"""Prova 257, caso 9 del secondo controllo: Flex, bilancio annuale al 31/3/2019 (il primo giro aveva preso un allegato).
Legge il documento principale dal deposito su EDGAR e ne salva l'attivo e il flusso operativo in controllo20_flex.txt."""
from stock.ricerca.prova_257.controllo_20 import QUI, attivo, flussi, righe, scarica

BASE = "https://www.sec.gov/Archives/edgar/data/866374/000086637419000006"


def main():
    nomi = scarica(BASE + "/index.json").json()["directory"]["item"]
    htm = sorted(((int(x["size"] or 0), x["name"]) for x in nomi if x["name"].lower().endswith((".htm", ".html"))), reverse=True)
    print("documenti:", [(n, s) for s, n in htm[:8]])
    u = BASE + "/flex331201910-k.htm"  # il documento principale: il nome «flex3…» ingannava il filtro degli allegati
    L = righe(scarica(u).text)
    with open(QUI / "controllo20_flex.txt", "w") as h:
        h.write(u + "\n" + "\n".join(attivo(L)) + "\n-- flusso\n" + "\n".join(flussi(L)) + "\n")
    print(u, len(L))


if __name__ == "__main__":
    main()
