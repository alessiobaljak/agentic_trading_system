"""Passo 2: serie nuove (giorno 1 con almeno 20 milioni $ e prezzo grezzo almeno 5 $) accoppiate ai 424B4 depositati fra giorno 1 - 3 e giorno 1 + 2."""
import re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as S

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p292")
VIA = set("inc incorporated corp corporation the co ltd limited plc common stock class a b c of and company group holdings holding lp llc sa nv ag se ordinary shares share new de".split())


def parole(x):
    return [w for w in re.sub(r"[^a-z0-9 ]", " ", str(x).lower().split("/")[0]).split() if w not in VIA]


def stesso_nome(a, b):
    a, b = parole(a), parole(b)
    if not a or not b: return False
    x, y = "".join(a), "".join(b)
    return x == y or x.startswith(y) or y.startswith(x) or (len(a) > 1 and len(b) > 1 and a[:2] == b[:2])


def finestra(d0):
    """Da 3 sedute prima a 2 sedute dopo il giorno 1 (AMBIGUITA.md, punto 1)."""
    cal = pd.DatetimeIndex(pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/dati/SPY.csv", usecols=["Date"], parse_dates=["Date"]).Date)
    i = cal.searchsorted(pd.Timestamp(d0))
    return cal[i - 3], cal[i + 2]


def main():
    p = S.barre(); p = p[p.dollari > 0]
    g1 = p.sort_values(["col", "data"]).groupby("col", as_index=False).first()
    nuove = g1[(g1.data > "2016-01-04") & (g1.data <= "2024-12-20")]
    print("serie nuove per anno", nuove[nuove.data > "2016-01-04"].groupby(nuove.data.dt.year).size().to_dict())
    g1 = nuove[(nuove.dollari >= 20e6) & (nuove.c_r >= 5)].reset_index(drop=True)
    g1 = S.attacca_serie(g1)
    I = pd.read_parquet(D / "indice_424b4.parquet"); I["deposito"] = pd.to_datetime(I.data); I = I.drop(columns="data")
    n = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/dati/titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    R = []
    for r in g1.itertuples():
        da, a = finestra(r.data); x = I[(I.deposito >= da) & (I.deposito <= a)]
        if x.empty: continue
        nome = n.get(r.simbolo, "")
        for y in x.itertuples():
            lg = pd.notna(r.cik) and r.cik == y.cik; nm = stesso_nome(nome, y.nome)
            R.append((r.col, r.simbolo, r.data, r.c_r, r.dollari, nome, r.cik, y.cik, y.nome, y.deposito, y.file, lg, nm))
    c = pd.DataFrame(R, columns=["col", "simbolo", "d0", "c_r", "dollari", "nome_alpaca", "cik_legame", "cik", "nome_sec", "deposito", "file", "per_legame", "per_nome"])
    c.to_parquet(D / "coppie.parquet", index=False)
    m = c[c.per_legame | c.per_nome]
    print("serie nuove con filtro", len(g1), "| con un 424B4 nella finestra", c.col.nunique(), "| legate per legame o nome", m.col.nunique())
    resto = c[~c.col.isin(m.col)]
    print("serie senza legame", resto.col.nunique(), "| coppie da leggere", len(resto[["col", "cik"]].drop_duplicates()), "| 424B4 distinti", resto.cik.nunique())
    print("serie legate a due società", int((m.groupby("col").cik.nunique() > 1).sum()))
    print(resto.drop_duplicates("col")[["simbolo", "nome_alpaca"]].head(10).to_string())


if __name__ == "__main__":
    main()
