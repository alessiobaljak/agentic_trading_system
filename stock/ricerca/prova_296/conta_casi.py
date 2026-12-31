"""Conta solo i casi (nessun rendimento): dividendi in contanti da Alpaca in tre mesi campione, incrociati con le serie di barre_complete.
Uso: python3 -m stock.ricerca.prova_296.conta_casi"""
import time
import pandas as pd, requests

from stock.ricerca.serie_complete import barre

MESI = [("2016-03-01", "2016-03-31"), ("2020-06-01", "2020-06-30"), ("2024-09-01", "2024-09-30")]


def dividendi(da, a):
    righe, tok = [], None
    while True:
        p = dict(types="cash_dividend", start=da, end=a, limit=1000)
        if tok:
            p["page_token"] = tok
        r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=p, timeout=60)
        r.raise_for_status()
        time.sleep(5)
        j = r.json()
        righe += j["corporate_actions"].get("cash_dividends", [])
        tok = j.get("next_page_token")
        if not tok:
            return pd.DataFrame(righe)


def main():
    b = barre(["simbolo", "col", "data", "c_r", "dollari"]).sort_values(["col", "data"])
    b["med"] = b.groupby("col").dollari.transform(lambda s: s.rolling(20).median().shift(1))
    b["prima"] = b.groupby("col").c_r.shift(1)
    for da, a in MESI:
        d = dividendi(da, a)
        d["ex_date"] = pd.to_datetime(d.ex_date)
        x = d.merge(b[["simbolo", "data", "med", "prima"]], left_on=["symbol", "ex_date"], right_on=["simbolo", "data"])
        x = x[(x.prima >= 5) & (x.med >= 2e6) & ~x.get("special", False).astype(bool)]
        q = x.rate / x.prima
        for nome, y in (("tutti", x), ("cedola>=0.5%", x[q >= 0.005]), ("cedola>=1%", x[q >= 0.01])):
            g = y.groupby("ex_date").size()
            sedute = b[(b.data >= da) & (b.data <= a)].data.nunique()
            print(da[:7], nome, "righe", len(d), "casi", len(y), "notti con casi", len(g), "di", sedute, "mediana per notte", g.median() if len(g) else 0)
        print(sorted(d.columns))


if __name__ == "__main__":
    main()
