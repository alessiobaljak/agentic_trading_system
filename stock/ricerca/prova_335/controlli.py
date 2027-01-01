"""Prova 335: controlli fatti dopo l'esame, solo informazione (nessuna versione nuova): rendimento medio per operazione, senza conto e senza tetto, e copertura del prezzo delle 15:45.
Uso: python3 -m stock.ricerca.prova_335.controlli"""
import pandas as pd
from stock.ricerca.prova_335.conto import carica, eseguibili, prezzo
from stock.ricerca.prova_335.prepara import D


def main():
    M = carica(); c = eseguibili(M, pd.read_parquet(D / "casi.parquet")); R = []
    for r in c[(c.motivo == "") & (c.iu < len(M["K"]))].itertuples():
        if not M["cr"][r.iu, r.j] > 0: continue
        a, b = prezzo(M, r.ie, r.j, r.simbolo), prezzo(M, r.iu, r.j, r.simbolo)
        m = b[1] / a[1] - 1
        R.append((r.gamba, int(M["K"][r.ie].year), r.v5, r.v10, m, m - (M["spy_ca"][r.iu] / M["spy_ca"][r.ie] - 1), r.simbolo, str(M["K"][r.ie].date())))
    d = pd.DataFrame(R, columns=["gamba", "anno", "v5", "v10", "mossa", "oltre_spy", "simbolo", "entrata"]); d.to_csv(D / "operazioni.csv", index=False)
    for nome, m in (("tutti i casi", d.v5 | True), ("vincenti 5%", d.v5), ("vincenti 10%", d.v10)):
        print(nome, d[m].groupby("gamba")[["mossa", "oltre_spy"]].mean().round(4).to_dict("index"), d[m].groupby("gamba").size().to_dict())
    print(d[d.v5].groupby(["gamba", "anno"]).oltre_spy.mean().unstack().round(4).to_string())
    x = c[(c.gamba == "dopo") & c.v5]; senza = [not M["minuti"][r.ie].get(r.simbolo) for r in x.itertuples()]
    print("casi dopo i conti (5%) senza prezzo delle 15:45:", sum(senza), "su", len(x))


if __name__ == "__main__":
    main()
