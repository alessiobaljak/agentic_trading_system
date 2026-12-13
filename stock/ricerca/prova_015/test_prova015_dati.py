"""Controlli della prova 15: le date di stacco non superano il 2024 e non c'è niente prima del 2016; il costo d'entrata non crea un anno fantasma."""
import pandas as pd
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_015 import prova as p


def test_stacchi_nel_periodo():
    d = pd.read_csv(dc.DATI / "p15_dividendi_alpaca.csv.gz", parse_dates=["ex_date"])
    assert d["ex_date"].max() <= pd.Timestamp("2024-12-31")
    assert d["ex_date"].min() >= pd.Timestamp("2016-01-01")


def test_nessun_anno_di_un_giorno():
    x = pd.read_csv(p.RIS / "rendimenti_variante_1.csv", index_col=0, parse_dates=True)["netto"]
    assert x.index.min() >= pd.Timestamp("2017-01-01") and x.index.max() <= pd.Timestamp("2024-12-31")
