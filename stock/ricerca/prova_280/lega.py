"""Prova 280: lega i CUSIP della SEC alle serie di prezzi col prezzo del giorno prima. Uso: python3 -m stock.ricerca.prova_280.lega"""
import numpy as np, pandas as pd
from stock.ricerca.prova_280.comune import *


def main():
    K = sedute(); dopo = pd.Series(K[1:], index=K[:-1])
    b = barre(["col", "simbolo", "data", "c_r"])
    b = b[b.data <= FINE]
    b["g"] = b.data.map(dopo); b = b.dropna(subset=["g"])
    b["sim"] = b.simbolo.map({s: pulito(s) for s in b.simbolo.unique()})
    b["cent"] = (b.c_r * 100).round().astype("int64")
    b = b[["col", "sim", "g", "c_r", "cent"]]
    c = campioni(); c = c[c.g.isin(K) & (c.p > 0)].drop_duplicates(["cusip", "sim", "g"])
    c["cent"] = (c.p * 100).round().astype("int64"); c["i"] = np.arange(len(c))
    # candidati: stesso simbolo (entro 0,5%) oppure stesso prezzo al centesimo (serve a chi ha cambiato simbolo)
    s = c.merge(b, on=["sim", "g"], suffixes=("", "_b"))
    s = s[(s.c_r / s.p - 1).abs() <= 0.005][["cusip", "col"]].drop_duplicates()
    s["stesso"] = True
    q = c[c.p >= 3][["cusip", "g", "cent", "i"]].merge(b[["col", "g", "cent"]], on=["g", "cent"])
    t = q.groupby(["cusip", "col"]).i.nunique()
    t = t[t >= 5].reset_index()[["cusip", "col"]]; t["stesso"] = False
    cand = pd.concat([s, t]).drop_duplicates(["cusip", "col"], keep="first")
    # punteggio: fra i campioni del CUSIP in cui la serie ha la barra, quanti combaciano
    x = cand.merge(c[["cusip", "g", "p", "i"]], on="cusip").merge(b[["col", "g", "c_r"]], on=["col", "g"])
    x["ok"] = (x.c_r / x.p - 1).abs() <= 0.005
    r = x.groupby(["cusip", "col", "stesso"]).ok.agg(["sum", "size"]).reset_index()
    r["q"] = r["sum"] / r["size"]
    r = r[(r.stesso & (r.q >= 0.5)) | ((r["sum"] >= 5) & (r.q >= 0.9))]
    r.to_parquet(C / "legame_cusip.parquet", index=False)
    print("CUSIP", c.cusip.nunique(), "| legati", r.cusip.nunique(), "| serie", r.col.nunique(), "| solo per prezzo", int((~r.stesso).sum()))


if __name__ == "__main__":
    main()
