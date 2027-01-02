"""Prova 366: candidati alla chiusura di T-1 dalle barre di casa (solo condizioni di ingresso, nessun rendimento)."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
T = D / "p366" / "tmp"
from stock.ricerca.rettifiche import correggi, ELENCO  # noqa: E402

FONDO = re.compile(r"\b(?:ETF|ETFs|ETN|ETNs|ETP|Fund|Funds|Index|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Trust Units|Notes due|Warrants?|Rights?|Units?|Preferred|Depositary Shares each|VelocityShares|GraniteShares|Bull|Bear|Daily|Ultra|UltraShort|UltraPro|2X|3X)\b", re.I)


def casa():
    p = pd.read_parquet(D / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.data <= "2024-12-31")].sort_values(["col", "data"]).reset_index(drop=True)
    # rettifiche: si applicano serie per serie ai simboli in elenco
    lista = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
    import builtins
    import contextlib
    import io
    n = 0
    for (col, s), g in p[p.simbolo.isin(lista)].groupby(["col", "simbolo"], sort=False):
        C = g.set_index("data")[["c_a"]].rename(columns={"c_a": s})
        O = g.set_index("data")[["o_a"]].rename(columns={"o_a": s})
        with contextlib.redirect_stdout(io.StringIO()):
            C2, _ = correggi(C.astype(float), O.astype(float))
        p.loc[g.index, "c_a"] = C2[s].to_numpy()
    N = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    p["nome"] = p.simbolo.map(N).fillna("")
    prova = p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((p.simbolo == "IBO") & (p.data < "2019-01-01"))
    return p[~prova].reset_index(drop=True)


def candidati():
    p = casa()
    g = p.groupby("col")
    p["c5"] = g.c_a.shift(5)
    p["d5"] = g.data.shift(5)
    p["med"] = g.dollari.transform(lambda x: x.rolling(5).median())
    q = p[(p.c_a / p.c5 >= 1.5) & (p.c_r >= 2) & (p.med >= 5e6) & ((p.data - p.d5).dt.days <= 10)]
    return q[["col", "simbolo", "nome", "data", "c_a", "c5", "c_r", "med"]].reset_index(drop=True)


if __name__ == "__main__":
    q = candidati()
    q.to_parquet(T / "cand_casa.parquet")
    f = q.nome.str.contains(FONDO)
    L = pd.read_parquet(D / "legame_tutte.parquet")
    q["legata"] = q.col.isin(L.col)
    print("candidati titolo-giorno", len(q), "| con nome da fondo", int(f.sum()), "| senza nome", int((q.nome == "").sum()), "| senza nome e senza societa", int(((q.nome == "") & ~q.legata).sum()))
    print("tipi nel legame:", L.tipo.value_counts().to_dict())
    q[f].groupby(["simbolo", "nome", "legata"]).size().to_csv(T / "fondi_tolti.csv")
    q[(q.nome == "")].groupby(["simbolo", "legata"]).size().to_csv(T / "senza_nome.csv")
    q[~f & ~q.legata & (q.nome != "")].groupby(["simbolo", "nome"]).size().to_csv(T / "nome_senza_societa.csv")
    print("per anno (senza fondi per nome):", q[~f].groupby(q.data.dt.year).size().to_dict())
