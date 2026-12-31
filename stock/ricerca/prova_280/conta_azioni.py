"""Prova 280: non legati fra le sole azioni (senza fondi, strumenti non ordinari, ricevute estere). Uso: python3 -m stock.ricerca.prova_280.conta_azioni"""
import pandas as pd
from stock.ricerca.prova_280.comune import *
from stock.ricerca.prova_280.nomi import fondo, altro, estera


def main():
    a = aggregati(); L = pd.read_parquet(C / "legame_cusip.parquet")
    b = barre(["col", "data"]); b["mese"] = b.data.dt.year * 100 + b.data.dt.month
    ha = b[["col", "mese"]].drop_duplicates()
    a["mese"] = a.meta.str[:6].astype(int)
    legati = a.merge(L[["cusip", "col"]], on="cusip").merge(ha, on=["col", "mese"])[["cusip", "sim", "meta"]].drop_duplicates().assign(ok=True)
    p = a[(a.prezzo >= 5) & (a.val >= 1e6)].merge(legati, on=["cusip", "sim", "meta"], how="left")
    p["ok"] = p.ok.eq(True)
    p = p[~((p.sim.str.len() == 5) & p.sim.str[-1].isin(["F", "Y"]))]
    n = pd.read_parquet(C / "nomi_cusip.parquet"); n = dict(zip(n.cusip, n.nome))
    p["nome"] = p.cusip.map(n).fillna("")
    cl = {k: fondo(k) or altro(k) or estera(k) for k in p.nome.unique()}
    # famiglia di prodotti: un emittente (primi 6 caratteri del CUSIP) con almeno 5 strumenti diversi e' un fondo o un emittente di note, non una societa'
    fam = a.drop_duplicates("cusip").cusip.str[:6].value_counts()
    famiglia = p.cusip.str[:6].map(fam) >= 5
    # quinta lettera del Nasdaq: privilegiate, note, quote, warrant, diritti
    quinta = (p.sim.str.len() == 5) & p.sim.str[-1].isin(list("PONMUWRZ"))
    q = p[~p.nome.map(cl) & ~famiglia & ~quinta]
    print("azioni: coppie", len(q), "non legate", round(float(1 - q.ok.mean()), 4), "| per anno", (1 - q.groupby(q.meta.str[:4]).ok.mean()).round(3).to_dict())
    r = q[~q.ok]
    r.groupby("sim").agg(nome=("nome", "last"), n=("meta", "size"), val=("val", "median"), da=("meta", "min"), a=("meta", "max")).sort_values("n", ascending=False).to_csv(QUI / "non_legati.csv")


if __name__ == "__main__":
    main()
