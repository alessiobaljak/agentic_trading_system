"""Prova 295: gli eventi contati in modo largo (tetto), per vedere se la soglia di 150 si raggiunge con altre letture. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_295.conteggio"""
import json, re
import pandas as pd
from stock.ricerca.prova_295 import dati as dt, testi

ALTRA = re.compile(r"assuming.{0,900}?has stated that substantial doubt exists", re.S)


def main():
    c = pd.read_parquet(dt.D / "candidati.parquet"); ind = pd.read_parquet(dt.D / "indice.parquet"); L = testi.letti(); ind = ind[ind.cik.isin(set(c.cik))]
    N = {r["adsh"]: r for r in map(json.loads, (dt.D / "negati.jsonl").read_text().splitlines())}
    altra = {a for a, r in N.items() if any(ALTRA.search(p) for p in r["pezzi"])}
    vale = {a for a, r in L.items() if r["vale"]} | altra
    conta = dict(altra_formula=len(altra))
    for nome, veicolo, primo in (("larga, regole", True, True), ("larga, con i veicoli", False, True), ("larga, senza chiedere il primo", True, False)):
        n = 0
        for r in c.itertuples():
            if r.adsh not in vale or (veicolo and r.adsh in L and L[r.adsh]["vale"] and testi.VEICOLO.search(L[r.adsh]["pezzo"])):
                continue
            p = testi.precedenti(ind, r.cik, r.data, r.adsh)
            if primo and (not len(p) or any(a in vale for a in p.adsh)):
                continue
            n += 1
        conta[nome] = n
    print(conta)


if __name__ == "__main__":
    main()
