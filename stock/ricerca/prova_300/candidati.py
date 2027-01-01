"""Scambi (letture 1) e universo al giorno di pubblicazione (lettura 6). Solo chiusure non corrette e valore scambiato: nessun rendimento."""
import re
from pathlib import Path
import numpy as np, pandas as pd

R = Path("/home/user/agentic_trading_system/stock/ricerca"); DATI = R / "dati"; P = DATI / "p300"
FONDI = re.compile(r"\bETF\b|\bETN\b|\bFund\b|Acquisition Corp|Acquisition Co\b|Acquisition Company", re.I)
ESTERE = re.compile(r"American Depositary|\bADS\b|\bADR\b", re.I)


def scambi():
    e = pd.read_csv(P / "elenchi.csv", names=["modulo", "societa", "cik", "scritta", "file", "g"], dtype={"scritta": str, "g": str})
    e = e.drop_duplicates(["cik", "file"]).sort_values(["cik", "g", "scritta"])
    n, cik, ultima, k = [], None, "", -1
    lotti = e.groupby(["cik", "g"], sort=True).scritta.agg(["min", "max"])
    ident = {}
    for (c, g), r in lotti.iterrows():
        if c != cik or r["min"] > ultima:
            k += 1; ultima = r["max"]; cik = c
        else:
            ultima = max(ultima, r["max"])
        ident[(c, g)] = k
    e["sc"] = [ident[(c, g)] for c, g in zip(e.cik, e.g)]
    return e


class Universo:
    """Le serie che in un giorno passano il filtro, con il loro cik."""
    def __init__(self):
        b = pd.read_parquet(DATI / "barre_complete.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
        b = b[(b.dollari > 0) & (b.data <= "2024-12-31")].sort_values(["col", "data"]).reset_index(drop=True)
        g = b.groupby("col", sort=False)
        b["med"] = g.dollari.rolling(60, min_periods=60).median().to_numpy()
        nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
        nome = b.simbolo.map(nomi.nome).fillna("")
        uniq = pd.Series(nome.unique()); male = set(uniq[uniq.str.contains(FONDI)]); estere = set(uniq[uniq.str.contains(ESTERE)])
        b = b[~nome.isin(male)]
        self.estere = set(b.col[nome[b.index].isin(estere)])
        self.ok = b[(b.c_r >= 5) & (b.med >= 5e6)][["col", "simbolo", "data", "c_r", "med"]]
        self.giorni = np.sort(b.data.unique())
        self.L = pd.read_parquet(DATI / "legame_serie.parquet")

    def al(self, date):
        """date: giorni di pubblicazione; rende (giorno, col, simbolo, cik, c_r, med) delle serie buone alla chiusura di quel giorno (o dell'ultima seduta)."""
        date = pd.to_datetime(pd.Series(sorted(set(date))))
        i = np.searchsorted(self.giorni, date.to_numpy(), side="right") - 1
        m = pd.DataFrame({"giorno": date, "data": self.giorni[np.maximum(i, 0)]})[i >= 0]
        x = m.merge(self.ok, on="data")
        L = self.L[["col", "cik", "da", "a"]]
        x = x.merge(L, on="col"); x = x[(x.giorno >= x.da) & (x.giorno <= x.a)]
        return x.sort_values(["giorno", "cik", "med"], ascending=[True, True, False]).drop_duplicates(["giorno", "cik"])[["giorno", "col", "simbolo", "cik", "c_r", "med"]]


def candidati(U=None):
    e = scambi(); U = U or Universo()
    s = e.groupby("sc").agg(cik=("cik", "first"), g=("g", "min"), societa=("societa", "first"),
                            upload=("modulo", lambda x: int((x == "UPLOAD").sum())), corresp=("modulo", lambda x: int((x == "CORRESP").sum()))).reset_index()
    s["giorno"] = pd.to_datetime(s.g)
    u = U.al(s.giorno)
    c = s.merge(u, on=["giorno", "cik"])
    return e, s, c


if __name__ == "__main__":
    e, s, c = candidati()
    c.to_csv(P / "candidati.csv", index=False)
    print("lettere", len(e), "scambi", len(s), "nell'universo", len(c), "con almeno 2 lettere SEC", int((c.upload >= 2).sum()))
    print(c.groupby(c.giorno.dt.year).size().to_dict())
    print("con almeno una risposta", int((c.corresp > 0).sum()))
