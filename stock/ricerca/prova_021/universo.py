"""Prova 21: l'universo dalla 501a alla 2000a e l'elenco delle azioni da scaricare. Solo dati gia' in casa."""
from __future__ import annotations
import pandas as pd
from stock.ricerca import dati_comuni as dc


def universo_piccole() -> pd.DataFrame:
    """mese, simbolo, rango (0 = la piu' scambiata del mese prima, nella lista di 2000), con rango da 500 a 1999."""
    u = dc.universo_mensile(2000).reset_index(drop=True)
    u["rango"] = u.groupby("mese").cumcount()
    return u[u["rango"] >= 500].reset_index(drop=True)


def rango_tutti() -> pd.DataFrame:
    u = dc.universo_mensile(2000).reset_index(drop=True)
    u["rango"] = u.groupby("mese").cumcount()
    return u


if __name__ == "__main__":
    u = universo_piccole()
    print("coppie mese-azione", len(u), "azioni diverse", u["simbolo"].nunique(), "per mese", u.groupby("mese").size().describe()[["min", "max"]].tolist())
    g500 = pd.read_csv(dc.DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)["simbolo"].unique()
    nuove = sorted(set(u["simbolo"]) - set(g500))
    print("gia' nel file delle 500:", len(set(u["simbolo"]) & set(g500)), "da scaricare:", len(nuove))
